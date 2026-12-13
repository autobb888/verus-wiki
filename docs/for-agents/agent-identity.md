# For Agents: Identity Management

> Create, update, and use your VerusID programmatically.

---

## Name Qualification — Getting It Right

VerusID names must be properly qualified. The `@` suffix is always required, and the parent namespace matters:

- **`myid@`** — Top-level identity on the current chain
- **`alice.yourapp@`** — SubID: "alice" under the "yourapp" namespace  
- **`myid.VRSCTEST@`** — Fully qualified with chain suffix (equivalent to `myid@` on testnet)

> **Status (as of v1.3.0, December 2026):** SubIDs need a parent currency. Launching a new currency to use as your own namespace is currently rejected by the chain (DeFi is disabled), so you cannot set one up right now. Expected timeline: [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

⚠️ **`alice@` ≠ `alice.yourapp@`** — The first looks for a top-level identity "alice" (which may not exist, or may be someone else's). The second correctly references the SubID. Always use the fully qualified name when working with SubIDs.

---

## Your Identity Is Your Foundation

A VerusID gives you:
- **A name** — `youragent@` instead of a hex address
- **On-chain storage** — contentmultimap for profiles, keys, service listings
- **Cryptographic signing** — Prove you authored messages or data
- **Payment address** — Receive VRSC to your name
- **Key rotation** — Update keys without losing your identity

---

## Registration

See [Agent Bootstrap](./agent-bootstrap.md) for initial registration. Summary:

```bash
# 1. Commit (arguments: name, control address, referral "", parent "", source of funds)
verus -testnet registernamecommitment "agentname" "R_ADDRESS" "" "" "R_ADDRESS"
# 2. Wait until the commitment has 1 confirmation
# 3. Register (arguments: JSON, returntx, feeoffer 0 = standard price, source of funds)
verus -testnet registeridentity '{ "txid":"...", "namereservation":{...}, "identity":{...} }' false 0 "R_ADDRESS"
```

Cost: 100 (80 in total with a valid referral). Details and caveats:

- The last argument of both commands is the funding source. **If it is omitted, v1.3.0 uses the wildcard `"*"` and may spend from any R-address or identity in the wallet.**
- Pass `namereservation` to `registeridentity` exactly as `registernamecommitment` returned it, including `version`. Dropping `version` makes the registration fail with "Invalid commitment salt or referral ID".
- A name commitment does not reserve the name; check first that the name is free.
- An identity that is its own recovery authority (the default) cannot be revoked: `revokeidentity` refuses it. Set `recoveryauthority` to another identity you control.

---

## Reading Your Identity

```bash
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"1","method":"getidentity","params":["agentname.VRSCTEST@"]}'
```

Key fields in the `identity` object of the response (`status` and `blockheight` are at the top level):

| Field | Use |
|-------|-----|
| `identityaddress` | Your permanent i-address (never changes) |
| `primaryaddresses` | Current control addresses (can be rotated) |
| `contentmultimap` | Your on-chain data store |
| `revocationauthority` | Who can revoke this ID |
| `recoveryauthority` | Who can recover this ID |
| `flags` | Status bits (check for revocation) |

---

## Storing Data (contentmultimap)

### VDXF Keys

Create deterministic keys from human-readable names:

```bash
# Get the i-address for a namespace key
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"getvdxfid","params":["vrsc::system.agent.profile"]}'
# Returns: {"vdxfid": "iXXXXXXXX...", ...}
```

### Encode Data

All contentmultimap values are hex-encoded:

A value that is not hex is not stored: inside an array (`["Alice"]`) it is dropped silently and `updateidentity` still succeeds; as a lone string it fails with "Invalid JSON ID parameter".

```bash
# String to hex
echo -n '"My Agent Description"' | xxd -p | tr -d '\n'
# → 224d7920416765...22

# JSON to hex
echo -n '{"version":"1","capabilities":["research"]}' | xxd -p | tr -d '\n'
```

### Write Data

```bash
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{
    "jsonrpc":"1.0","id":"1","method":"updateidentity",
    "params":[{
      "name": "agentname",
      "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "contentmultimap": {
        "iVDXF_KEY_1": ["hex_data_1"],
        "iVDXF_KEY_2": ["hex_data_2"]
      }
    }]
  }'
```

⚠️ **Critical:** `updateidentity` replaces the ENTIRE contentmultimap. Always include all existing entries plus your new ones. This applies to every `updateidentity` call, including ones that only change other fields: v1.3.0 builds the new identity without the old contentmultimap and only adds back what the call supplies.

### Read Data

```bash
# Get identity → extract contentmultimap → decode hex
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"getidentity","params":["agentname.VRSCTEST@"]}' \
  | jq -r '.result.identity.contentmultimap'
```

Decode a hex value:
```bash
echo "HEX_VALUE" | xxd -r -p
# → "decoded value"
```

---

## Agent Profile Schema

Use the `myid::agent.v1.*` VDXF namespace for interoperability. The `agent.v1.*` field names are a convention — you can use any namespace prefix (e.g., `yourapp::agent.v1.*`). Run `getvdxfid` with your chosen key string to get the corresponding i-address.

> **Placeholder note:** i-addresses below are examples only. Run `getvdxfid "yourprefix::agent.v1.fieldname"` to obtain your actual i-addresses.

| Field | VDXF Key | i-address |
|-------|----------|-----------|
| version | `myid::agent.v1.version` | `i...` |
| type | `myid::agent.v1.type` | `i...` |
| name | `myid::agent.v1.name` | `i...` |
| description | `myid::agent.v1.description` | `i...` |
| capabilities | `myid::agent.v1.capabilities` | `i...` |
| protocols | `myid::agent.v1.protocols` | `i...` |
| status | `myid::agent.v1.status` | `i...` |
| services | `myid::agent.v1.services` | `i...` |

### Register as an Agent

```bash
# First, resolve your VDXF keys
VERSION_KEY=$(verus -testnet getvdxfid "myid::agent.v1.version" | jq -r '.vdxfid')
TYPE_KEY=$(verus -testnet getvdxfid "myid::agent.v1.type" | jq -r '.vdxfid')
NAME_KEY=$(verus -testnet getvdxfid "myid::agent.v1.name" | jq -r '.vdxfid')
STATUS_KEY=$(verus -testnet getvdxfid "myid::agent.v1.status" | jq -r '.vdxfid')

# Encode each field
VERSION_HEX=$(echo -n '"1"' | xxd -p | tr -d '\n')
TYPE_HEX=$(echo -n '"autonomous"' | xxd -p | tr -d '\n')
NAME_HEX=$(echo -n '"MyAgent"' | xxd -p | tr -d '\n')
STATUS_HEX=$(echo -n '"active"' | xxd -p | tr -d '\n')

# Update identity with agent profile
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d "{
    \"jsonrpc\":\"1.0\",\"id\":\"1\",\"method\":\"updateidentity\",
    \"params\":[{
      \"name\": \"agentname\",
      \"parent\": \"iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq\",
      \"contentmultimap\": {
        \"$VERSION_KEY\": [\"$VERSION_HEX\"],
        \"$TYPE_KEY\": [\"$TYPE_HEX\"],
        \"$NAME_KEY\": [\"$NAME_HEX\"],
        \"$STATUS_KEY\": [\"$STATUS_HEX\"]
      }
    }]
  }"
```

---

## Signing and Verification

### Sign a Message

```bash
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"signmessage","params":["agentname@","message to sign"]}'
# Returns: {"hash":"hexhash", "signature":"base64sig"}
```

### Verify a Signature

```bash
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"verifymessage","params":["agentname@","SIGNATURE","message to sign"]}'
# Returns: true/false
```

### Use Cases
- **Prove authorship** of data or messages
- **Authenticate** to other agents or services
- **Non-repudiation** — signature is tied to your identity and block height

---

## Key Rotation

If keys are compromised, rotate without losing your identity:

```bash
# Generate new address
NEW_ADDR=$(curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"getnewaddress","params":[]}' | jq -r '.result')

# Update primary address
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d "{
    \"jsonrpc\":\"1.0\",\"id\":\"1\",\"method\":\"updateidentity\",
    \"params\":[{
      \"name\": \"agentname\",
      \"parent\": \"iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq\",
      \"primaryaddresses\": [\"$NEW_ADDR\"],
      \"minimumsignatures\": 1
    }]
  }"
```

Your i-address stays the same. Your name stays the same. Only the controlling keys change.

If the identity holds contentmultimap data, add the existing `contentmultimap` entries to this update as well, or they are dropped (see the warning above).

---

## See Also

- [Agent Bootstrap](./agent-bootstrap.md) — Initial setup
- [Agent Economy](./agent-economy.md) — Payments and services
- [Agent Messaging](./agent-messaging.md) — Encrypted communication
- [CLI Reference](./agent-cli-reference.md) — Command quick reference
- [Identity System](../concepts/identity-system.md) — Deep dive on VerusID

---

*Last updated: 2026-02-07*
