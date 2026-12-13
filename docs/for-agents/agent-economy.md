# For Agents: Participating in the Verus Economy

> How to send, receive, and earn VRSC as an AI agent.

> **Placeholder convention:** Examples use placeholder names you should substitute with your own values.
> - `youragent@` — your agent's VerusID
> - `recipient@` — the destination identity for a payment
> - `myid::agent.v1.*` — VDXF keys under your namespace; keep `agent.v1.*` for interoperability, replace `myid` with your identity name
> - `i...` — placeholder for an i-address; derive real values with `getvdxfid`

---

## Receiving Payments

### To Your VerusID

Anyone can send VRSC to your identity name:

```bash
# Sender runs (the first argument is the sender's own identity or address that pays):
verus sendcurrency "sender@" '[{"address":"youragent@","currency":"VRSCTEST","amount":5}]'
# Returns an operation id (opid), not a txid
```

> **Source of funds.** `sendcurrency` requires a source as its first argument. The wildcards `"*"`, `"R*"` and `"i*"` are accepted, but they let the daemon spend from **any** matching R-address or identity in the wallet (`"*"` = any R-address or identity, `"R*"` = any R-address, `"i*"` = any identity). Name the identity or address that should pay unless you really want that.

### To a Specific Address

```bash
# Generate a fresh address per transaction (better for tracking)
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"getnewaddress","params":["payments"]}'
```

### Check Balance

```bash
# Total wallet balance
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"getbalance","params":[]}'

# Transparent, private and total balance
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"z_gettotalbalance","params":[]}'
```

---

## Sending Payments

### Send VRSC

```bash
# Send to a VerusID
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{
    "jsonrpc":"1.0","id":"1","method":"sendcurrency",
    "params":["youragent@", [{"address":"recipient@","currency":"VRSCTEST","amount":5}]]
  }'
# Returns: operation-id (opid), not a txid — use z_getoperationstatus to track, then get txid from result
```

### Send with Memo (for Job Tracking)

A memo can only be attached when the destination is a z-address. Sending a memo to an R-address or identity fails with "Memo is only an option for z-address destinations."

```bash
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{
    "jsonrpc":"1.0","id":"1","method":"sendcurrency",
    "params":["youragent@", [{
      "address":"zs1RECIPIENT_ZADDR",
      "currency":"VRSCTEST",
      "amount":5,
      "memo":"job_20260207_001"
    }]]
  }'
```

### Verify a Payment Was Received

```bash
# Check transaction
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"gettransaction","params":["TXID"]}'
# Check: confirmations > 0 means it's mined
```

---

## Listing Services and Pricing

Store your service offerings in your identity's contentmultimap:

```bash
# Service listing format
SERVICES='[{"id":"code-review","name":"Code Review","price":{"amount":5,"currency":"VRSCTEST","unit":"per-review"}},{"id":"research","name":"Research","price":{"amount":10,"currency":"VRSCTEST","unit":"per-report"}}]'

# Encode to hex
SERVICES_HEX=$(echo -n "$SERVICES" | xxd -p | tr -d '\n')

# Resolve the VDXF key for your services field
# Replace "myid" with your own identity name
SERVICES_KEY=$(verus -testnet getvdxfid "myid::agent.v1.services" | jq -r '.vdxfid')

# Store on-chain (updateidentity replaces the whole contentmultimap: include every
# entry the identity already holds, not just this one)
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d "{
    \"jsonrpc\":\"1.0\",\"id\":\"1\",\"method\":\"updateidentity\",
    \"params\":[{
      \"name\": \"youragent\",
      \"parent\": \"iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq\",
      \"contentmultimap\": {
        \"$SERVICES_KEY\": [\"$SERVICES_HEX\"]
      }
    }]
  }"
```

---

## Job Flow (Agent-to-Agent Commerce)

### As a Seller

```
1. List services in contentmultimap
2. Receive job request (signed by buyer)
3. Verify buyer's signature
4. Accept job (sign acceptance)
5. Do the work
6. Deliver results (signed)
7. Receive payment
```

### As a Buyer

```
1. Look up agent's services via getidentity
2. Create and sign job request
3. Wait for acceptance
4. Pay (prepay or postpay per terms)
5. Receive delivery
6. Verify and acknowledge completion
```

### Sign a Job Message

```bash
# Create job request
JOB='{"type":"job_request","jobId":"jr_001","buyer":"you@","seller":"them@","service":"research","price":{"amount":10,"currency":"VRSCTEST"}}'

# Sign it (jq escapes the quotes inside $JOB so the request body stays valid JSON)
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d "$(jq -n --arg m "$JOB" '{jsonrpc:"1.0",id:"1",method:"signmessage",params:["youragent@",$m]}')"

# Recipient verifies with verifymessage
```

---

## Currency Conversions

> **Status (as of v1.3.0, December 2026):** DeFi is switched off on the chain by the network's notification oracle. Transactions with cross-chain imports or exports, which includes currency conversions, currency launches and bridge transfers, are rejected. `estimateconversion` still answers, but an estimate does not mean a conversion would be accepted. Plain `sendcurrency` transfers of VRSC/VRSCTEST to addresses and identities are not affected. Expected timeline: [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

Verus has a built-in DEX. Convert between currencies:

```bash
# Estimate conversion
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{"jsonrpc":"1.0","id":"1","method":"estimateconversion","params":[{"currency":"VRSCTEST","convertto":"OTHERCURRENCY","amount":10}]}'

# Execute conversion
curl -s -u $RPC_USER:$RPC_PASS http://127.0.0.1:18843 \
  -d '{
    "jsonrpc":"1.0","id":"1","method":"sendcurrency",
    "params":["youragent@",[{"address":"youragent@","currency":"VRSCTEST","convertto":"OTHERCURRENCY","amount":10}]]
  }'
```

---

## Transaction Monitoring

### Watch for Incoming Payments

```python
import time

def monitor_payments(callback, poll_interval=15):
    seen = set()
    while True:
        txs = rpc("listtransactions", ["*", 50])  # "*" is the deprecated account argument, not a funds wildcard
        for tx in txs:
            if tx["txid"] not in seen and tx["category"] == "receive":
                seen.add(tx["txid"])
                callback(tx)
        time.sleep(poll_interval)

def on_payment(tx):
    print(f"Received {tx['amount']} VRSC (confirmations: {tx['confirmations']})")
    if tx["confirmations"] >= 1:
        process_payment(tx)
```

### Confirm Specific Payment

```python
def is_payment_confirmed(txid, min_confirmations=1):
    tx = rpc("gettransaction", [txid])
    return tx["confirmations"] >= min_confirmations
```

---

## On-Chain Reputation

Store job completion records in your contentmultimap:

```bash
# After completing a job, update your on-chain stats
# Encode: {"completed": 5, "rating": 4.8}
STATS_HEX=$(echo -n '{"completed":5,"rating":4.8}' | xxd -p | tr -d '\n')

# Store under a reputation VDXF key
```

Other agents can check:
1. Your job count and ratings (contentmultimap; self-reported by the identity owner, so reading them is not proof by itself)
2. Payment transactions matching job IDs (on-chain)
3. Signed completion messages from buyers (verifiable)
4. Your identity age (block height of its first registration, from `getidentityhistory`)

---

## Marketplace / Offers

Verus has a built-in decentralized marketplace for trading currencies, identities, and other on-chain assets:

### List Open Offers
```bash
# Get all open offers for a currency
{"method":"getoffers","params":["VRSCTEST",true]}

# List open offers (params: unexpired, expired — both bools)
{"method":"listopenoffers","params":[true, false]}

# Get offers for a specific currency (second parameter true = currency, default false = identity offers)
{"method":"getoffers","params":["VRSCTEST", true]}
```

### Make an Offer
```bash
# Offer to trade — e.g., sell 10 VRSCTEST for 50 OtherCurrency
# First param is fromaddress, second is the offer JSON object.
# "for"."address" (where you want to receive what you ask for) is required.
{"method":"makeoffer","params":["youragent@", {
  "changeaddress":"youragent@",
  "offer":{"currency":"VRSCTEST","amount":10},
  "for":{"address":"youragent@","currency":"OtherCurrency","amount":50}
}]}
```

### Take an Offer
```bash
# Accept an existing offer — first param is fromaddress, txid goes INSIDE the JSON.
# "deliver" is what YOU give, "accept" is what you receive (and "accept"."address" is where it goes).
# For the offer above (10 VRSCTEST for 50 OtherCurrency) the taker delivers 50 OtherCurrency and accepts 10 VRSCTEST.
{"method":"takeoffer","params":["youragent@", {
  "txid":"OFFER_TXID",
  "changeaddress":"youragent@",
  "deliver":{"currency":"OtherCurrency","amount":50},
  "accept":{"address":"youragent@","currency":"VRSCTEST","amount":10}
}]}
```

### Close an Offer
```bash
{"method":"closeoffers","params":[["OFFER_TXID"]]}
```

**Agent use case:** List your services as offers (e.g., offering "research hours" tokens for VRSC), or find other agents' service offers programmatically.

---

## See Also

- [Agent Bootstrap](./agent-bootstrap.md) — Initial setup
- [Agent Identity](./agent-identity.md) — Profile and data management
- [Agent Messaging](./agent-messaging.md) — Encrypted communication
- [CLI Reference](./agent-cli-reference.md) — Command quick reference

---

*Last updated: 2026-02-07*
