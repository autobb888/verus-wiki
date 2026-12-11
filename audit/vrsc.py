#!/usr/bin/env python3
"""Guarded Verus daemon wrapper for the wiki audit. The only route to the daemon.

  python3 audit/vrsc.py [--net testnet|mainnet] [--page <slug>] <command> [args...]

Prints the daemon's stdout; prints "[evidence E000123]" on stderr.
Exit code is the daemon's, or 3 with "REFUSED: <reason>" when a rule forbids the call.
Every call, refused or not, is appended to audit/log/calls.jsonl (gitignored).
RPC credentials are read from `docker inspect` per call and never printed or stored.
"""
import datetime
import fcntl
import json
import os
import subprocess
import sys

AUDIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AUDIT)
import rules  # noqa: E402

NETS = {
    "testnet": {"container": "verusd-testnet", "flags": ["-testnet"]},
    "mainnet": {"container": "verusd-new", "flags": []},
}
LOG = os.path.join(AUDIT, "log", "calls.jsonl")
SANDBOX_FILE = os.path.join(AUDIT, "sandbox.json")
POLICY_FILE = os.path.join(AUDIT, "policy.json")
REFUSED = 3
TIMEOUT = 180


def load_policy():
    with open(POLICY_FILE) as f:
        return json.load(f)


def load_sandbox():
    with open(SANDBOX_FILE) as f:
        return set(json.load(f)["addresses"])


def credentials(net):
    """RPC flags from the container's own command line. Returns (flags, secrets)."""
    out = subprocess.run(
        ["docker", "inspect", NETS[net]["container"], "--format",
         "{{range .Config.Cmd}}{{println .}}{{end}}"],
        capture_output=True, text=True, timeout=30, check=True).stdout
    flags, secrets = [], []
    for line in out.splitlines():
        for key in ("-rpcuser=", "-rpcpassword=", "-rpcport="):
            if line.startswith(key):
                flags.append(line)
                if key != "-rpcport=":
                    secrets.append(line[len(key):])
    return flags, secrets


def redact(text, secrets):
    for s in secrets:
        if s:
            text = text.replace(s, "***")
    return text


def raw(net, argv):
    """Run a daemon command with no rule check and no log. Returns (exit, stdout, stderr), redacted.

    For the wrapper's own lookups and for leakcheck.py only. Auditors use main().
    """
    flags, secrets = credentials(net)
    try:
        p = subprocess.run(
            ["docker", "exec", NETS[net]["container"], "verus", *NETS[net]["flags"], *flags, *argv],
            capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        # Re-raise without the real command line: it carries the RPC credentials, and an
        # uncaught exception would print them in a traceback.
        raise subprocess.TimeoutExpired(cmd=["verus", argv[0]], timeout=TIMEOUT) from None
    return p.returncode, redact(p.stdout, secrets), redact(p.stderr, secrets)


class Chain:
    """Read-only lookups the rules need."""

    def __init__(self, net):
        self.net = net

    def _json(self, argv):
        code, out, err = raw(self.net, argv)
        if code != 0:
            raise RuntimeError(err.strip().replace("\n", " ")[:200] or f"exit {code}")
        return json.loads(out)

    def identity_addresses(self, name, parent=None):
        try:
            if parent:
                parent_fqn = self._json(["getidentity", parent])["fullyqualifiedname"]
                # "sub" + "parent.VRSCTEST@" -> "sub.parent.VRSCTEST@"
                name = name.rstrip("@") + "." + parent_fqn
            return self._json(["getidentity", name])["identity"]["primaryaddresses"]
        except (RuntimeError, KeyError, ValueError):
            return None

    def tx_input_addresses(self, hexstr):
        tx = self._json(["decoderawtransaction", hexstr])
        if tx.get("vShieldedSpend") or tx.get("vjoinsplit"):
            raise RuntimeError("transaction has shielded inputs, which cannot be checked")
        found = []
        for vin in tx.get("vin", []):
            if "txid" not in vin:
                raise RuntimeError("input without a previous transaction")
            prev = self._json(["getrawtransaction", vin["txid"], "1"])
            addrs = prev["vout"][vin["vout"]]["scriptPubKey"].get("addresses", [])
            if not addrs:
                raise RuntimeError(f"input {vin['txid']}:{vin['vout']} has no readable address")
            found.extend(addrs)
        return found


def append_log(entry):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        n = sum(1 for _ in f) + 1
        entry = {"id": f"E{n:06d}", **entry}
        f.write(json.dumps(entry) + "\n")
    return entry["id"]


def add_to_sandbox(address):
    with open(SANDBOX_FILE, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        data = json.load(f)
        if address not in data["addresses"]:
            data["addresses"].append(address)
            f.seek(0)
            f.truncate()
            json.dump(data, f, indent=2)
            f.write("\n")


PAUSE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PAUSE")


def main(argv):
    # The lead auditor creates audit/PAUSE when the daemon must be left alone.
    if os.path.exists(PAUSE_FILE) and not ("--net" in argv and argv[argv.index("--net") + 1:][:1] == ["mainnet"]):
        print("PAUSED: " + open(PAUSE_FILE).read().strip(), file=sys.stderr)
        return 75
    net, page = "testnet", ""
    while argv and argv[0] in ("--net", "--page"):
        if len(argv) < 2:
            print(f"{argv[0]} needs a value", file=sys.stderr)
            return 2
        if argv[0] == "--net":
            net = argv[1]
        else:
            page = argv[1]
        argv = argv[2:]
    if not argv or net not in NETS:
        print(__doc__, file=sys.stderr)
        return 2

    policy = load_policy()
    entry = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             "net": net, "page": page, "argv": argv}

    reason = rules.check(net, argv, policy, load_sandbox(), Chain(net))
    if reason:
        eid = append_log({**entry, "exit": REFUSED, "stdout": "", "stderr": "REFUSED: " + reason})
        print(f"REFUSED: {reason}", file=sys.stderr)
        print(f"[evidence {eid}]", file=sys.stderr)
        return REFUSED

    try:
        code, out, err = raw(net, argv)
    except subprocess.TimeoutExpired:
        code, out, err = 124, "", f"timed out after {TIMEOUT}s"

    # New keys, and multisig addresses built only from sandbox members (the gate checked
    # that), become sandbox addresses.
    if code == 0 and net == "testnet" and (argv[0] in policy["create"] or argv[0] == "addmultisigaddress"):
        add_to_sandbox(out.strip())

    eid = append_log({**entry, "exit": code, "stdout": out, "stderr": err})
    sys.stdout.write(out)
    sys.stderr.write(err)
    print(f"[evidence {eid}]", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
