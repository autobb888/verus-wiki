#!/usr/bin/env python3
"""Fail if audit output or new wiki text contains the owner's wallet data or RPC credentials.

  python3 audit/leakcheck.py          every file under audit/ + lines added to docs/ since main
  python3 audit/leakcheck.py --all    every file under audit/ + all of docs/
  python3 audit/leakcheck.py <page>   the default scope + every line of that page

The repo is public and the testnet wallet is a working wallet. Its addresses and
identity i-addresses are fetched from the daemon at run time and never written to disk.
Sandbox addresses (audit/sandbox.json) and identities held only by them are allowed.
"""
import json
import os
import re
import subprocess
import sys

AUDIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(AUDIT)
sys.path.insert(0, AUDIT)

# A real-looking generated credential pair, as verusd writes into its conf file.
CRED_PATTERN = re.compile(r"user\d{6,}:pass[0-9a-f]{20,}|rpcpassword=(?!\*)[0-9a-zA-Z]{20,}")
SKIP = ("audit/tests/", "audit/policy.json", "audit/leakcheck.py", "audit/sandbox.json")


def find_leaks(text, secrets, wallet_items, sandbox):
    """Pure. Returns [(line_number, description)] for one file's text."""
    hits = []
    lowered_items = [(w, w.lower()) for w in wallet_items if w not in sandbox]
    for no, line in enumerate(text.split("\n"), 1):
        for s in secrets:
            if s and s in line:
                hits.append((no, "RPC credential of a running daemon"))
        if CRED_PATTERN.search(line):
            hits.append((no, "generated RPC credential pair"))
        low = line.lower()
        for item, item_low in lowered_items:
            if item_low in low:
                kind = ("identity i-address" if item.startswith("i") and len(item) == 34
                        else "network address of this node or a peer" if "." in item or ":" in item
                        else "address")
                hits.append((no, f"pre-existing wallet {kind} ({item[:4]}…)"))
    return hits


def wallet_items(sandbox):
    """Addresses and identity i-addresses held by the testnet wallet, minus the sandbox."""
    import vrsc

    def call(argv):
        code, out, _ = vrsc.raw("testnet", argv)
        return json.loads(out) if code == 0 else []

    items = set()
    sandbox_ids = set()  # i-addresses of identities held only by sandbox addresses
    for entry in call(["listidentities"]):
        ident = entry.get("identity", {})
        if ident.get("primaryaddresses") and all(a in sandbox for a in ident["primaryaddresses"]):
            sandbox_ids.add(ident.get("identityaddress", ""))
            continue
        # Names are not checked: the wallet holds generic ones (alice@, name@) that the
        # wiki uses as placeholders. i-addresses and primary addresses are unambiguous.
        items.add(ident.get("identityaddress", ""))
        items.update(ident.get("primaryaddresses", []))
    for group in call(["listaddressgroupings"]):
        items.update(row[0] for row in group)
    items.update(call(["getaddressesbyaccount", ""]))
    items.update(call(["z_listaddresses"]))
    items.update(u.get("address", "") for u in call(["listunspent"]))
    # The node's own public address and its peers' addresses are private too.
    for peer in call(["getpeerinfo"]):
        for key in ("addr", "addrlocal"):
            host = peer.get(key, "").rsplit(":", 1)[0].strip("[]")
            if host and not host.startswith(("127.", "10.", "192.168.", "172.")):
                items.add(host)
    for local in (call(["getnetworkinfo"]) or {}).get("localaddresses", []):
        items.add(local.get("address", ""))
    return {i for i in items if i and i not in sandbox and i not in sandbox_ids}


def targets(scan_all, pages=()):
    """Yield (path, text) to scan."""
    for page in pages:
        yield page, open(page, encoding="utf-8").read()
    def git(*args):
        return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True).stdout

    for path in git("ls-files", "-co", "--exclude-standard", "audit").splitlines():
        if not path.startswith(SKIP):
            try:
                yield path, open(os.path.join(ROOT, path), encoding="utf-8").read()
            except (UnicodeDecodeError, FileNotFoundError):
                pass
    if scan_all:
        for path in git("ls-files", "-co", "--exclude-standard", "docs").splitlines():
            try:
                yield path, open(os.path.join(ROOT, path), encoding="utf-8").read()
            except (UnicodeDecodeError, FileNotFoundError):
                pass
    else:
        added, current = {}, None
        for line in git("diff", "main", "--unified=0", "--", "docs").splitlines():
            if line.startswith("+++ b/"):
                current = line[6:]
            elif line.startswith("+") and not line.startswith("+++") and current:
                added.setdefault(current, []).append(line[1:])
        for path, lines in added.items():
            yield path + " (added lines)", "\n".join(lines)
        for path in git("ls-files", "-o", "--exclude-standard", "docs").splitlines():
            try:
                yield path, open(os.path.join(ROOT, path), encoding="utf-8").read()
            except (UnicodeDecodeError, FileNotFoundError):
                pass


def main(argv):
    import vrsc
    sandbox = vrsc.load_sandbox()
    secrets = []
    for net in vrsc.NETS:
        secrets += vrsc.credentials(net)[1]
    items = wallet_items(sandbox)
    # Another auditor may have created a sandbox address while the wallet was being read.
    sandbox = vrsc.load_sandbox()
    items -= sandbox
    if not items:
        print("leakcheck: could not read the wallet from the daemon; refusing to pass", file=sys.stderr)
        return 2
    bad = 0
    for path, text in targets("--all" in argv, [a for a in argv if not a.startswith("--")]):
        for no, what in find_leaks(text, secrets, items, sandbox):
            bad += 1
            print(f"{path}:{no}: {what}")
    print(f"leakcheck: {'FAILED, ' + str(bad) + ' hit(s)' if bad else 'clean'} "
          f"({len(items)} wallet items checked)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
