---
label: Raw Transactions
icon: terminal
---


# Raw Transactions Commands


---

## createrawtransaction

> **Category:** Rawtransactions | **Version:** v1.3.0

Create a transaction spending the given inputs and sending to the given addresses. Returns a hex-encoded raw transaction. The transaction is **not signed** and is **not stored** in the wallet or transmitted to the network.

**Syntax**

```
createrawtransaction [{"txid":"id","vout":n},...] {"address":amount,...} (locktime) (expiryheight)
```

**Parameters**

| Parameter    | Type    | Required | Description |
|--------------|---------|----------|-------------|
| transactions | array   | Yes      | Array of input objects with `txid`, `vout`, and optional `sequence` |
| addresses    | object  | Yes      | Object with addresses as keys and amounts as values |
| locktime     | numeric | No       | Raw locktime (default 0). Non-0 also locktime-activates inputs |
| expiryheight | numeric | No       | Expiry height (default: nextblockheight+40 post-Blossom) |

**Address object format**

```json
{
  "address": 0.01,
  "address": {"currency": 0.01},
  "data": "hex"
}
```

**Result**

| Type   | Description |
|--------|-------------|
| string | Hex string of the unsigned raw transaction |

**Examples**

```bash
verus -testnet createrawtransaction '[{"txid":"myid","vout":0}]' '{"myaddress":0.01}'

## With OP_RETURN data
verus -testnet createrawtransaction '[{"txid":"myid","vout":0}]' '{"myaddress":0.01,"data":"00010203"}'
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `Invalid parameter` | Malformed JSON input |
| `Invalid address: <address>` | Invalid destination address |

**Related Commands**

- [`fundrawtransaction`](#fundrawtransaction) — Add inputs to fund the transaction
- [`signrawtransaction`](#signrawtransaction) — Sign the transaction
- [`sendrawtransaction`](#sendrawtransaction) — Broadcast signed transaction
- [`decoderawtransaction`](#decoderawtransaction) — Inspect the raw transaction

**Notes**

- This creates an **unsigned** transaction. Use `signrawtransaction` before broadcasting.
- Typical workflow: `createrawtransaction` → `fundrawtransaction` → `signrawtransaction` → `sendrawtransaction`.
- The `data` key creates an OP_RETURN output.
- Supports multi-currency outputs via the object value format.

**Tested On**

- **VRSCTEST** — Block height: 1356302 | Version: v1.3.0 (built and decoded without broadcasting)

---

## decoderawtransaction

> **Category:** Rawtransactions | **Version:** v1.3.0

Return a JSON object representing the serialized, hex-encoded transaction.

**Syntax**

```
decoderawtransaction "hexstring"
```

**Parameters**

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| hex       | string | Yes      | The transaction hex string |

**Result**

| Field          | Type    | Description |
|----------------|---------|-------------|
| txid           | string  | The transaction id |
| overwintered   | boolean | The Overwintered flag |
| version        | numeric | The version |
| versiongroupid | string  | Version group id (Overwintered txs) |
| locktime       | numeric | The lock time |
| expiryheight   | numeric | Last valid block height for mining (Overwintered txs) |
| vin            | array   | Array of inputs |
| vout           | array   | Array of outputs |
| vjoinsplit     | array   | JoinSplit data (version >= 2) |

**Examples**

```bash
## First get a raw transaction hex
verus -testnet getrawtransaction "41f81eb254c992deab0dd5e9fa09f6d036e1ce267ac1c38d8d04f84c663281f5"

## Then decode it
verus -testnet decoderawtransaction "0400008085202f8902babaced4..."
```

**Testnet output (truncated):**
```json
{
  "txid": "41f81eb254c992deab0dd5e9fa09f6d036e1ce267ac1c38d8d04f84c663281f5",
  "overwintered": true,
  "version": 4,
  "versiongroupid": "892f2085",
  "locktime": 0,
  "expiryheight": 1356314,
  "vin": [
    {
      "txid": "e618d174cda84db7f04af89168fa2acd920fb81e11e74d8735e95e02d4cebaba",
      "vout": 0,
      "addresses": ["<R-address>"],
      "minrequired": 1,
      "scriptSig": { "asm": "...", "hex": "..." },
      "value": 0.00000000,
      "valueSat": 0,
      "address": "<R-address>",
      "sequence": 4294967295
    },
    ...
  ],
  "vout": [...],
  "vjoinsplit": [],
  "valueBalance": 0.00000000,
  "vShieldedSpend": [],
  "vShieldedOutput": []
}
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `TX decode failed` | Invalid or corrupted hex string |

**Related Commands**

- [`getrawtransaction`](#getrawtransaction) — Get raw hex from a txid
- [`decodescript`](#decodescript) — Decode a script
- [`createrawtransaction`](#createrawtransaction) — Create raw transactions

**Notes**

- Read-only operation — does not modify the wallet or blockchain.
- Useful for inspecting transactions before signing or broadcasting.
- The `addresses` field in `vin` shows the spending addresses.

**Tested On**

- **VRSCTEST** — Block height: 1356302 | Version: v1.3.0

---

## decodescript

> **Category:** Rawtransactions | **Version:** v1.3.0

Decode a hex-encoded script.

**Syntax**

```
decodescript "hex"
```

**Parameters**

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| hex       | string | Yes      | The hex encoded script |

**Result**

```json
{
  "type": "type",
  "reqSigs": 1,
  "addresses": ["address"],
  "p2sh": "address"
}
```

| Field          | Type    | Description |
|----------------|---------|-------------|
| type           | string  | Output type (e.g., pubkeyhash, scripthash, multisig) |
| spendableoutput| boolean | Whether the output is spendable |
| reqSigs        | numeric | Required signatures |
| addresses      | array   | Decoded addresses |
| p2sh           | string  | P2SH address wrapping this script |

**Examples**

```bash
## Decode a standard P2PKH script
verus -testnet decodescript "76a91489abcdefabbaabbaabbaabbaabbaabbaabbaabba88ac"
```

**Testnet output:**
```json
{
  "type": "pubkeyhash",
  "spendableoutput": true,
  "reqSigs": 1,
  "addresses": [
    "RMq8TyhrWAY76qY2EUcQfxW7GhNpnwvsSC"
  ],
  "p2sh": "bS8xsSnoTMoWXr26adY8pZwyLvadMh3nWr"
}
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `argument must be hexadecimal string (not '<input>')` | Non-hex characters in input |

**Related Commands**

- [`decoderawtransaction`](#decoderawtransaction) — Decode a full transaction
- [`createrawtransaction`](#createrawtransaction) — Create raw transactions

**Notes**

- Useful for analyzing scripts from transaction outputs.
- The `p2sh` field shows what the P2SH address would be if this script were wrapped.
- `spendableoutput` indicates if the script type is recognized as spendable.
- The help text lists `asm` and `hex` fields, but v1.3.0 does not return them.

**Tested On**

- **VRSCTEST** — Block height: 1356302 | Version: v1.3.0

---

## fundrawtransaction

> **Category:** Rawtransactions | **Version:** v1.3.0

Add inputs to a transaction until it has enough value to meet its output value. Adds one change output to the outputs. Existing inputs are not modified.

**Syntax**

```
fundrawtransaction "hexstring" '[utxos]' (changeaddress) (explicitfee)
```

**Parameters**

| Parameter     | Type   | Required | Description |
|---------------|--------|----------|-------------|
| hexstring     | string | Yes      | Hex string of the raw transaction |
| objectarray   | array  | No       | UTXOs to select from for funding |
| changeaddress | string | No       | Address to send change to |
| explicitfee   | number | No       | Use this fee instead of default (only with UTXO list) |

**Result**

```json
{
  "hex": "value",
  "fee": 0.0001,
  "changepos": 1
}
```

| Field     | Type    | Description |
|-----------|---------|-------------|
| hex       | string  | The resulting funded raw transaction (hex) |
| fee       | numeric | The fee added to the transaction |
| changepos | numeric | Position of the added change output, or -1 |

**Examples**

```bash
## Create an empty transaction
verus -testnet createrawtransaction "[]" '{"myaddress":0.01}'

## Fund it
verus -testnet fundrawtransaction "rawtransactionhex"

## Sign it
verus -testnet signrawtransaction "fundedtransactionhex"

## Send it
verus -testnet sendrawtransaction "signedtransactionhex"
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `Insufficient funds` | Wallet doesn't have enough balance |
| `TX decode failed` | Invalid hex string |

**Related Commands**

- [`createrawtransaction`](#createrawtransaction) — Create the initial transaction
- [`signrawtransaction`](#signrawtransaction) — Sign after funding
- [`sendrawtransaction`](#sendrawtransaction) — Broadcast signed transaction

**Notes**

- Inputs added by this command are **not signed** — use `signrawtransaction` afterward.
- Previously signed inputs may need to be re-signed since inputs/outputs have been modified.
- The optional UTXO list allows controlling which inputs are used for funding.
- **Changed in v1.3.0-1** (from the source, `src/wallet/rpcwallet.cpp`; not run):
  - Without a UTXO list, a transaction that has currency (non-native) outputs or shielded value is now funded from the wallet's own spendable outputs, with change sent to a new wallet address. A transparent, native-only transaction is funded the way it was before.
  - UTXOs in the list that are already inputs of the transaction, or already spent by a transaction in the mempool, are skipped.
  - Native change too small to relay is added to the fee and no change output is made (`changepos` is -1).
  - New errors: "Transaction has an input that is spent or unknown to this node", "Transaction has an invalid output" and "Funded transaction is too large".

**Tested On**

- **VRSCTEST v1.3.0** — not run in the v1.3.0 audit (it would read or spend from the whole wallet); syntax checked against the v1.3.0 help text. Example output is from an earlier release.

---

## getrawtransaction

> **Category:** Rawtransactions | **Version:** v1.3.0

Return the raw transaction data. If verbose=0, returns hex-encoded data. If verbose is non-zero, returns a JSON object with transaction details.

**Syntax**

```
getrawtransaction "txid" (verbose)
```

**Parameters**

| Parameter | Type    | Required | Description |
|-----------|---------|----------|-------------|
| txid      | string  | Yes      | The transaction id |
| verbose   | numeric | No       | 0 (default) returns hex string; non-zero returns JSON object |

**Result**

**If verbose=0:** hex-encoded transaction string.

**If verbose>0:** JSON object with `txid`, `version`, `vin`, `vout`, `blockhash`, `confirmations`, `time`, `blocktime`, and more.

**Examples**

```bash
## Get raw hex
verus -testnet getrawtransaction "41f81eb254c992deab0dd5e9fa09f6d036e1ce267ac1c38d8d04f84c663281f5"
```

**Testnet output (truncated):**
```
0400008085202f8902babaced4025ee935874de7111eb80f92cd2afa6891f84af0b74da8cd74d118e6...
```

```bash
## Get verbose JSON
verus -testnet getrawtransaction "41f81eb254c992deab0dd5e9fa09f6d036e1ce267ac1c38d8d04f84c663281f5" 1
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `No information available about transaction` | Transaction not in mempool and no unspent output exists (need `-txindex`) |
| `parameter 1 must be hexadecimal string (not '<input>')` | Malformed txid |

**Related Commands**

- [`decoderawtransaction`](#decoderawtransaction) — Decode raw hex to JSON
- [`sendrawtransaction`](#sendrawtransaction) — Broadcast a transaction

**Notes**

- By default, this only works for transactions in the mempool or with unspent outputs.
- To query any transaction, start the node with `-txindex` command line option.
- Verbose mode (1) returns the same data as `decoderawtransaction` plus block info.

**Tested On**

- **VRSCTEST** — Block height: 1356302 | Version: v1.3.0

---

## sendrawtransaction

> **Category:** Rawtransactions | **Version:** v1.3.0

Submits a raw transaction (serialized, hex-encoded) to the local node and network.

**Syntax**

```
sendrawtransaction "hexstring" (allowhighfees)
```

**Parameters**

| Parameter     | Type    | Required | Description |
|---------------|---------|----------|-------------|
| hexstring     | string  | Yes      | The hex string of the signed raw transaction |
| allowhighfees | boolean | No       | Allow high fees (default: false) |

**Result**

| Type   | Description |
|--------|-------------|
| string | The transaction hash in hex |

**Examples**

```bash
## Typical workflow
verus -testnet createrawtransaction '[{"txid":"mytxid","vout":0}]' '{"myaddress":0.01}'
verus -testnet signrawtransaction "myhex"
verus -testnet sendrawtransaction "signedhex"
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `TX decode failed` | Invalid hex string |
| `Missing inputs` | Referenced inputs don't exist or are already spent |
| `transaction already in block chain` | Transaction was already confirmed |
| `absurdly high fees <txid>, <fee> > <limit>` | Fee exceeds safety threshold (use `allowhighfees` to override) |
| `16: mandatory-script-verify-flag-failed` | Transaction not properly signed |

**Related Commands**

- [`createrawtransaction`](#createrawtransaction) — Create the transaction
- [`signrawtransaction`](#signrawtransaction) — Sign before sending
- [`fundrawtransaction`](#fundrawtransaction) — Add inputs for funding

**Notes**

- The transaction must be fully signed before broadcasting.
- Typical workflow: `createrawtransaction` → `fundrawtransaction` → `signrawtransaction` → `sendrawtransaction`.
- Use `allowhighfees=true` to bypass the high-fee safety check.
- Sending the same signed transaction twice returns the same txid. Once an input has been spent by another transaction, sending a transaction that uses it fails with `16: bad-txns-inputs-spent`.

**Tested On**

- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## signrawtransaction

> **Category:** Rawtransactions | **Version:** v1.3.0

Sign inputs for a raw transaction (serialized, hex-encoded).

**Syntax**

```
signrawtransaction "hexstring" ([prevtxs]) ([privatekeys]) (sighashtype) (branchid)
```

**Parameters**

| Parameter   | Type   | Required | Description |
|-------------|--------|----------|-------------|
| hexstring   | string | Yes      | The transaction hex string |
| prevtxs     | array  | No       | Previous dependent transaction outputs (or null) |
| privatekeys | array  | No       | Private keys for signing (or null to use wallet) |
| sighashtype | string | No       | Signature hash type (default: ALL) |
| branchid    | string | No       | Hex consensus branch id to sign with |

**Sighash types**

`ALL`, `NONE`, `SINGLE`, `ALL|ANYONECANPAY`, `NONE|ANYONECANPAY`, `SINGLE|ANYONECANPAY`

**prevtxs format**

```json
[
  {
    "txid": "id",
    "vout": 0,
    "scriptPubKey": "hex",
    "redeemScript": "hex",
    "amount": 0.01
  }
]
```

**Result**

```json
{
  "hex": "value",
  "complete": true,
  "errors": []
}
```

| Field    | Type    | Description |
|----------|---------|-------------|
| hex      | string  | The signed raw transaction hex |
| complete | boolean | Whether all inputs are fully signed |
| errors   | array   | Script verification errors (if any) |

**Examples**

```bash
verus -testnet signrawtransaction "myhex"
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `Input not found or already spent` | Referenced UTXO doesn't exist |
| `Operation not valid with the current stack size` (in the `errors` array) | Script requires keys not in wallet |

**Related Commands**

- [`createrawtransaction`](#createrawtransaction) — Create the transaction
- [`fundrawtransaction`](#fundrawtransaction) — Add funding inputs
- [`sendrawtransaction`](#sendrawtransaction) — Broadcast after signing

**Notes**

- If no private keys are provided, the wallet's keys are used.
- Check `complete` in the result — if false, more signatures are needed (e.g., multisig).
- The `branchid` parameter allows signing with consensus rules ahead of the node's current height.

**Tested On**

- **VRSCTEST** — Block height: 1356302 | Version: v1.3.0 (signed a transaction without broadcasting it)