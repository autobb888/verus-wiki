---
label: Address Index
icon: terminal
---


# Address Index Commands

> **Placeholder convention:** Examples in this reference use `<R-address>` for the queried address and `i...` to mark a placeholder currency i-address (substitute the real one from `getcurrency`). Commands shown were tested on VRSCTEST — only project-specific values have been genericized.

---

## getaddressbalance

> **Category:** Addressindex | **Version:** v1.3.0

Returns the balance for one or more addresses. Requires `-addressindex=1` to be enabled.

**Syntax**

```
getaddressbalance {"addresses": ["address", ...], "friendlynames": bool}
```

**Parameters**

| Parameter     | Type    | Required | Description |
|---------------|---------|----------|-------------|
| addresses     | array   | Yes      | Array of base58check encoded addresses |
| friendlynames | boolean | No       | Include friendly names keyed by currency i-addresses |

**Result**

```json
{
  "balance": 0,
  "received": 0,
  "currencybalance": {
    "iCurrencyID": 0.00000000
  },
  "currencyreceived": {
    "iCurrencyID": 0.00000000
  }
}
```

| Field    | Type    | Description |
|----------|---------|-------------|
| balance  | numeric | Current balance in satoshis |
| received | numeric | Total satoshis received (including change) |
| currencybalance | object | Per-currency balances keyed by currency i-address (values in currency units, not satoshis) |
| currencyreceived | object | Per-currency total received keyed by currency i-address (values in currency units) |
| currencynames | object | Only with `friendlynames: true`: currency i-address to currency name |

**Examples**

```bash
verus -testnet getaddressbalance '{"addresses": ["<R-address>"]}'
```

**Testnet output (address with multi-currency balance):**
```json
{
  "balance": 100000000000,
  "received": 100000000000,
  "currencybalance": {
    "i...": 1000.00000000,
    "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 1000.00000000
  },
  "currencyreceived": {
    "i...": 1000.00000000,
    "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 1000.00000000
  }
}
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `No information available for address` | Node not started with `-addressindex=1` (the index lookup fails; the daemon only logs `address index not enabled`) |
| `Invalid addresses` | Malformed address string inside the `addresses` array |

**Related Commands**

- [`getaddressutxos`](#getaddressutxos) — Get unspent outputs for an address
- [`getaddressdeltas`](#getaddressdeltas) — Get all changes for an address
- [`getaddresstxids`](#getaddresstxids) — Get transaction IDs for an address

**Notes**

- Requires the daemon to be started with `-addressindex=1`.
- Balance is returned in satoshis (1 VRSC = 100,000,000 satoshis).
- Can query multiple addresses at once — balances are aggregated.

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0 (addressindex enabled)

---

## getaddressdeltas

> **Category:** Addressindex | **Version:** v1.3.0

Returns all changes (deltas) for an address. Requires `-addressindex=1`.

**Syntax**

```
getaddressdeltas {"addresses": ["address"], "start": n, "end": n, "chaininfo": bool, "friendlynames": bool, "verbosity": n, "vdxftag": "string"}
```

**Parameters**

| Parameter     | Type    | Required | Description |
|---------------|---------|----------|-------------|
| addresses     | array   | Yes      | Array of base58check encoded addresses |
| start         | number  | No       | Start block height |
| end           | number  | No       | End block height |
| chaininfo     | boolean | No       | Include chain info (only with start/end) |
| friendlynames | boolean | No       | Include friendly names keyed by currency i-addresses |
| verbosity     | number  | No       | 0 (default) or 1 (include output info with reserve amounts) |
| vdxftag       | string  | No       | Optional X-address (indexId) to filter by VDXF tag |

**Result**

```json
[
  {
    "satoshis": 0,
    "txid": "...",
    "index": 0,
    "blockindex": 0,
    "height": 0,
    "spending": false,
    "address": "...",
    "blocktime": 0,
    "currencyvalues": {
      "iCurrencyID": 0.00000000
    }
  }
]
```

**Examples**

```bash
verus -testnet getaddressdeltas '{"addresses": ["<R-address>"], "start": 1356285, "end": 1356295}'
```

**Testnet output (trimmed to the first two of ten entries):**
```json
[
  {
    "satoshis": 100000000000,
    "txid": "<txid>",
    "index": 0,
    "blockindex": 1,
    "height": 1356291,
    "spending": false,
    "address": "<R-address>",
    "blocktime": 1797007519,
    "currencyvalues": {
      "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 1000.00000000
    }
  },
  {
    "satoshis": 0,
    "txid": "<txid>",
    "index": 1,
    "blockindex": 1,
    "height": 1356291,
    "spending": false,
    "address": "<R-address>",
    "blocktime": 1797007519,
    "currencyvalues": {
      "i...": 1000.00000000
    }
  },
  ...
]
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `No information available for address` | Node not started with `-addressindex=1` (the index lookup fails; the daemon only logs `address index not enabled`) |

**Related Commands**

- [`getaddressbalance`](#getaddressbalance) — Current balance
- [`getaddresstxids`](#getaddresstxids) — Just transaction IDs
- [`getaddressmempool`](#getaddressmempool) — Mempool-only deltas

**Notes**

- Use `start` and `end` to limit the block range and improve performance.
- Positive `satoshis` = received, negative = spent.
- The `vdxftag` filter is useful for querying VDXF-tagged outputs.

**Tested On**

- **VRSCTEST** — Block height: 1356295 | Version: v1.3.0

---

## getaddressmempool

> **Category:** Addressindex | **Version:** v1.3.0

Returns all mempool deltas for an address. Requires `-addressindex=1`.

**Syntax**

```
getaddressmempool {"addresses": ["address"], "friendlynames": bool, "verbosity": n}
```

**Parameters**

| Parameter     | Type    | Required | Description |
|---------------|---------|----------|-------------|
| addresses     | array   | Yes      | Array of base58check encoded addresses |
| friendlynames | boolean | No       | Include friendly names keyed by currency i-addresses |
| verbosity     | number  | No       | 0 (default) or 1 (include output info) |

**Result**

```json
[
  {
    "address": "...",
    "txid": "...",
    "index": 0,
    "satoshis": 0,
    "spending": false,
    "timestamp": 0,
    "prevtxid": "...",
    "prevout": 0
  }
]
```

**Examples**

```bash
verus -testnet getaddressmempool '{"addresses": ["<R-address>"]}'
```

**Testnet output (an address with a pending spend; empty array when nothing is pending):**
```json
[
  {
    "address": "<R-address>",
    "txid": "<txid>",
    "index": 0,
    "satoshis": -100000000000,
    "spending": true,
    "currencyvalues": {
      "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": -1000.00000000
    },
    "currencynames": {
      "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": "VRSCTEST"
    },
    "timestamp": 1797007740,
    "prevtxid": "<txid>",
    "prevout": 0
  }
]
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `No information available for address` | Node not started with `-addressindex=1` (the index lookup fails; the daemon only logs `address index not enabled`) |

**Related Commands**

- [`getaddressdeltas`](#getaddressdeltas) — Confirmed deltas
- [`getaddressbalance`](#getaddressbalance) — Current confirmed balance

**Notes**

- Only shows unconfirmed (mempool) transactions.
- `prevtxid` and `prevout` are present for spending transactions.
- Empty result means no pending mempool transactions for the address.

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0

---

## getaddresstxids

> **Category:** Addressindex | **Version:** v1.3.0

Returns the transaction IDs for one or more addresses. Requires `-addressindex=1`.

**Syntax**

```
getaddresstxids {"addresses": ["address"], "start": n, "end": n}
```

**Parameters**

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| addresses | array  | Yes      | Array of base58check encoded addresses |
| start     | number | No       | Start block height |
| end       | number | No       | End block height |

**Result**

```json
[
  "transactionid",
  ...
]
```

**Examples**

```bash
verus -testnet getaddresstxids '{"addresses": ["<R-address>"]}'
```

**Testnet output:**
```json
[
  "<txid>"
]
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `No information available for address` | Node not started with `-addressindex=1` (the index lookup fails; the daemon only logs `address index not enabled`) |

**Related Commands**

- [`getaddressbalance`](#getaddressbalance) — Balance summary
- [`getaddressdeltas`](#getaddressdeltas) — Full delta details
- [`getaddressutxos`](#getaddressutxos) — Unspent outputs

**Notes**

- Use `start`/`end` to limit the block range for large address histories.
- Returns deduplicated transaction IDs.

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0

---

## getaddressutxos

> **Category:** Addressindex | **Version:** v1.3.0

Returns all unspent outputs for one or more addresses. Requires `-addressindex=1`.

**Syntax**

```
getaddressutxos {"addresses": ["address"], "chaininfo": bool, "friendlynames": bool, "verbosity": n}
```

**Parameters**

| Parameter     | Type    | Required | Description |
|---------------|---------|----------|-------------|
| addresses     | array   | Yes      | Array of base58check encoded addresses |
| chaininfo     | boolean | No       | Include chain info with results |
| friendlynames | boolean | No       | Include friendly names keyed by currency i-addresses |
| verbosity     | number  | No       | 0 (default) or 1 (include detailed output info) |

**Result**

```json
[
  {
    "address": "...",
    "txid": "...",
    "outputIndex": 0,
    "isspendable": 1,
    "script": "...",
    "currencyvalues": {
      "iCurrencyID": 0.00000000
    },
    "satoshis": 0,
    "height": 0,
    "blocktime": 0
  }
]
```

**Examples**

```bash
verus -testnet getaddressutxos '{"addresses": ["<R-address>"]}'
```

**Testnet output (trimmed to the first two of ten entries; `currencyvalues` appears only on outputs that carry a non-native currency):**
```json
[
  {
    "address": "<R-address>",
    "txid": "<txid>",
    "outputIndex": 0,
    "isspendable": 1,
    "script": "76a914...88ac",
    "satoshis": 100000000000,
    "height": 1356291,
    "blocktime": 1797007519
  },
  {
    "address": "<R-address>",
    "txid": "<txid>",
    "outputIndex": 1,
    "isspendable": 1,
    "script": "1a0403...0075",
    "currencyvalues": {
      "i...": 1000.00000000
    },
    "satoshis": 0,
    "height": 1356291,
    "blocktime": 1797007519
  },
  ...
]
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `No information available for address` | Node not started with `-addressindex=1` (the index lookup fails; the daemon only logs `address index not enabled`) |

**Related Commands**

- [`getaddressbalance`](#getaddressbalance) — Aggregated balance
- [`getaddresstxids`](#getaddresstxids) — Transaction IDs only
- [`getaddressdeltas`](#getaddressdeltas) — All changes including spent

**Notes**

- Returns only unspent outputs (UTXOs), not spent ones.
- `script` is the hex-encoded scriptPubKey.
- `satoshis` values can be used to construct raw transactions.

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0

---

## getsnapshot

> **Category:** Addressindex | **Version:** v1.3.0

Returns a snapshot of (address, amount) pairs at the current height. Requires `-addressindex=1`.

**Syntax**

```
getsnapshot (top)
```

**Parameters**

| Parameter | Type    | Required | Description |
|-----------|---------|----------|-------------|
| top       | number  | No       | Only return this many addresses (top N richlist) |

**Result**

```json
{
  "addresses": [
    {
      "addr": "RMEBhzvATA8mrfVK82E5TgPzzjtaggRGN3",
      "amount": "100.0"
    }
  ],
  "total": 123.45,
  "average": 61.7,
  "utxos": 14,
  "total_addresses": 2,
  "start_height": 91,
  "ending_height": 91,
  "start_time": 1531982752,
  "end_time": 1531982752
}
```

| Field           | Type    | Description |
|-----------------|---------|-------------|
| addresses       | array   | List of address/amount pairs |
| total           | numeric | Total amount in snapshot |
| average         | numeric | Average amount per address |
| utxos           | number  | Total number of UTXOs |
| total_addresses | number  | Total number of addresses |
| start_height    | number  | Block height when snapshot began |
| ending_height   | number  | Block height when snapshot finished |
| start_time      | number  | Unix epoch time snapshot started |
| end_time        | number  | Unix epoch time snapshot finished |

**Examples**

```bash
## Get top 5 addresses by balance (the scan still covers the whole index)
verus -testnet getsnapshot 5

## Get full snapshot (can be very slow on large chains)
verus -testnet getsnapshot
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `"error": "no addressindex"` | Node not started with `-addressindex=1`; returned as a result object, not an RPC error |

**Related Commands**

- [`getaddressbalance`](#getaddressbalance) — Balance for specific addresses
- [`getaddressutxos`](#getaddressutxos) — UTXOs for specific addresses

**Notes**

- ⚠️ **Performance warning**: The command always scans the entire UTXO set (`top` only limits how many addresses are returned) and can take a very long time on chains with many addresses.
- Useful for generating richlist data or distribution analysis.
- The snapshot is taken at the current block height.

**Tested On**

- **VRSCTEST v1.3.0** — not run in the v1.3.0 audit (kept off the audit run list: it changes wallet or node state, exposes keys, or is heavy on a shared node); syntax checked against the v1.3.0 help text. Example output is from an earlier release.
- Note: A full snapshot timed out in an earlier test on a large UTXO set; `top` shortens the output, not the scan.