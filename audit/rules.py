"""Rule check for the audit's daemon wrapper. Pure logic: no I/O, no daemon calls.

check() returns a refusal reason, or None when the call is allowed.
The rules are the owner's (never a wildcard; spend only from sandbox addresses)
plus the additions in the design doc that make them hold.
"""
import json

SOURCE_HINT = ("the daemon substitutes the wildcard \"*\" when the funding source is "
               "left out, so it must be given and must be a sandbox address")


def _strings(value):
    """Every string inside a decoded JSON value, keys included."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def _json(arg):
    try:
        return json.loads(arg)
    except (ValueError, TypeError):
        return None


def _looks_like_identity(value):
    return value.endswith("@") or (len(value) == 34 and value.startswith("i"))


def _path(obj, dotted):
    for part in dotted.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return None
        obj = obj[part]
    return obj


def check(net, argv, policy, sandbox, chain):
    """net: 'testnet' or 'mainnet'. argv: [command, arg, ...]. sandbox: set of addresses.

    chain.identity_addresses(name_or_iaddr, parent=None) -> list[str] | None
    chain.tx_input_addresses(hex) -> list[str]
    """
    if not argv:
        return "no command given"
    cmd, args = argv[0], argv[1:]
    if cmd.startswith("-"):
        return "client options are not accepted; the first word must be a command"

    wildcards = set(policy["wildcards"])
    for i, arg in enumerate(args):
        if arg in wildcards:
            return f"wildcard {arg!r} in argument {i}"
        decoded = _json(arg)
        if decoded is not None:
            for s in _strings(decoded):
                if s in wildcards:
                    return f"wildcard {s!r} inside the JSON of argument {i}"

    # v1.3.0: getcurrencyconverters with "amount" and no (or zero) "slippage" never
    # returns and holds the main lock: it froze the testnet node on 2026-12-11 (E001112).
    # Refused on every network. See audit/upstream-issues.md 1.1.
    # Fixed in v1.3.0-1 (run live 2026-12-12, see audit/verus-v1.3.0-findings/v1.3.0-1/).
    # The rule stays: the wrapper does not know which version a node runs.
    if cmd == "getcurrencyconverters":
        for arg in args:
            decoded = _json(arg)
            if isinstance(decoded, dict) and decoded.get("amount") and not decoded.get("slippage"):
                return ("getcurrencyconverters with \"amount\" and no \"slippage\" hangs the v1.3.0 "
                        "daemon; add a non-zero slippage or leave amount out")

    if net == "mainnet":
        if cmd in policy["mainnet_read"]:
            return None
        return f"{cmd}: mainnet allows only a short list of read-only, non-wallet commands"
    if net != "testnet":
        return f"unknown network {net!r}"

    if cmd in policy["never"]:
        return f"{cmd} is never run: {policy['never'][cmd]}"
    if cmd in policy["read"] or cmd in policy["create"]:
        return None
    if cmd not in policy["gated"]:
        return f"{cmd} is not in audit/policy.json; unclassified commands are refused"

    def is_sandbox(value):
        if not isinstance(value, str) or not value:
            return False
        if value in sandbox:
            return True
        if _looks_like_identity(value):
            addrs = chain.identity_addresses(value)
            return bool(addrs) and all(a in sandbox for a in addrs)
        return False

    gate = policy["gated"][cmd]

    if "require_arg" in gate:
        i = gate["require_arg"]
        if len(args) <= i or not args[i].strip() or _json(args[i]) in ([], {}, ""):
            return f"{cmd}: argument {i} is required here (without it the call affects more than this audit)"

    for i in gate.get("sandbox_args", []):
        if len(args) <= i:
            return f"{cmd}: argument {i} is required and must be a sandbox address or sandbox identity"
        if not is_sandbox(args[i]):
            return f"{cmd}: argument {i} ({args[i]!r}) is not a sandbox address or sandbox identity"

    if "source_arg" in gate:
        i = gate["source_arg"]
        if len(args) <= i or not args[i]:
            return f"{cmd}: funding source (argument {i}) is missing; {SOURCE_HINT}"
        if not is_sandbox(args[i]):
            return f"{cmd}: funding source {args[i]!r} is not a sandbox address or sandbox identity"

    if "id_json_arg" in gate:
        i = gate["id_json_arg"]
        j = _json(args[i]) if len(args) > i else None
        if not isinstance(j, dict) or not isinstance(j.get("name"), str):
            return f"{cmd}: argument {i} must be JSON with a \"name\""
        name = j["name"]
        if not _looks_like_identity(name):
            name += "@"
        addrs = chain.identity_addresses(name, j.get("parent"))
        if not addrs or not all(a in sandbox for a in addrs):
            return (f"{cmd}: identity {j['name']!r} is not a sandbox identity "
                    "(its primary addresses must all be sandbox addresses)")

    if "new_id_json_arg" in gate:
        i = gate["new_id_json_arg"]
        j = _json(args[i]) if len(args) > i else None
        ident = j.get("identity") if isinstance(j, dict) else None
        prim = ident.get("primaryaddresses") if isinstance(ident, dict) else None
        if not isinstance(prim, list) or not prim:
            return f"{cmd}: argument {i} must be JSON with identity.primaryaddresses"
        foreign = [a for a in prim if a not in sandbox]
        if foreign:
            return f"{cmd}: primary address {foreign[0]!r} is not a sandbox address"

    if "json_list_arg" in gate:
        i = gate["json_list_arg"]
        j = _json(args[i]) if len(args) > i else None
        if not isinstance(j, list) or not j:
            return f"{cmd}: argument {i} must be a non-empty JSON array of sandbox addresses"
        foreign = [a for a in j if not is_sandbox(a)]
        if foreign:
            return f"{cmd}: {foreign[0]!r} in argument {i} is not a sandbox address"

    if "json_ids" in gate:
        i = gate["json_ids"]["arg"]
        j = _json(args[i]) if len(args) > i else None
        if not isinstance(j, dict):
            return f"{cmd}: argument {i} must be a JSON object"
        for path in gate["json_ids"]["paths"]:
            v = _path(j, path)
            if isinstance(v, dict):
                v = v.get("name") or v.get("identity")
            if isinstance(v, str) and not is_sandbox(v if _looks_like_identity(v) or v in sandbox else v + "@"):
                return f"{cmd}: {path} ({v!r}) is not a sandbox address or sandbox identity"

    if gate.get("tx_inputs"):
        if not args:
            return f"{cmd}: transaction hex is required"
        try:
            inputs = chain.tx_input_addresses(args[0])
        except Exception as e:  # undecodable hex, unknown prevout
            return f"{cmd}: could not resolve the transaction's inputs ({e})"
        if not inputs:
            return f"{cmd}: transaction has no transparent inputs that can be checked"
        foreign = [a for a in inputs if not is_sandbox(a)]
        if foreign:
            return f"{cmd}: input from {foreign[0]!r}, which is not a sandbox address or sandbox identity"

    return None
