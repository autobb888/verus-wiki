---
label: Multichain
icon: terminal
---

# Multichain Commands

> **Placeholder convention:** Examples in this reference use `yourapp` as an example token/currency name, `i...` to mark a placeholder i-address (substitute the real one from `getcurrency`), and `<block-height>` for a placeholder block number. Output blocks were captured on VRSCTEST; only these project-specific values have been genericized. Sections whose **Tested On** note still says v1.2.14-2 were not re-run against v1.3.0.

> **Status (as of v1.3.0, December 2026):** DeFi is disabled on the chain right now. A notification-oracle switch rejects every transaction that contains a cross-chain import or export. That covers defining any currency or token (including a plain centralized token), conversions, pre-conversions, minting and burning, and sending to another chain with `exportto`. `definecurrency` still builds the transaction, but broadcasting it fails with `bad-txns-failed-precheck`. Plain transfers (`sendcurrency` of the native coin to an address or identity) and all read-only commands on this page still work. Examples for the blocked features could not be re-run against v1.3.0; they are checked against the help text and source only, and they will be re-tested when DeFi is re-enabled.

---

## addmergedblock

> **Category:** Multichain | **Version:** v1.2.x+

⚠️ DOCUMENTED FROM HELP — Adds a fully prepared block and its header to the current merge mining queue.

**Syntax**

```bash
addmergedblock "hexdata" "name" "rpchost" rpcport "userpass"
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `hexdata` | string | Yes | The hex-encoded, complete, unsolved block data to add. `nTime` and `nSolution` are replaced. |
| 2 | `name` | string | Yes | Name of the chain to merge mine (must be a known currency or chain) |
| 3 | `rpchost` | string | Yes | Host address for RPC connection |
| 4 | `rpcport` | int | Yes | Port address for RPC connection |
| 5 | `userpass` | string | Yes | Credentials for login to RPC |

All five are required positional arguments (the daemon rejects any other count); parameters 2–5 are **not** a JSON object, although the help text's own examples show one. Default action when adding would exceed available space is to replace the choice with the least ROI if the new block provides more.

**Result**

| Value | Description |
|-------|-------------|
| `"deserialize-invalid"` | Block could not be deserialized and was rejected as invalid |
| `"blocksfull"` | Block did not exceed others in estimated ROI, and there was no room for an additional merge mined block |
| `{"nextblocktime": n}` | Block has invalid time and must be remade with time returned |
| `null` (no output) | Block was added to the merge mining queue |

**Examples**

```bash
verus addmergedblock "hexdata" "chainname" "127.0.0.1" portnum "rpcuser:rpcpassword"
```

```bash
curl --user rpcuser:rpcpassword --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"addmergedblock","params":["hexdata","chainname","127.0.0.1",portnum,"rpcuser:rpcpassword"]}' -H 'content-type:text/plain;' http://127.0.0.1:27486/
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `deserialize-invalid` | Invalid or corrupted hex block data |
| `blocksfull` | Merge mining slots full and new block has lower ROI |

**Related Commands**

- [`getblocktemplate`](mining.md#getblocktemplate) — Get block template for mining
- [`submitblock`](mining.md#submitblock) — Submit a mined block

**Notes**

- Used for merge mining operations where multiple chains share proof-of-work.
- The daemon manages merge mining slots and automatically compares ROI to decide which blocks to keep.
- `nTime` and `nSolution` fields in the provided block data are replaced by the daemon.
- `rpcport` is read as a JSON number. The command-line client sends arguments that are not in its conversion table as strings, so call this method through JSON-RPC (the `curl` form above) with a numeric port.
- Not run in the v1.3.0 audit (the wrapper keeps `addmergedblock` on its never-run list): checked against the help text and `src/rpc/pbaasrpc.cpp` only.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990
- ⚠️ Not directly tested — requires active merge mining setup

---

## clearrawmempool

> **Category:** Multichain | **Version:** v1.2.x+

Clears this node's mempool and, depending on the argument, all or some of its internal caches.

**Syntax**

```bash
clearrawmempool '["cachetype1","cachetype2",...]'
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `cachetypes` | array | No | Array of cache types to clear (at most 5 entries). If omitted, **all** caches are cleared. |

**Valid cache types**

| Type | Description |
|------|-------------|
| `evidence` | Notarization evidence transactions |
| `reservetransfer` | Reserve transfer transactions |
| `offermap` | Marketplace offer map cache |
| `chaintransfer` | Cross-chain transfer transactions |
| `priorconversion` | Prior conversion transactions |

**Result**

No output on success.

**Examples**

**Clear all mempool caches**

```bash
verus -testnet clearrawmempool
```

*(No output on success)*

**Clear only specific cache types**

```bash
verus -testnet clearrawmempool '["offermap","evidence"]'
```

**Clear only offer-related cache**

```bash
verus -testnet clearrawmempool '["offermap"]'
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Parse error | Invalid JSON array format |

**Related Commands**

- [`getrawmempool`](blockchain.md#getrawmempool) — View current mempool contents
- [`getmempoolinfo`](blockchain.md#getmempoolinfo) — Get mempool statistics

**Notes**

- **Use with caution** — clearing the mempool removes unconfirmed transactions from this node's view.
- The array only selects which caches are cleared. The mempool itself is cleared on every successful call, with or without an array, and `[]` clears the mempool but no caches.
- In v1.3.0 the loop over the array is bounded by the number of command arguments (one), so only the **first** entry of the array is acted on: `'["offermap","evidence"]'` clears the offer map cache only. An unknown first entry is rejected; unknown later entries are not read. Source only.
- Useful for troubleshooting stuck transactions or clearing stale cross-chain data.
- Only affects the local node's mempool; does not affect other nodes on the network.
- Transactions will be re-received from peers if they are still valid.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990
- Not run in the v1.3.0 audit (the wrapper keeps `clearrawmempool` on its never-run list: it would drop the owner's mempool). Checked against the help text and `src/rpc/blockchain.cpp:722-790`.

---

## definecurrency

> **Category:** Multichain | **Version:** v1.2.x+

Defines a new blockchain currency, either as an independent PBaaS blockchain or as a token on this blockchain. It also spends the identity the currency is named after and marks it as having an active currency.

> **Status (as of v1.3.0, December 2026):** `definecurrency` only builds and signs the transaction; nothing is broadcast until you pass the returned `hex` to `sendrawtransaction`. With DeFi disabled on the chain, that broadcast is rejected (`bad-txns-failed-precheck`; the daemon log says "All DeFi functions temporarily disabled for security alert by notification oracle"). This was observed for a plain centralized token (`options` 32, `proofprotocol` 2) on VRSCTEST, so it affects every currency definition, not only baskets. The examples below are checked against the help text and source only.

**Syntax**
```bash
verus definecurrency '{"name":"coinortokenname",...}' ('{"name":"fractionalgatewayname",...}') ...
```

**Parameters**
The primary argument is a JSON object with the currency definition:

| Name | Type | Required | Description |
|------|------|----------|-------------|
| name | string | ✅ | Name of an existing identity that has no active or pending currency. The identity must be rooted on this chain and the wallet must be able to sign for it |
| options | int | optional | Bitfield (default 0 when omitted, which is a plain, non-fractional currency): 0x1=FRACTIONAL, 0x2=IDRESTRICTED, 0x4=IDSTAKING, 0x8=IDREFERRALS, 0x10=IDREFERRALSREQUIRED, 0x20=TOKEN, 0x100=IS_PBAAS_CHAIN. The help text lists 0x40 as reserved; the source also defines 0x80 (gateway), 0x200 (gateway converter), 0x400 (gateway name controller), 0x800 (NFT token) and 0x1000 (no IDs) |
| idregistrationfees | number | help: required | Price of an identity in this currency's namespace. The help text marks it required; the source falls back to 100 when it is omitted |
| idreferrallevels | int | help: required | How many levels ID referrals go back in reward. The help text marks it required; the source falls back to 3 when it is omitted |
| idimportfees | number | optional | Fee to import an identity into this currency's system (not in the help text, read by the source; default 0.02) |
| proofprotocol | int | optional | Default 1. 1=PROOF_PBAASMMR (decentralized, Verus MMR proof), 2=PROOF_CHAINID (centralized: the identity holder can mint, burn and change weights; not valid for a PBaaS chain), 3=PROOF_ETHNOTARIZATION |
| notarizationprotocol | int | optional | Default 1. In the source: 1=auto-notarization, 2=confirmation by the listed notaries, 3=the chain identity is the sole notary. The help text's wording (PBAASMMR / CHAINID / ETHNOTARIZATION) is out of date |
| startblock | int | optional | Block that must be notarized into block 1 of a PBaaS chain. The daemon never uses a value lower than `expiryheight` (default current height + 20) |
| endblock | int | optional | Block after which the currency's life ends (0 = no end). If set, it must be at least 480 blocks after the start block |
| currencies | array | optional | Reserve currencies backing this currency. A fractional currency needs at least one, must include this chain's native coin, and can have up to 20 reserves in v1.3.0 (10 before; the release notes say the 20-reserve limit is for new definitions after the cleanup window closes on 2026-12-18) |
| weights | array | optional | Weight of each reserve currency (for fractional). Weights are relative: the daemon normalizes them to a total of 100%. No reserve may fall below 5%, before, during or after launch |
| conversions | array | optional | Pre-launch conversion ratio overrides |
| minpreconversion | array | optional | Minimum in each currency to launch |
| maxpreconversion | array | optional | Maximum in each currency allowed |
| initialcontributions | array | optional | Initial contribution in each currency. A fractional currency needs one entry for every reserve |
| initialsupply | number | required (fractional) | Supply after conversion of contributions, before preallocation. Must be non-zero for a fractional currency |
| prelaunchdiscount | number | optional | Discount on final price at launch for <100% fractional |
| prelaunchcarveout | number | optional | % of pre-converted amounts from reserves |
| preallocations | array | optional | `[{"identity":amount},...]` pre-allocated amounts |
| gatewayconvertername | string | optional | Name of co-launched gateway converter (PBaaS chain or gateway only) |
| blocktime | int | optional | Target seconds between blocks (default: 60; allowed 10 to 120). Only read when `eras` is given |
| powaveragingwindow | int | optional | Blocks to look back for DAA (default: 45; allowed 20 to 180). Only read when `eras` is given |
| notarizationperiod | int | optional | Minimum number of blocks between notarizations (default: the number of blocks in 10 minutes, so 10 at a 60-second block time; minimum 5). Only read when `eras` is given |
| eras | array | optional | Up to 3 eras: `[{"reward":n,"decay":n,"halving":n,"eraend":n},...]`. Needed for a PBaaS chain; a token must not have them |
| nodes | array | optional | Up to 5 nodes: `[{"networkaddress":"ip:port","nodeidentity":"name@"},...]`. Required for a PBaaS chain |
| notaries | array | optional | List of notary identities for PBaaS chains: `["identity",...]` |
| minnotariesconfirm | int | optional | Minimum unique notary signatures required for auto-notarization (only read when `notaries` is given) |
| expiryheight | int | optional | Block height at which the definition transaction expires (default: current height + 20) |

Up to 14 definition objects can be passed: the first defines the currency, and the following ones define a gateway converter or reserve currencies that have to be created with it.

Fees: registering a currency costs 200 and launching a PBaaS chain costs 10,000, in the native coin (identical on VRSC and VRSCTEST). The cost is paid from funds held by the identity being turned into a currency, not from the wallet; with too little the command fails with "Insufficient funds held by <name> identity."

**Result**
```json
{
  "tx": { "txid": "transactionid", "...": "decoded transaction" },
  "hex": "signed raw transaction"
}
```

There is no top-level `txid`: the id is `tx.txid`. The transaction is signed but **not** broadcast; send it with `sendrawtransaction "<hex>"`. (The help text shows `txid`, `tx` and `hex` as three top-level fields; the live v1.3.0 result has only `tx` and `hex`.)

**Examples**

**Simple Token Definition (reference: yourapp)**
A token like `yourapp` was defined on VRSCTEST with these characteristics (before DeFi was disabled; it cannot be defined or broadcast right now):
```bash
## Example definition (builds a transaction; broadcasting it is currently rejected):
./verus -testnet definecurrency '{
  "name": "yourapp",
  "options": 32,
  "proofprotocol": 2,
  "idregistrationfees": 0.01,
  "idreferrallevels": 0,
  "preallocations": [{"myid@": 200}]
}'

## Result when DeFi is enabled: token created once the returned hex is broadcast and mined
## currencyid: i...
## proofprotocol 2 = centralized (ID holder can mint/burn)
## options 32 (0x20) = TOKEN
```

**Fractional Basket Currency (reference: VRSC-USD)**
```bash
## Example fractional currency with two reserves:
./verus -testnet definecurrency '{
  "name": "VRSC-USD",
  "options": 33,
  "currencies": ["VRSCTEST", "USD"],
  "weights": [0.5, 0.5],
  "initialsupply": 2000000,
  "initialcontributions": [200000, 1000000],
  "idregistrationfees": 5,
  "idreferrallevels": 3
}'
## options 33 = FRACTIONAL (1) + TOKEN (32)
```

**PBaaS Chain Definition**
```bash
./verus -testnet definecurrency '{
  "name": "mypbaas",
  "options": 264,
  "idregistrationfees": 100,
  "idreferrallevels": 3,
  "eras": [{"reward": 600000000, "halving": 1051924, "eraend": 0}],
  "nodes": [{"networkaddress": "203.0.113.4:12345", "nodeidentity": "mynode@"}],
  "blocktime": 60
}'
## options 264 = IS_PBAAS_CHAIN (256) + IDREFERRALS (8)
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"definecurrency","params":[{"name":"tokenname","options":32,"proofprotocol":2,"idregistrationfees":0.01,"idreferrallevels":0}]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Create a simple token** with `options: 32` (TOKEN) and `proofprotocol: 2` (centralized)
- **Create a fractional basket** with `options: 33` (FRACTIONAL+TOKEN), reserve currencies, and weights
- **Launch a PBaaS chain** with `options: 264` (IS_PBAAS_CHAIN+IDREFERRALS), eras, and nodes
- **Create a gateway converter** for cross-chain bridges using `gatewayconvertername`

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Cannot sign for ID <name>` | The wallet cannot sign for the identity the currency is named after, or it does not exist in the wallet | Create the identity first with `registernamecommitment` + `registeridentity`, and run this in the wallet that controls it |
| `ID <name> not found, is revoked, or already has an active currency defined` | Identity missing, revoked, or already has a currency | Use a different identity name |
| `<name> currency already defined. see help.` | A currency with that name already exists | Use a different name |
| `Insufficient funds held by <name> identity.` | The identity itself does not hold enough to pay the definition fee and any launch funds (the wallet's other funds are not used) | Send funds to the identity first (200 for a currency, 10000 for a PBaaS chain, plus any `initialcontributions`) |
| `Invalid currency definition. see help.` | Missing required fields or invalid options | Check all required fields are present |
| `Fractional currencies must not go below 5% weight of each reserve currency before, during or after launch` | A reserve's weight is under 5% once preallocations and carve-outs are counted | Adjust `weights`, `preallocations` or `prelaunchcarveout` |
| `bad-txns-failed-precheck` when broadcasting (`sendrawtransaction`) | As of v1.3.0, December 2026: DeFi is disabled on the chain | Wait until DeFi is re-enabled |

**Related Commands**
- [getcurrency](#getcurrency) — verify the currency after creation
- [listcurrencies](#listcurrencies) — list all currencies
- [sendcurrency](#sendcurrency) — send/convert with the new currency
- [getlaunchinfo](#getlaunchinfo) — get launch details

**Notes**
- The identity named after the currency must exist and have no active currency
- All launch funds must be available from the identity with the same name
- Once activated, the symbol cannot be reused (even if identity is transferred/revoked) unless `endblock` is set and reached
- Currency registration fee: 200 (VRSC on mainnet, VRSCTEST on testnet); PBaaS chain: 10,000. On a token definition built on VRSCTEST the identity paid 200 of the 250 it held: 100 as a reserve deposit output and 100 as fee, with 50 returned to it.
- Options are additive bitfields: combine with OR (e.g., FRACTIONAL + TOKEN = 0x1 + 0x20 = 0x21 = 33)

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2 (original examples). In the v1.3.0 audit (December 2026) only the result shape and the broadcast rejection were observed live; the field table is checked against the help text and source.

---

## estimateconversion

> **Category:** Multichain | **Version:** v1.2.x+

Estimates conversion from one currency to another, accounting for pending conversions, fees, and slippage.

> **Status (as of v1.3.0, December 2026):** This command is read-only and still answers on both VRSCTEST and mainnet (for example for the `Bridge.vETH` basket). An estimate is not proof that conversions are being mined: with DeFi disabled on the chain, a conversion transaction (`sendcurrency` with `convertto`, `via` or `preconvert`) is rejected. See the status note at the top of this page.

**Syntax**
```bash
verus estimateconversion '{"currency":"name","convertto":"name","amount":n}'
verus estimateconversion '[array of conversions]'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currency | string | ✅ | Source currency name (defaults to native) |
| amount | number | ✅ | Amount to convert, denominated in source currency |
| convertto | string | optional | Destination currency (must be reserve↔fractional pair) |
| preconvert | bool | optional | Convert at market price before currency launch (default: false) |
| via | string | optional | Common fractional basket to route through when converting between two reserves |

Multiple conversions can be passed as an array for batch estimation through one basket.

**Result**
```json
{
  "inputcurrencyid": "i-address",
  "netinputamount": 99.95,
  "outputcurrencyid": "i-address",
  "estimatedcurrencyout": 596.47,
  "estimatedcurrencystate": { ... }
}
```

If an array was passed, the first four fields are returned once per input inside an array named `conversions` (same order as the input), next to a single `estimatedcurrencystate` for the basket after all of them.

**Examples**

**Convert VRSCTEST → VRSC-USD (reserve → fractional)**
```bash
./verus -testnet estimateconversion '{"currency":"VRSCTEST","convertto":"VRSC-USD","amount":10}'
## Actual Output (tested on VRSCTEST, v1.3.0; `currencies` shortened)
{
  "inputcurrencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "netinputamount": 9.99750000,
  "outputcurrencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
  "estimatedcurrencyout": 54.61515097,
  "estimatedcurrencystate": {
    "flags": 49,
    "version": 1,
    "currencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
    "reservecurrencies": [
      {
        "currencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
        "weight": 0.50000000,
        "reserves": 185039.57528116,
        "priceinreserve": 0.18305607
      },
      {
        "currencyid": "iFawzbS99RqGs7J2TNxME1TmmayBGuRkA2",
        "weight": 0.50000000,
        "reserves": 1104793.12760921,
        "priceinreserve": 1.09295046
      }
    ],
    "initialsupply": 2000000.00000000,
    "emitted": 0.00000000,
    "supply": 2021670.99361930,
    "currencies": { ... },
    "primarycurrencyfees": 0.00000000,
    "primarycurrencyconversionfees": 0.00000000,
    "primarycurrencyout": 54.61515097,
    "preconvertedout": 0.00000000
  }
}
## 10 VRSCTEST in, 9.9975 net after the 0.025% conversion fee
```

**Convert Between Reserves via Basket (VRSCTEST → USD via VRSC-USD)**
```bash
./verus -testnet estimateconversion '{"currency":"VRSCTEST","convertto":"USD","via":"VRSC-USD","amount":100}'
## Actual Output (tested on VRSCTEST, v1.3.0; `reservecurrencies` and `currencies` shortened)
{
  "inputcurrencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "netinputamount": 99.95,
  "outputcurrencyid": "iFawzbS99RqGs7J2TNxME1TmmayBGuRkA2",
  "estimatedcurrencyout": 596.46923957,
  "estimatedcurrencystate": {
    "flags": 49,
    "version": 1,
    "currencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
    "...": "same fields as above, for the VRSC-USD basket"
  }
}
## 100 VRSCTEST in, 99.95 net after two conversion steps (0.05% in total), about 596 USD out
```

**Several conversions through one basket (array form)**
```bash
./verus -testnet estimateconversion '[{"currency":"VRSCTEST","convertto":"VRSC-USD","amount":10},{"currency":"VRSCTEST","convertto":"USD","via":"VRSC-USD","amount":100}]'
## Actual Output (tested on VRSCTEST, v1.3.0; `estimatedcurrencystate` shortened)
{
  "conversions": [
    {
      "inputcurrencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "netinputamount": 9.9975,
      "outputcurrencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
      "estimatedcurrencyout": 54.60040423
    },
    {
      "inputcurrencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "netinputamount": 99.95,
      "outputcurrencyid": "iFawzbS99RqGs7J2TNxME1TmmayBGuRkA2",
      "estimatedcurrencyout": 596.45314184
    }
  ],
  "estimatedcurrencystate": "..."
}
## One entry per input in "conversions" (same order), and a single "estimatedcurrencystate" for the basket after all of them
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"estimateconversion","params":[{"currency":"VRSCTEST","convertto":"VRSC-USD","amount":10}]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Price quotes** before executing `sendcurrency` with conversion
- **Slippage estimation** — compare `netinputamount` vs `amount` to see fees
- **Cross-reserve pricing** — use `via` to estimate reserve-to-reserve swaps
- **Batch estimation** — pass array to estimate multiple conversions simultaneously

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Source currency cannot be converted to destination` | No conversion path exists | Use `getcurrencyconverters` to find valid pairs; use `via` for reserve↔reserve |
| `Currency not found` | Invalid currency name | Check spelling with `getcurrency` |

**Related Commands**
- [sendcurrency](#sendcurrency) — execute the conversion
- [getcurrencyconverters](#getcurrencyconverters) — find available conversion pairs
- [getcurrencystate](#getcurrencystate) — check current reserve ratios

**Notes**
- The conversion fee is 0.025% per conversion step (a protocol constant, not a per-currency setting, with a minimum of 20000 satoshis), visible in `netinputamount` vs `amount`: 0.025% for reserve ↔ basket, and 0.05% for reserve → reserve through a basket, because that is two steps. Tested as of v1.3.0, December 2026
- The `estimatedcurrencystate` shows the projected state AFTER the conversion
- For reserve↔reserve swaps, you MUST use `via` to specify the fractional basket
- Direct conversion only works: reserve→fractional or fractional→reserve
- Results are estimates; actual output depends on other pending conversions in the same block

**Tested On**
- VRSCTEST v1.3.0, block height about 1356320 (single, `via` and array forms re-run in the v1.3.0 audit; `preconvert` accepted but only meaningful before a currency's launch)

---

## getbestproofroot

> **Category:** Multichain | **Version:** v1.2.x+

Determines and returns the index of the best (most recent, valid, qualified) proof root from a list of proof roots.

**Syntax**

```bash
getbestproofroot '{"proofroots":[...],"lastconfirmed":n}'
```

**Parameters**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `proofroots` | array | Yes (may be empty) | Ordered array of proof root objects |
| `proofroots[].version` | int | Yes | Version of proof root data structure |
| `proofroots[].type` | int | Yes | Type of proof root (chain or system specific) |
| `proofroots[].systemid` | string | Yes | System the proof root is for |
| `proofroots[].height` | int | Yes | Height of this proof root |
| `proofroots[].stateroot` | string | Yes | Merkle tree root for the specified block |
| `proofroots[].blockhash` | string | Yes | Hash identifier for the specified block |
| `proofroots[].power` | string | Yes | Work/stake power for most-work rule |
| `currencies` | array | No | Currency IDs to query for currency states |
| `lastconfirmed` | int | Yes | Index into proof root array indicating last confirmed root |

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `bestindex` | int | Index of best unconfirmed proof root, or -1 |
| `latestproofroot` | object | Latest valid proof root of chain |
| `laststableproofroot` | object | Tip minus BLOCK_MATURITY or last notarized tip |
| `lastconfirmedproofroot` | object | Last confirmed proof root |
| `currencystates` | array | Currency states of target and published bridges |
| `latestcurrencystates` | array | Not in the help text; returned (empty here) by v1.3.0 |

**Examples**

**Query with empty proof roots**

```bash
verus -testnet getbestproofroot '{"proofroots":[],"lastconfirmed":0}'
```

**Result (v1.3.0, VRSCTEST):**

```json
{
  "latestproofroot": {
    "version": 1,
    "type": 1,
    "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "height": 1356324,
    "stateroot": "ff06925fab98b5163b257c762aa7d7a37a700135e3b77c9775d29d124dd971e7",
    "blockhash": "046415380f8694ed943705cff6cb82ec07a4f2f1f57618d10dcd2ed07bc8139e",
    "power": "00000000000000ae5e0a0e3447feb7c70000000000000000000be553b580055a"
  },
  "laststableproofroot": {
    "version": 1,
    "type": 1,
    "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "height": 1205932,
    "stateroot": "0eaad4d8a98067e5eaf9d35890d632020d9c372668b39dee454f775c364cac01",
    "blockhash": "000000009217605c197f611315123f7524cd706719831f755e3697e57e0c99a0",
    "power": "000000000000009dff3f12e322fff5850000000000000000000b6f3636e10eac"
  },
  "currencystates": [
    {
      "flags": 16,
      "version": 1,
      "currencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "launchcurrencies": [
      ],
      "initialsupply": 0.00000000,
      "emitted": 0.00000000,
      "supply": 0.00000000,
      "primarycurrencyfees": 0.00000000,
      "primarycurrencyconversionfees": 0.00000000,
      "primarycurrencyout": 0.00000000,
      "preconvertedout": 0.00000000
    }
  ],
  "latestcurrencystates": []
}
```

With an empty `proofroots` array there is no `bestindex` and no `lastconfirmedproofroot` in the result; those appear when proof roots are supplied. `currencystates` is an array (the help text calls it an int) and `latestcurrencystates` is an additional array that the help text does not mention.

**Common Errors**

| Error | Cause |
|-------|-------|
| Parse error | Invalid JSON format in the proof roots parameter |

**Related Commands**

- [`getnotarizationdata`](#getnotarizationdata) — Get notarization data for a currency
- [`getnotarizationproofs`](#getnotarizationproofs) — Get notarization proofs
- [`submitacceptednotarization`](#submitacceptednotarization) — Submit a notarization

**Notes**

- Core part of the Verus cross-chain notarization protocol.
- The `laststableproofroot` is either `tip - BLOCK_MATURITY` or the last notarized or witnessed tip (help text). On VRSCTEST in December 2026 it was at height 1205932 while the tip was 1356324, so it can lag far behind the latest root; do not assume a fixed distance.
- Proof roots contain the Merkle state root, block hash, and cumulative chain power for validation.

**Tested On**

- **VRSCTEST** v1.3.0, block height 1356324 (the empty-array example)

---

## getcurrency

> **Category:** Multichain | **Version:** v1.2.x+

Returns the complete definition for any given currency or chain registered on the blockchain.

**Syntax**
```bash
verus getcurrency "currencyname"
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currencyname | string | ✅ | Name or i-address of the currency (for this chain's own definition pass its name, for example `VRSCTEST`). Also accepts `hex:currencyidhex` format. The argument is required in v1.3.0: with none, the daemon answers with its help text (error -1), although that help text says "no parameter returns current chain" |

**Result**
Returns a JSON object containing the full currency definition including version, options, parent chain, system ID, launch parameters, eras, nodes, and the last confirmed currency state.

Key fields:
- `currencyid` — the i-address identifier
- `options` — bitfield (0x20=TOKEN, 0x1=FRACTIONAL, 0x100=IS_PBAAS_CHAIN, etc.)
- `systemid` — system this currency runs on
- `startblock` / `endblock` — lifecycle boundaries
- `bestcurrencystate` / `lastconfirmedcurrencystate` — current supply, emissions, fees

**Examples**

**Basic Usage — Token**
```bash
./verus -testnet getcurrency yourapp
## Actual Output (tested on VRSCTEST, v1.3.0; a centralized token, names and ids genericized)
{
  "version": 1,
  "options": 32,
  "name": "yourapp",
  "currencyid": "i...",
  "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "notarizationprotocol": 1,
  "proofprotocol": 2,
  "launchsystemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "startblock": <block-height>,
  "endblock": 0,
  "idregistrationfees": 0.01000000,
  "idreferrallevels": 0,
  "idimportfees": 0.02000000,
  "currencyidhex": "...",
  "fullyqualifiedname": "yourapp",
  "magicnumber": ...,
  "definitiontxid": "<txid>",
  "definitiontxout": 1,
  "bestheight": <block-height>,
  "lastconfirmedheight": <block-height>,
  "bestcurrencystate": {
    "flags": 48,
    "version": 1,
    "currencyid": "i...",
    "launchcurrencies": [],
    "initialsupply": 0.00000000,
    "emitted": 10.00000000,
    "supply": 210.00000000,
    "primarycurrencyfees": 0.00000000,
    "primarycurrencyconversionfees": 0.00000000,
    "primarycurrencyout": 10.00000000,
    "preconvertedout": 0.00000000
  },
  "lastconfirmedcurrencystate": {
    "flags": 48,
    "version": 1,
    "currencyid": "i...",
    "launchcurrencies": [],
    "initialsupply": 0.00000000,
    "emitted": 10.00000000,
    "supply": 210.00000000,
    "primarycurrencyfees": 0.00000000,
    "primarycurrencyconversionfees": 0.00000000,
    "primarycurrencyout": 10.00000000,
    "preconvertedout": 0.00000000
  }
}
```

**Basic Usage — Native Chain**
```bash
./verus -testnet getcurrency VRSCTEST
## Returns full VRSCTEST chain definition including:
## - eras with reward/halving schedule
## - node list for network connectivity
## - registration fee structure
## - preallocations
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getcurrency","params":["yourapp"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Check if a currency exists** before interacting with it
- **Get the i-address** (`currencyid`) for a currency by name
- **Inspect supply** via `bestcurrencystate.supply`
- **Check launch status** via `startblock` and currency state flags
- **Find reserve currencies** in fractional baskets via `currencies` and `weights` arrays

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Invalid currency or currency not found` (code -8) | Name/ID doesn't exist on this chain | Check spelling, ensure currency was defined on this chain |
| Error -1 followed by the help text | No argument was given | Pass a currency name or i-address |
| No output | Daemon not synced | Wait for sync to complete |

**Related Commands**
- [listcurrencies](#listcurrencies) — list all registered currencies
- [getcurrencystate](#getcurrencystate) — get current state at specific height
- [definecurrency](#definecurrency) — define a new currency
- [getlaunchinfo](#getlaunchinfo) — get launch details

**Notes**
- `options: 32` (0x20) = TOKEN, `options: 33` (0x21) = FRACTIONAL TOKEN
- `proofprotocol: 2` means centralized (ID controller can mint/burn)
- The `bestcurrencystate` shows the latest state; `lastconfirmedcurrencystate` shows last notarized state

**Tested On**
- VRSCTEST v1.3.0, block height about 1356324 (token and native-chain lookups, unknown name, no argument)

---

## getcurrencyconverters

> **Category:** Multichain | **Version:** v1.2.x+

Retrieves all fractional currencies that have the specified currencies as reserves, enabling conversion between them.

**Syntax**
```bash
verus getcurrencyconverters "currency1" "currency2" ...
verus getcurrencyconverters '{"convertto":"name","fromcurrency":"name","amount":n,"slippage":0.01}'
```

**Parameters**

**Simple Form**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currency1, currency2, ... | string(s) | ✅ | One or more currency names — returns fractional currencies that hold ALL listed as reserves |

**Advanced Form (JSON object)**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| convertto | string | ✅ | Target/destination currency |
| fromcurrency | string/array | ✅ | Source currency name, or array of objects: `[{"currency":"name","targetprice":n}]` or `[{"currency":"name","targetprice":[n,...]}]` |
| amount | number | optional | Amount of destination currency needed |
| slippage | number | optional | Max slippage (0.01 = 1%). Values above 0.5 (50%) are capped at 0.5; the help text writes the cap as 50000000, which is the same value in satoshis |

**Result**
Array of objects, one per converter. Each has the currency definition under its i-address key, plus `fullyqualifiedname`, `height` and `output` (`txid`, `voutnum`) of its last confirmed notarization, and `lastnotarization` (the notarization, including `currencystate` and `proofroots`). With the advanced form and an `amount`, each also has `targetamount` and `sourceamounts` (what must be paid in each source currency).

> **Always pass `slippage` together with `amount`.** As of v1.3.0 (December 2026), a call with `amount` and no `slippage` (and no `targetprice`) may never return, and it blocks the whole node while it runs: no RPC answers and no new blocks are processed until the daemon is killed and restarted. This happened on a testnet node during this wiki's audit with `{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}`; the same query with `"slippage":0.01` returned at once. Do not run the form without `slippage` on a node you rely on.

Without `amount` or `slippage`, baskets that hold less than 1000 of the chain's native coin in reserve are left out of the result (source: `src/rpc/pbaasrpc.cpp:7280` and `:7323`; the release notes describe the same threshold).

The JSON-array form shown in the help text's example (`'["currency1","currency2"]'`) fails in v1.3.0 with "Invalid first currency": pass the currencies as separate string arguments, as in the examples here.

**Examples**

**Find Converters for VRSCTEST**
```bash
./verus -testnet getcurrencyconverters VRSCTEST
## Actual Output (tested on VRSCTEST, v1.3.0; 27 converters returned, first one shown and shortened)
[
  {
    "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD": {
      "version": 1,
      "options": 33,
      "name": "VRSC-USD",
      "currencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
      "currencies": [
        "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
        "iFawzbS99RqGs7J2TNxME1TmmayBGuRkA2"
      ],
      "weights": [0.50000000, 0.50000000],
      "initialsupply": 2000000.00000000,
      "initialcontributions": [200000.00000000, 1000000.00000000],
      ...
    },
    "fullyqualifiedname": "VRSC-USD",
    "height": 1168573,
    "output": {
      "txid": "<txid>",
      "voutnum": 1
    },
    "lastnotarization": { ... }
  },
  ...
]
```

**Converters holding both VRSCTEST and USD**
```bash
./verus -testnet getcurrencyconverters VRSCTEST USD
## Returns only baskets that have both as reserves (5 on VRSCTEST at the time of the v1.3.0 audit)
```

**Advanced form: how much VRSCTEST is needed to get 10 USD**
```bash
./verus -testnet getcurrencyconverters '{"convertto":"USD","fromcurrency":"VRSCTEST","amount":10,"slippage":0.01}'
## Actual Output (tested on VRSCTEST, v1.3.0; first of 5 entries, definition and notarization shortened)
[
  {
    "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD": { "name": "VRSC-USD", ... },
    "fullyqualifiedname": "VRSC-USD",
    "height": 1168573,
    "output": { "txid": "<txid>", "voutnum": 1 },
    "lastnotarization": { ... },
    "targetamount": 10.00000000,
    "sourceamounts": {
      "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 1.6756424
    }
  },
  ...
]
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getcurrencyconverters","params":["VRSCTEST"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Discover trading pairs** — find all fractional baskets that hold a given currency
- **Build a DEX UI** — enumerate available conversion paths
- **Price discovery** — find converters with best rates for a target amount with slippage control

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Empty array `[]` | No fractional currencies hold the specified reserve(s) | Check currency names; only fractional baskets are returned |

**Related Commands**
- [estimateconversion](#estimateconversion) — estimate a specific conversion
- [sendcurrency](#sendcurrency) — execute a conversion
- [getcurrency](#getcurrency) — get details on a specific converter

**Notes**
- Only returns **fractional** currencies (baskets with reserves)
- Simple tokens like `yourapp` won't appear (they have no reserves)
- The advanced JSON form with `slippage` filters converters that can satisfy the trade within tolerance
- The array-of-objects form of `fromcurrency` (`[{"currency":"name","targetprice":n}]`) is not verified against v1.3.0: the audit's attempt to run it did not return. Test it on a node you can afford to restart before relying on it; a plain currency name for `fromcurrency` was verified

**Tested On**
- VRSCTEST v1.3.0, block height about 1356324 (simple form with one and two currencies, advanced form with a single `fromcurrency`)

---

## getcurrencystate

> **Category:** Multichain | **Version:** v1.2.x+

Returns the currency state(s) on the blockchain for any specified currency at a given height or range, optionally with market/volume data.

**Syntax**
```bash
verus getcurrencystate "currencynameorid" ("n") ("conversiondatacurrency")
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currencynameorid | string | ✅ | Name or i-address of currency |
| n | int/string | optional | Height or range: `"n"`, `"m,n"` (range), or `"m,n,o"` (range with step). Default: latest. |
| conversiondatacurrency | string | optional | If present, returns market data with volumes denominated in this currency. It must be one of the basket's reserves or the basket itself, and the currency must run on this chain |

**Result**
Array of objects, each containing `height`, `blocktime`, `currencystate`, and optionally `conversiondata` with OHLCV-style volume pairs.

**Examples**

**Basic Usage**
```bash
./verus -testnet getcurrencystate yourapp
## Actual Output (tested on VRSCTEST)
[
  {
    "height": 926963,
    "blocktime": 1770448221,
    "currencystate": {
      "flags": 48,
      "version": 1,
      "currencyid": "i...",
      "launchcurrencies": [],
      "initialsupply": 0.00000000,
      "emitted": 10.00000000,
      "supply": 210.00000000,
      "primarycurrencyfees": 0.00000000,
      "primarycurrencyconversionfees": 0.00000000,
      "primarycurrencyout": 10.00000000,
      "preconvertedout": 0.00000000
    }
  }
]
```

**At Specific Height**
```bash
./verus -testnet getcurrencystate yourapp <block-height>
## replace <block-height> with an actual block number
```

**Range with Step (for charting)**
```bash
./verus -testnet getcurrencystate "VRSC-USD" "926900,926963,10"
## Returns state every 10 blocks from 926900 to 926963
```

**With Market Data**
```bash
./verus -testnet getcurrencystate "VRSC-USD" "" "VRSCTEST"
## Returns conversion volume data denominated in VRSCTEST
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getcurrencystate","params":["yourapp"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Track supply over time** with height ranges
- **Build price charts** using `conversiondata` with OHLCV volume pairs
- **Monitor reserve ratios** for fractional currencies
- **Check fees collected** via `primarycurrencyfees` and `primarycurrencyconversionfees`

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Currency not found` | Invalid name/ID | Verify currency exists with `getcurrency` |
| Empty array `[]` | Height before currency existed | Use height >= currency's `startblock` |

**Related Commands**
- [getcurrency](#getcurrency) — full currency definition
- [getinitialcurrencystate](#getinitialcurrencystate) — state at launch
- [estimateconversion](#estimateconversion) — estimate conversion with current state

**Notes**
- For fractional currencies, the state includes `reservecurrencies` with weights, reserves, and prices
- The `flags` field indicates currency state: launched, prelaunch, refunding, etc.
- Using a range with step is efficient for building historical charts
- For `"m,n"` without a step, the daemon picks a power-of-ten step so that about 100 states at most are returned; a range with too many entries, or a market-data range longer than `-maximumimportrange`, is rejected (source: `src/rpc/pbaasrpc.cpp:13192`, `:13237`, `:13246`)
- The examples in this section were not re-run in the v1.3.0 audit (the daemon stopped answering during the run); the arguments are checked against the help text and source

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getcurrencytrust

> **Category:** Multichain | **Version:** v1.2.x+

Returns trust ratings for currencies in the wallet, controlling which currencies are synced/displayed.

**Syntax**
```bash
verus getcurrencytrust '["currencyid",...]'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currencyids | array | ✅ (see note) | Array of currency i-addresses to query. Pass `'[]'` for all rated currencies. The help text marks the argument optional, but the v1.3.0 source requires exactly one argument (`src/rpc/pbaasrpc.cpp:18537`) |

**Result**
```json
{
  "setratings": { "currencyid": JSONRatingObject, ... },
  "currencytrustmode": n
}
```

Trust modes:
- `0` = No restriction on sync (default)
- `1` = Only sync currencies rated as approved
- `2` = Sync all except those on block list

**Examples**

**Get All Trust Ratings**
```bash
./verus -testnet getcurrencytrust '[]'
## Returns an object with `setratings` (an empty object when no ratings are set) and `currencytrustmode`
## (source only; not re-run in the v1.3.0 audit)
```

**Query Specific Currency**
```bash
./verus -testnet getcurrencytrust '["i..."]'
## Replace i... with the actual currencyid from getcurrency
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getcurrencytrust","params":[[]]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Check wallet filtering** — see which currencies are approved/blocked
- **Audit trust settings** before changing them with `setcurrencytrust`

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Error -1 followed by the help text | No argument was given | Pass `'[]'` or an array of currency ids |
| `setratings` is `{}` | No trust ratings configured | This is normal — default is trust mode 0 (no filtering) |

**Related Commands**
- [setcurrencytrust](#setcurrencytrust) — modify trust ratings
- [listcurrencies](#listcurrencies) — list all currencies

**Notes**
- Trust ratings are wallet-local settings, not on-chain
- Default mode 0 means all currencies are visible and spendable
- Useful for wallets that want to filter spam tokens

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getexports

> **Category:** Multichain | **Version:** v1.2.x+

Returns export transfers to the specified currency/chain within an optional block height range.

> **Status (as of v1.3.0, December 2026):** this command is read-only and works. New cross-chain exports (including currency launches and conversions) are rejected while DeFi is disabled on the chain.

**Syntax**
```bash
verus getexports "chainname" (heightstart) (heightend)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| chainname | string | ✅ | Name or i-address of the destination currency/chain |
| heightstart | int | optional | Only return exports at or above this height (default: 0) |
| heightend | int | optional | Only return exports at or below this height (default: max) |

**Result**
Array of export objects containing height, txid, export info (source/destination systems, amounts, fees), partial transaction proof, and transfer details.

**Examples**

**Get Exports for yourapp**
```bash
./verus -testnet getexports yourapp
## Actual Output (tested on VRSCTEST, truncated)
[
  {
    "height": <block-height>,
    "txid": "62b74cbb9d2ed4050c1d59d09f69bda23cc0ca8de67343b8c1e6b17c961cd657",
    "txoutnum": 4,
    "exportinfo": {
      "version": 1,
      "flags": 65,
      "sourceheightstart": 0,
      "sourceheightend": <block-height>,
      "sourcesystemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "destinationsystemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "destinationcurrencyid": "i...",
      "totalamounts": {
        "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 100.00000000
      },
      "totalfees": {
        "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 100.00000000
      }
    },
    "transfers": []
  },
  ...
]
```

**Get Exports in Height Range**
```bash
./verus -testnet getexports VRSCTEST 926950 926963
## Returns exports to VRSCTEST within that block range
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getexports","params":["yourapp"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Track cross-chain transfers** leaving this chain
- **Monitor bridge activity** for specific currencies
- **Verify export completion** by checking transfer details
- **Audit currency launch** exports (initial funding)

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Empty array `[]` | No exports in the specified range | Broaden height range or check currency name |
| `Currency not found` | Invalid chain name | Verify with `getcurrency` |

**Related Commands**
- [getimports](#getimports) — get incoming imports
- [getpendingtransfers](#getpendingtransfers) — pending (not yet exported) transfers
- [sendcurrency](#sendcurrency) — create exports with `exportto`

**Notes**
- The first export for a currency is typically the launch/definition transaction
- `totalamounts` and `totalfees` show aggregate values for all transfers in that export batch
- Exports are batched — multiple transfers may be aggregated into a single export

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getimports

> **Category:** Multichain | **Version:** v1.2.x+

Returns all imports into a specific currency/chain, optionally filtered by block height range.

**Syntax**
```bash
verus getimports "chainname" (startheight) (endheight)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| chainname | string | ✅ | Name or i-address of the chain. The help text says omitting it returns the current chain, but the v1.3.0 source requires at least one argument (`src/rpc/pbaasrpc.cpp:3710`), so pass the chain name, for example `VRSCTEST` |
| startheight | int | optional | Start height (default: 0) |
| endheight | int | optional | End height (default: 0 = latest) |

**Result**
Array of import objects containing import height, txid, import details (source system, amounts, token values), and the import notarization.

**Examples**

**Get All Imports for VRSCTEST**
```bash
./verus -testnet getimports VRSCTEST
## Actual Output (tested on VRSCTEST, first entry)
[
  {
    "importheight": 238,
    "importtxid": "0672a49165fd34fa387a4c497a93c7a3ccbfa093e136e136585695557f83a261",
    "importvout": 2,
    "import": {
      "version": 1,
      "flags": 15,
      "sourcesystemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "sourceheight": 1,
      "importcurrencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "numoutputs": 0
    },
    "importnotarization": {
      "version": 2,
      "isdefinition": true,
      "launchcleared": true,
      "launchconfirmed": true,
      "launchcomplete": true,
      ...
    }
  },
  ...
]
```

**Get Recent Imports**
```bash
./verus -testnet getimports VRSCTEST 926900 926963
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getimports","params":["VRSCTEST"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Track incoming cross-chain transfers**
- **Verify bridge imports** from external systems
- **Monitor currency launch imports** (initial conversions)
- **Debug cross-chain issues** by checking import notarizations

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Empty response | No imports in range, or currency has no imports | Broaden height range |
| `Currency not found` | Invalid chain name | Verify with `getcurrency` |

**Related Commands**
- [getexports](#getexports) — get outgoing exports
- [getpendingtransfers](#getpendingtransfers) — transfers awaiting export
- [sendcurrency](#sendcurrency) — send cross-chain (creates exports that become imports)

**Notes**
- The first import for VRSCTEST (height 238) is the chain's genesis/definition import
- Import notarizations contain launch state flags (`launchcleared`, `launchconfirmed`, `launchcomplete`)
- Can return very large result sets without height filtering on long-running chains

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getinitialcurrencystate

> **Category:** Multichain | **Version:** v1.2.x+

Returns the total amount of preconversions confirmed on the blockchain for a specified currency at launch time.

**Syntax**
```bash
verus getinitialcurrencystate "name"
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| name | string | ✅ | Name or chain ID of the currency |

**Result**
```json
{
  "flags": n,
  "version": 1,
  "currencyid": "i-address",
  "launchcurrencies": [],
  "initialsupply": 0.0,
  "emitted": 0.0,
  "supply": 0.0,
  "primarycurrencyfees": 0.0,
  "primarycurrencyconversionfees": 0.0,
  "primarycurrencyout": 0.0,
  "preconvertedout": 0.0
}
```

**Examples**

**Get Initial State for yourapp**
```bash
./verus -testnet getinitialcurrencystate yourapp
## Actual Output (tested on VRSCTEST)
{
  "flags": 26,
  "version": 1,
  "currencyid": "i...",
  "launchcurrencies": [],
  "initialsupply": 0.00000000,
  "emitted": 0.00000000,
  "supply": 0.00000000,
  "primarycurrencyfees": 0.00000000,
  "primarycurrencyconversionfees": 0.00000000,
  "primarycurrencyout": 0.00000000,
  "preconvertedout": 0.00000000
}
## flags 26 = prelaunch state flags
## supply 0 = no pre-conversions (tokens were pre-allocated, not pre-converted)
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getinitialcurrencystate","params":["yourapp"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Verify launch conditions** — check how much was pre-converted before launch
- **Audit initial supply** — confirm the starting supply matched expectations
- **Compare initial vs current** — use with `getcurrencystate` to see growth

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Currency not found` | Invalid name/ID | Verify with `getcurrency` |

**Related Commands**
- [getcurrencystate](#getcurrencystate) — current state (compare with initial)
- [getlaunchinfo](#getlaunchinfo) — full launch details with proofs
- [getcurrency](#getcurrency) — currency definition

**Notes**
- For simple tokens without pre-conversion, all values will be 0 (supply comes from preallocations)
- For fractional currencies, `launchcurrencies` will show reserve contributions
- The `flags` field encodes the launch state at the time of the snapshot
- Compare with current `getcurrencystate` to see how the currency has evolved since launch

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getlastimportfrom

> **Category:** Multichain | **Version:** v1.2.x+

Returns the last import from a specific originating system.

**Syntax**

```bash
getlastimportfrom "systemname"
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `systemname` | string | Yes | Name or ID of the system to retrieve the last import from |

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `lastimport` | object | Last import from the indicated system on this chain |
| `lastconfirmednotarization` | object | Last confirmed notarization of the indicated system on this chain |

**Examples**

**Query for a bridged system**

```bash
verus -testnet getlastimportfrom "VRSC"
```

**Result (when no bridge exists):**

```
error code: -8
error message: Invalid chain name or chain ID
```

> This error occurs because VRSC is not a bridged system on the VRSCTEST testnet. On mainnet with active bridges, this would return import and notarization data.

**Common Errors**

| Error | Cause |
|-------|-------|
| `Invalid chain name or chain ID` | The specified system does not exist or is not a valid import source |

**Related Commands**

- [`getnotarizationdata`](#getnotarizationdata) — Get notarization data for a currency
- [`submitimports`](#submitimports) — Submit imports from another system
- [`getimports`](#getimports) — Get imports for a currency

**Notes**

- Only works for systems that have an active bridge to the current chain.
- Returns both the last import transaction and the last confirmed notarization from that system.
- Useful for monitoring cross-chain import status and debugging bridge operations.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990

---

## getlaunchinfo

> **Category:** Multichain | **Version:** v1.2.x+

Returns the launch notarization data and partial transaction proof for a currency's launch.

> **Status (as of v1.3.0, December 2026):** this command only reads existing launches. No new currency can be launched while DeFi is disabled on the chain (see `definecurrency`).

**Syntax**
```bash
verus getlaunchinfo "currencyid"
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currencyid | string | ✅ | Hex-encoded ID or string name of the currency |

**Result**
```json
{
  "currencydefinition": {},
  "notarizationtxid": "hexstr",
  "notarizationvoutnum": n,
  "notarizationproof": {},
  "exporttxid": "hexstr",
  "exportvoutnum": n,
  "exportproof": {},
  "exporttransfers": [],
  "launchnotarization": {},
  "notarynotarization": {}
}
```

The help text lists `txid`, `voutnum` and `transactionproof` instead of the `notarization…` and `export…` fields above; the field names here are the ones the v1.3.0 source builds (`src/rpc/pbaasrpc.cpp:5225-5241`). `exporttransfers` is only present when the launch export contains transfers. Source only: not re-run in the v1.3.0 audit.

**Examples**

**Get Launch Info for yourapp**
```bash
./verus -testnet getlaunchinfo yourapp
## Actual Output (tested on VRSCTEST):
## Error: "No valid export found"
## This is expected for simple tokens that launched without pre-conversion exports
```

**Get Launch Info for a PBaaS Chain or Fractional Currency**
```bash
./verus -testnet getlaunchinfo VRSC-USD
## Would return the full launch notarization for the VRSC-USD fractional basket
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getlaunchinfo","params":["VRSC-USD"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Verify currency launch** — get proof that a currency was properly launched
- **Cross-chain launch verification** — use the transaction proof for external validation
- **Audit launch parameters** — confirm the original currency definition at launch

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `No valid export found` | Currency launched without exports (e.g., simple tokens) or hasn't launched yet | Only currencies with pre-conversion/launch exports have launch info |
| `Invalid currencyid or name` | Invalid name/ID | Check with `getcurrency` |
| `Valid notarization not found` | No launch notarization exists for the currency | Check the currency has launched |

**Related Commands**
- [getinitialcurrencystate](#getinitialcurrencystate) — initial state at launch
- [getcurrency](#getcurrency) — current currency definition
- [definecurrency](#definecurrency) — how the currency was defined

**Notes**
- Simple tokens (like `yourapp`) that launch without pre-conversions may return "No valid export found"
- This command is primarily useful for PBaaS chains and fractional currencies with launch phases
- The `transactionproof` can be used for cross-chain verification of the launch

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getnotarizationdata

> **Category:** Multichain | **Version:** v1.2.x+

Returns the latest PBaaS notarization data for a specified currency.

**Syntax**

```bash
getnotarizationdata "currencynameorid" (getevidence) (separatecounterevidence)
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `currencynameorid` | string | Yes | Hex-encoded ID or string name to search for notarizations |
| 2 | `getevidence` | bool | No | If true, returns notarization evidence as well |
| 3 | `separatecounterevidence` | bool | No | If true, counter-evidence is processed and returned with proof roots |

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `version` | int | Notarization protocol version |
| `notarizations` | array | Array of notarization objects |
| `forks` | array | Fork indices |
| `lastconfirmedheight` | int | Height of last confirmed notarization |
| `lastconfirmed` | int | Index of last confirmed notarization |
| `bestchain` | int | Index of best chain |

**Examples**

**Get notarization data for VRSCTEST**

```bash
verus -testnet getnotarizationdata "VRSCTEST"
```

**Result:**

```json
{
  "version": 1,
  "notarizations": [
    {
      "index": 0,
      "txid": "0000000000000000000000000000000000000000000000000000000000000000",
      "vout": -1,
      "notarization": {
        "version": 2,
        "launchconfirmed": true,
        "proposer": {
          "address": "i3UXS5QPRQGNRDDqVnyWTnmFCTHDbzmsYk",
          "type": 4
        },
        "currencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
        "notarizationheight": 926990,
        "currencystate": {
          "flags": 16,
          "version": 1,
          "currencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
          "initialsupply": 0.00000000,
          "emitted": 0.00000000,
          "supply": 0.00000000
        },
        "proofroots": [
          {
            "version": 1,
            "type": 1,
            "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
            "height": 926990,
            "stateroot": "b55b3de4f19296085120a0b167f04bd1e2483bc65208ac0545b872fd449521e2",
            "blockhash": "000000018e6991fb0d5b595b7b7b8e4cb7f04a0b8b6704ecd0f063221d534bb1",
            "power": "000000000000007cdf67b5b86988e351000000000000000000070a048434c248"
          }
        ]
      }
    }
  ],
  "forks": [[0]],
  "lastconfirmedheight": 926990,
  "lastconfirmed": 0,
  "bestchain": 0
}
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Invalid currency or ID | The specified currency name or ID doesn't exist |

**Related Commands**

- [`getbestproofroot`](#getbestproofroot) — Get best proof root
- [`getnotarizationproofs`](#getnotarizationproofs) — Get notarization proofs
- [`submitacceptednotarization`](#submitacceptednotarization) — Submit a notarization

**Notes**

- For the native chain (VRSCTEST on testnet), this returns the current chain state as a self-notarization.
- For cross-chain currencies, this returns pending and confirmed notarizations from bridged systems.
- The `getevidence` flag adds cryptographic evidence supporting each notarization.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990

---

## getnotarizationproofs

> **Category:** Multichain | **Version:** v1.2.x+

⚠️ DOCUMENTED FROM HELP — Returns proofs for requested challenges to unconfirmed cross-chain notarizations.

**Syntax**

```bash
getnotarizationproofs '[challengerequests, ...]'
```

**Parameters**

Takes an array of challenge request objects. Two types are supported:

**Skip Challenge**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | `"vrsc::evidence.skipchallenge"` or `"iCwxpRL6h3YeCRtGjgQSsqoKdZCuM4Dxaf"` |
| `evidence` | object | Yes | CNotaryEvidence object |
| `entropyhash` | string | Yes | Hex entropy hash |
| `proveheight` | int | Yes | Height to prove |
| `atheight` | int | Yes | Height at which to prove |

**Primary Proof**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | `"vrsc::evidence.primaryproof"` or `"iKDesmiEkEjDG61nQSZJSGhWvC8x8xA578"` |
| `priornotarizationref` | object | Conditional | CUTXORef — either this or `priorroot` required |
| `priorroot` | object | Conditional | CProofRoot — either this or `priornotarizationref` required |
| `challengeroots` | array | No | Array of `{indexkey, proofroot}` objects |
| `evidence` | object | Yes | CNotaryEvidence object |
| `entropyhash` | string | Yes | Hex entropy hash |
| `confirmnotarization` | object | Conditional | New notarization — cannot combine with `confirmroot` |
| `confirmroot` | object | Conditional | CProofRoot — cannot combine with `confirmnotarization` |
| `fromheight` | int | Yes | Starting height |
| `toheight` | int | Yes | Ending height |

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `evidence` | array | Array of CNotaryEvidence objects containing proofs for requested challenges |

**Examples**

```bash
verus -testnet getnotarizationproofs '[{"type":"iCwxpRL6h3YeCRtGjgQSsqoKdZCuM4Dxaf","evidence":{},"proveheight":100,"atheight":200}]'
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Parse error | Invalid JSON challenge request format |
| Cannot have both `confirmnotarization` and `confirmroot` | Mutually exclusive fields |

**Related Commands**

- [`getnotarizationdata`](#getnotarizationdata) — Get notarization data
- [`submitchallenges`](#submitchallenges) — Submit evidence challenges
- [`getbestproofroot`](#getbestproofroot) — Get best proof root

**Notes**

- Part of the Verus cross-chain consensus challenge/response protocol.
- Proofs can independently or in combination invalidate or force competing chains to provide more proofs.
- Skip challenges prove that blocks exist at certain heights; primary proofs provide full state proofs.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990
- ⚠️ Not directly tested — requires active cross-chain notarization disputes

---

## getpendingtransfers

> **Category:** Multichain | **Version:** v1.2.x+

Returns all pending transfers for a particular chain that have not yet been aggregated into an export.

**Syntax**
```bash
verus getpendingtransfers "chainname"
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| chainname | string | ✅ | Name or i-address of the chain. The help text says omitting it returns the current chain, but the v1.3.0 source requires exactly one argument (`src/rpc/pbaasrpc.cpp:3265`) |

**Result**
Array of pending transfer objects, or empty if no transfers are pending.

**Examples**

**Check Pending Transfers for VRSCTEST**
```bash
./verus -testnet getpendingtransfers VRSCTEST
## Actual Output (tested on VRSCTEST):
## (empty — no pending transfers at time of test)
```

**Check Pending Transfers for yourapp**
```bash
./verus -testnet getpendingtransfers yourapp
## (empty — no pending transfers)
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getpendingtransfers","params":["VRSCTEST"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Monitor cross-chain queue** — see transfers waiting to be exported
- **Debug stuck transfers** — check if a `sendcurrency` with `exportto` is queued
- **Pre-conversion monitoring** — track pending pre-launch conversions

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Currency not found` | Invalid chain name | Verify with `getcurrency` |

**Related Commands**
- [getexports](#getexports) — see completed exports
- [getimports](#getimports) — see completed imports
- [sendcurrency](#sendcurrency) — create transfers

**Notes**
- Pending transfers are temporary — they get batched into exports at the next block
- An empty result is normal when no cross-chain activity is in progress
- Transfers appear here briefly between `sendcurrency` and the next block that processes them

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getreservedeposits

> **Category:** Multichain | **Version:** v1.2.x+

Returns all reserve deposits under control of the specified currency or chain, showing the backing reserves.

**Syntax**
```bash
verus getreservedeposits "currencyname" (returnutxos)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| currencyname | string | ✅ | Full name or i-address of the controlling currency |
| returnutxos | bool | optional | If true, returns individual UTXOs with currency values (default: false) |

**Result**
```json
{
  "utxos": [...],
  "currency1_iaddress": value,
  "currency2_iaddress": value
}
```

**Examples**

**Get Reserve Deposits for VRSC-USD Basket**
```bash
./verus -testnet getreservedeposits VRSC-USD
## Actual Output (tested on VRSCTEST)
{
  "iFawzbS99RqGs7J2TNxME1TmmayBGuRkA2": 1075715.34495600,
  "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 189101.88975281
}
## Shows ~1.07M USD and ~189K VRSCTEST backing the VRSC-USD basket
```

**Get Deposits for VRSCTEST (no reserves)**
```bash
./verus -testnet getreservedeposits VRSCTEST
## Actual Output:
{}
## Empty — VRSCTEST is a native chain, not a fractional currency
```

**With UTXO Details**
```bash
./verus -testnet getreservedeposits VRSC-USD true
## Returns individual UTXOs that hold the reserve deposits
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"getreservedeposits","params":["VRSC-USD"]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Verify basket backing** — confirm fractional currencies are fully backed by reserves
- **Audit reserve health** — compare reserves to supply for solvency checks
- **Track reserve changes** over time
- **UTXO analysis** — use `returnutxos: true` for detailed deposit accounting

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Empty `{}` | Currency has no reserves (native chain or simple token) | Only fractional currencies have reserve deposits |
| `Currency not found` | Invalid name/ID | Verify with `getcurrency` |

**Related Commands**
- [getcurrencystate](#getcurrencystate) — includes reserve amounts in currency state
- [getcurrency](#getcurrency) — see currency definition with reserve currencies and weights
- [getcurrencyconverters](#getcurrencyconverters) — find currencies with reserves

**Notes**
- Only fractional currencies (baskets) have reserve deposits
- Simple tokens (like `yourapp`) and native chains return empty `{}`
- Reserve deposits are held in special on-chain outputs controlled by the currency protocol
- The i-addresses in the result map to the reserve currency IDs (use `getcurrency` to resolve names)

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## getsaplingtree

> **Category:** Multichain | **Version:** v1.2.x+

Returns the entries for a light wallet Sapling tree state at a specified height or range.

**Syntax**

```bash
getsaplingtree "n"
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `n` | string/int | No | Height or inclusive range. Formats: `"n"`, `"m,n"` (range), `"m,n,o"` (range with step). If omitted, returns latest state. |

**Result**

Array of objects:

| Field | Type | Description |
|-------|------|-------------|
| `network` | string | Currency ID of the network |
| `height` | int | Block height |
| `hash` | string | Block hash at this height |
| `time` | int | Block timestamp |
| `tree` | string | Hex-encoded Sapling commitment tree state |

**Examples**

**Get Sapling tree at specific height**

```bash
verus -testnet getsaplingtree "926990"
```

**Result:**

```json
[
  {
    "network": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "height": 926990,
    "hash": "000000018e6991fb0d5b595b7b7b8e4cb7f04a0b8b6704ecd0f063221d534bb1",
    "time": 1770449419,
    "tree": "0125e011918cd61ca18258b0bb583c7819db8b1baa9526dac97f0150224165d71b000901c9708ac265b695f0fb23c0fbf45d67231c7997e1c4f196b9f57e6ddad704b30a01a3b3a2f9f7e5138d69dbd99622ebb113f456d918e939d373abde9143a8c73f3501affbd0b08eab4485c9ff5700471153e8ca3dd729f2a2e764ee2f9df7a69cdf4f0000019423f71049e07cc2f720456034a962ff85b85c82e6251beb3aa4583daace38020001b891214ff69d3a6004d52ecbcb145a968d375d79834061d3586baaaf76faaf4a01d8b8e6065b6356e94a872598f8c7fed4cbf0dba06c0ee5943836b827a63f0139"
  }
]
```

**Get Sapling tree for a range with step**

```bash
verus -testnet getsaplingtree "926980,926990,5"
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Invalid height | Height exceeds current chain tip or is negative |

**Related Commands**

- [`getblock`](blockchain.md#getblock) — Get block data at a height
- [`getblockchaininfo`](blockchain.md#getblockchaininfo) — Get blockchain state info

**Notes**

- Essential for light wallet (SPV) synchronization of Sapling shielded transactions.
- The `tree` field contains the serialized Sapling note commitment tree, which light wallets need to validate and construct shielded transactions.
- Range queries with step are useful for building periodic checkpoints.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990

---

## listcurrencies

> **Category:** Multichain | **Version:** v1.2.x+

Returns definitions for all currencies registered on the blockchain, with optional filtering by launch state, system type, or converter status.

**Syntax**
```bash
verus listcurrencies ({"query"}) (startblock) (endblock)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| query | object | optional | Filter criteria (see below) |
| startblock | int | optional | Positional param after query object. Filters to currencies defined at or after this block height |
| endblock | int | optional | Positional param after startblock. Filters to currencies defined at or before this block height |

**Query Object**
| Name | Type | Description |
|------|------|-------------|
| launchstate | string | `"prelaunch"`, `"launched"`, `"refund"`, or `"complete"` |
| systemtype | string | `"local"`, `"imported"`, `"gateway"`, or `"pbaas"` |
| fromsystem | string | System name/ID to query currencies from (default: local chain) |
| converter | array | Only return fractional converters of listed currencies, e.g. `["VRSCTEST"]` |

**Result**
Array of currency objects, each containing `currencydefinition`, `bestheight`, `besttxid`, and `bestcurrencystate`.

**Examples**

**List All Currencies**
```bash
./verus -testnet listcurrencies
## Returns all currencies on VRSCTEST (can be very long)
## Example entry:
{
  "currencydefinition": {
    "name": "VRSC-USD",
    "currencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
    "options": 33,
    "currencies": ["iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq", "iFawzbS99RqGs7J2TNxME1TmmayBGuRkA2"],
    "weights": [0.50000000, 0.50000000],
    "initialsupply": 2000000.00000000,
    ...
  },
  "bestheight": 924671,
  "bestcurrencystate": { ... }
}
```

**List Only Launched Currencies**
```bash
./verus -testnet listcurrencies '{"launchstate":"launched"}'
```

**List Converters for VRSCTEST**
```bash
./verus -testnet listcurrencies '{"converter":["VRSCTEST"]}'
## Returns only fractional baskets that hold VRSCTEST as a reserve
```

**List PBaaS Chains Only**
```bash
./verus -testnet listcurrencies '{"systemtype":"pbaas"}'
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"listcurrencies","params":[]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Enumerate all tokens** on the network
- **Find active fractional baskets** for trading with `converter` filter
- **Monitor pre-launch currencies** with `launchstate: "prelaunch"`
- **Discover imported currencies** from other chains

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Empty array `[]` | No currencies match the filter | Broaden filter criteria or omit query |
| Timeout | Too many currencies to return | Use `startblock`/`endblock` to narrow range |

**Related Commands**
- [getcurrency](#getcurrency) — get details for a specific currency
- [getcurrencyconverters](#getcurrencyconverters) — find conversion pairs
- [getcurrencytrust](#getcurrencytrust) — check trust ratings

**Notes**
- Output can be very large on active networks; use filters to narrow results
- The `bestcurrencystate` in each result is equivalent to calling `getcurrencystate` for that currency
- `systemtype: "local"` returns currencies running on this chain; `"imported"` returns those from other systems

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## refundfailedlaunch

> **Category:** Multichain | **Version:** v1.2.x+

> **Not available in v1.3.0:** the v1.3.0 daemon has no `refundfailedlaunch` command (`help refundfailedlaunch` answers `unknown command: refundfailedlaunch`). The description and output below are from an earlier release and cannot be reproduced on v1.3.0. In v1.3.0 a launch that misses its minimum is refunded by the protocol itself; there is no separate command to call.

Refunds any funds sent to a chain if they are eligible for refund after a failed currency launch.

**Syntax**

```bash
refundfailedlaunch "currencyid"
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `currencyid` | string | Yes | i-address or full chain name of the currency to refund contributions to |

**Result**

Returns transaction information for the refund on success. No specific result format documented.

**Examples**

**Attempt refund on a non-failed currency**

```bash
verus -testnet refundfailedlaunch "VRSCTEST"
```

**Result:**

```
error code: -8
error message: Cannot refund the specified chain
```

> This error is expected — VRSCTEST launched successfully and is not eligible for refund.

**Common Errors**

| Error | Cause |
|-------|-------|
| `Cannot refund the specified chain` | Currency launched successfully or doesn't exist |
| `Invalid currency` | Currency name or ID not recognized |

**Related Commands**

- [`definecurrency`](#definecurrency) — Define a new currency
- [`getcurrency`](#getcurrency) — Get currency information
- [`getcurrencystate`](#getcurrencystate) — Get current state of a currency

**Notes**

- Only works for currencies that failed to meet their minimum preconversion threshold before launch.
- Attempts to refund **all** transactions for **all** contributors, not just the caller.
- The wallet must have the ability to sign refund transactions for the relevant addresses.
- A currency launch fails when it doesn't reach its minimum required preconversions before the start block.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990

---

## sendcurrency

> **Category:** Multichain | **Version:** v1.2.x+

The most versatile command in Verus — sends, converts, bridges, mints, and burns currency in a single operation.

> **Status (as of v1.3.0, December 2026):** Only plain transfers work right now: `sendcurrency` of the native coin or of an existing token to an address or identity. DeFi is disabled on the chain, so any output that converts (`convertto`, `via`, `preconvert`), mints or burns (`mintnew`, `burn`), or goes to another system (`exportto`, `exportid`, `exportcurrency`) is rejected when the transaction is broadcast. The examples for those are checked against the help text and source only, and will be re-tested when DeFi is re-enabled.

**Syntax**
```bash
verus sendcurrency "fromaddress" '[{"address":"dest","amount":n,...},...]' (minconfs) (feeamount) (returntxtemplate)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| fromaddress | string | ✅ | Source: a transparent address, a VerusID, or a Sapling z-address, or one of three wildcards. `"*"` means any transparent funds in the wallet (every R-address and every identity the wallet can spend for; never shielded funds), `"R*"` means R-addresses only, `"i*"` means identities only. Naming one address or identity takes funds from that source only |
| outputs | array | ✅ | Array of output objects (see below) |
| minconfs | int | optional | Minimum confirmations for source UTXOs. The help text says the default is 1; the v1.3.0 source starts from 0 and only raises it to 1 for a z-address source |
| feeamount | number | optional | Custom fee amount instead of the default fee (the minimum relay fee for the outputs). Only the string `"-0"` requests a zero fee; the number 0 means "use the default" |
| returntxtemplate | bool | optional | If true, returns a transaction template (the outputs with no inputs) instead of broadcasting (default: false) |

**Output Object Fields**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | ✅ | Destination address, VerusID, or `name@chain` for cross-chain |
| amount | number | ✅ | Amount to send in source currency |
| currency | string | optional | Source currency (default: native chain currency) |
| convertto | string | optional | Currency to convert to (reserve↔fractional) |
| via | string | optional | Fractional basket to route reserve↔reserve conversions through |
| exportto | string | optional | Chain/system to export to (cross-chain send) |
| feecurrency | string | optional | Currency to pay fees in |
| refundto | string | optional | Refund address for failed pre-conversions (default: `fromaddress` if it is a single transparent address, then `-defaultid`, then the destination address) |
| memo | string | optional | Message for z-address destinations |
| preconvert | bool | optional | Convert before currency launch (default: false) |
| burn | bool | optional | Destroy tokens (subtract from supply, token only) |
| mintnew | bool | optional | Create new tokens (must send from currency's controlling ID, centralized only) |
| addconversionfees | bool | optional | Auto-calculate extra to cover conversion fees on full amount |
| exportid | bool | optional | Export full VerusID definition cross-chain |
| exportcurrency | bool | optional | Export currency definition cross-chain |
| data | object | optional | Store large, optionally signed data in outputs |

**Result**
```
"operation-id"   (string) if returntxtemplate is false
```
The result is an operation id (`opid-…`), not a transaction id: query `z_getoperationstatus` for the txid once the operation has run.

Or if `returntxtemplate` is true:
```json
{
  "outputtotals": { "currencyid": amount },
  "feeamount": 0.0001,
  "hextx": "hexstring"
}
```
`hextx` is replaced by `hextxwithoutz` when one of the outputs goes to a z-address. (`feeamount` is returned by the daemon but is not in the help text.)

**Examples**

**Simple Send**
```bash
./verus -testnet sendcurrency "*" '[{"address":"myid@","amount":1}]'
## Sends 1 VRSCTEST to myid@, taken from any transparent funds in the wallet ("*", see fromaddress).
## To spend from one address only, put that R-address or identity instead of "*".
```

**Send a Token**
```bash
./verus -testnet sendcurrency "*" '[{"address":"myid@","amount":5,"currency":"yourapp"}]'
## Sends 5 yourapp tokens to myid@
```

**Convert VRSCTEST → VRSC-USD**

*As of v1.3.0, December 2026: conversions are rejected while DeFi is disabled on the chain.*
```bash
./verus -testnet sendcurrency "*" '[{
  "address":"myid@",
  "amount":10,
  "currency":"VRSCTEST",
  "convertto":"VRSC-USD"
}]'
## Converts 10 VRSCTEST to VRSC-USD basket tokens, sent to myid@
```

**Convert Between Reserves (VRSCTEST → USD via basket)**

*As of v1.3.0, December 2026: conversions are rejected while DeFi is disabled on the chain.*
```bash
./verus -testnet sendcurrency "*" '[{
  "address":"myid@",
  "amount":100,
  "currency":"VRSCTEST",
  "convertto":"USD",
  "via":"VRSC-USD"
}]'
## Converts VRSCTEST → USD through the VRSC-USD fractional basket
```

**Cross-Chain Export**

*As of v1.3.0, December 2026: exports to another system are rejected while DeFi is disabled on the chain, and the Ethereum bridge contract upgrade has not been voted yet.*
```bash
./verus -testnet sendcurrency "*" '[{
  "address":"myid@",
  "amount":10,
  "currency":"VRSCTEST",
  "exportto":"vETH",
  "feecurrency":"veth"
}]'
## Exports 10 VRSCTEST to Ethereum via the bridge
```

**Mint New Tokens (Centralized Currency)**

*As of v1.3.0, December 2026: no new token can be defined while DeFi is disabled, and minting is rejected with it.*
```bash
./verus -testnet sendcurrency "yourapp@" '[{
  "address":"myid@",
  "amount":10,
  "currency":"yourapp",
  "mintnew":true
}]'
## Mints 10 new yourapp tokens (must send from controlling ID)
```

**Burn Tokens**

*As of v1.3.0, December 2026: burning is rejected while DeFi is disabled on the chain.*
```bash
./verus -testnet sendcurrency "*" '[{
  "address":"myid@",
  "amount":5,
  "currency":"yourapp",
  "burn":true
}]'
## Burns 5 yourapp tokens, removing them from supply
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"sendcurrency","params":["*",[{"address":"myid@","amount":1}]]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Simple transfers** — send native or token currency to any address/ID
- **DEX swaps** — convert between reserves and fractional currencies
- **Cross-chain bridging** — export currency to another chain via `exportto`
- **Token minting** — create new supply for centralized (proofprotocol:2) tokens
- **Token burning** — permanently destroy tokens
- **Pre-conversion** — participate in currency launches before `startblock`

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Insufficient funds` | Wallet doesn't have enough of the specified currency | Check balance with `getbalance` or `getcurrencybalance` |
| `Source currency cannot be converted to destination` | No valid conversion path | Use `getcurrencyconverters` to find paths; use `via` for reserve↔reserve |
| `Invalid address` | Destination address/ID not found | Verify address with `getidentity` or `validateaddress` |
| `Cannot mint currency` | Sending from wrong ID or non-centralized currency | Must send from the currency's control ID; currency must have `proofprotocol: 2` |

**Related Commands**
- [estimateconversion](#estimateconversion) — preview conversion before sending
- [getcurrencyconverters](#getcurrencyconverters) — find conversion pairs
- [getcurrency](#getcurrency) — check currency details
- [getexports](#getexports) / [getimports](#getimports) — track cross-chain transfers

**Notes**
- **Conversions are DeFi**: all conversions in the same block get the same price (no front-running)
- The `"*"` wildcard for `fromaddress` sources funds from any transparent UTXO the wallet controls, including those held by identities it can spend for. That can be your whole transparent balance, so name a source address in anything that matters. Shielded funds are never taken by a wildcard (source: `src/wallet/asyncrpcoperation_sendmany.cpp:104-122`)
- Cross-chain sends require the destination chain to be running and notarized
- `mintnew` only works with `proofprotocol: 2` (centralized) currencies
- `burn` only works with tokens, not native chain currencies
- Use `returntxtemplate: true` to get the outputs and the fee without sending anything; the template has no inputs, so it still has to be funded and signed
- Operation IDs can be tracked with `z_getoperationstatus`

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2

---

## setcurrencytrust

> **Category:** Multichain | **Version:** v1.2.x+

Sets trust ratings for currencies, controlling which currencies the wallet will sync, display, and allow spending.

**Syntax**
```bash
verus setcurrencytrust '{"clearall":bool,"setratings":{"currencyid":JSONRatingObject,...},"removeratings":["currencyid",...],"currencytrustmode":n}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| clearall | bool | optional | Clear all existing trust ratings before applying changes |
| setratings | object | optional | `{"currencyid": JSONRatingObject, ...}` — set/replace ratings for currencies. It must be a JSON object keyed by currency id: an array is silently ignored by the daemon (source: `src/rpc/pbaasrpc.cpp:18485`, `setRatings.isObject()`) |
| removeratings | array | optional | `["currencyid", ...]` — remove ratings for specified currencies |
| currencytrustmode | int | optional | 0 = spend/list all, 1 = only approved, 2 = all except blocked |

**Rating object** (the value for each currency in `setratings`): `{"trustlevel": n}`, where `trustlevel` is `0` = unknown, `1` = **blocked**, `2` = **approved** (`src/pbaas/identity.h:1201-1203`, `src/key_io.cpp:898-905`). An optional `"ratingsmap"` object can carry further ratings.

**Result**
No return on success; error on failure.

**Examples**

**Set Trust Mode to Allowlist**
```bash
./verus -testnet setcurrencytrust '{"currencytrustmode":1}'
## Now only currencies explicitly rated as approved will be shown/spendable
```

**Approve a Specific Currency**
```bash
./verus -testnet setcurrencytrust '{"setratings":{"i...":{"trustlevel":2}}}'
## Approves the currency (trustlevel 2 = approved; 1 would block it). Replace i... with the currency's actual currencyid
```

**Remove a Rating**
```bash
./verus -testnet setcurrencytrust '{"removeratings":["i..."]}'
## Removes the rating for that currency (replace i... with your currency's actual currencyid)
```

**Reset All Trust Settings**
```bash
./verus -testnet setcurrencytrust '{"clearall":true,"currencytrustmode":0}'
## Clears all ratings and sets mode to unrestricted
```

**RPC (curl)**
```bash
curl --user rpcuser:rpcpassword --data-binary \
  '{"jsonrpc":"1.0","id":"curltest","method":"setcurrencytrust","params":[{"currencytrustmode":0}]}' \
  -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Filter spam tokens** — set mode 2 and block unwanted currencies
- **Curated wallet** — set mode 1 and only approve known currencies
- **Reset to defaults** — clearall + mode 0

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Invalid parameters | Malformed JSON or invalid currency ID | Check JSON syntax and verify currency IDs |

**Related Commands**
- [getcurrencytrust](#getcurrencytrust) — view current trust settings
- [listcurrencies](#listcurrencies) — see available currencies

**Notes**
- Trust settings are wallet-local only — they don't affect the blockchain
- Mode 1 (allowlist) is the most restrictive — only explicitly approved currencies work
- Mode 2 (blocklist) is moderate — everything works except explicitly blocked
- These settings affect `listcurrencies` output and spending ability

**Tested On**
- VRSCTEST block height: 926963
- Verus version: 1.2.14-2. Not run in the v1.3.0 audit (the wrapper keeps `setcurrencytrust` on its never-run list because it changes wallet-wide trust settings); checked against the help text and source.

---

## submitacceptednotarization

> **Category:** Multichain | **Version:** v1.2.x+

⚠️ DOCUMENTED FROM HELP — Finishes an almost complete notarization transaction based on the notary chain and current wallet.

**Syntax**

```bash
submitacceptednotarization "{earnednotarization}" "{notaryevidence}" sourceoffunds
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `earnednotarization` | object | Yes | Notarization earned on the other system, basis for this submission |
| 2 | `notaryevidence` | object | Yes | Evidence and notary signatures validating the notarization |
| 3 | `sourceoffunds` | string | No | Valid source of funds to enable privacy when notarizing multiple PBaaS chains |

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `txid` | string | Transaction ID of submitted transaction, or NULL on failure |

**Examples**

```bash
verus -testnet submitacceptednotarization "{earnednotarization}" "{notaryevidence}" "sourceoffunds"
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Invalid notarization | The earned notarization object is malformed or invalid |
| Insufficient funds | Wallet cannot cover transaction fees |

**Related Commands**

- [`getnotarizationdata`](#getnotarizationdata) — Get notarization data
- [`getnotarizationproofs`](#getnotarizationproofs) — Get notarization proofs
- [`submitchallenges`](#submitchallenges) — Submit evidence challenges

**Notes**

- Used by notary nodes to submit cross-chain notarizations.
- The `sourceoffunds` parameter allows privacy by using a specific funding address when notarizing multiple chains.
- Submission is subject to consensus rules — invalid notarizations will be rejected.
- Typically called by automated bridge/notary software, not end users.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990
- ⚠️ Not directly tested — requires active notary node setup

---

## submitchallenges

> **Category:** Multichain | **Version:** v1.2.x+

⚠️ DOCUMENTED FROM HELP — Submits cryptographic challenges to existing, unconfirmed notarizations, proving the existence of an alternate chain.

**Syntax**

```bash
submitchallenges '[challengeobjects, ...]' (fundingaddress)
```

**Parameters**

The second, optional argument `fundingaddress` (from the help text) names the address that pays the fees. The first argument is an array of challenge objects:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | `"vrsc::evidence.skipchallenge"` or `"vrsc::evidence.validitychallenge"` |
| `notarizationref` | object | Yes | `{"txid":"hex","voutnum":n}` — reference to the notarization being challenged |
| `forkroot` | object | No | Fork root proof |
| `challengeroot` | object | Yes | Challenge proof root |
| `evidence` | object | Yes | CNotaryEvidence supporting the challenge |

**Result**

Array of results:

| Field | Type | Description |
|-------|------|-------------|
| `txid` | string | Transaction ID of submitted challenge |
| `error` | string | Error string if challenge submission failed |

**Examples**

```bash
verus -testnet submitchallenges '[{"notarizationref":{"txid":"hexvalue","voutnum":0},"challengeroot":{},"evidence":{}}]'
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Insufficient funds | Wallet lacks funds for challenge transaction fees |
| Invalid notarization reference | Referenced notarization doesn't exist or is already confirmed |

**Related Commands**

- [`getnotarizationproofs`](#getnotarizationproofs) — Get proofs for challenges
- [`getnotarizationdata`](#getnotarizationdata) — Get notarization data
- [`submitacceptednotarization`](#submitacceptednotarization) — Submit a notarization

**Notes**

- Part of Verus's decentralized cross-chain dispute resolution system.
- Does not require the alternate chain to have more power — only that it moved forward multiple blocks since the prior notarization.
- Requires the local wallet to have funds for transaction fees.
- Challenge types: `skipchallenge` (i-addr: `iCwxpRL6h3YeCRtGjgQSsqoKdZCuM4Dxaf`) and `validitychallenge` (i-addr: `iCPb8ywQna7jYV2SHrGZ6vQMj7kuyWFxvb`).

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990
- ⚠️ Not directly tested — requires active cross-chain notarization disputes

---

## submitimports

> **Category:** Multichain | **Version:** v1.2.x+

⚠️ DOCUMENTED FROM HELP — Accepts a set of exports from another system to post to the current network.

**Syntax**

```bash
submitimports '{"sourcesystemid":"systemid","notarizationtxid":"txid","notarizationtxoutnum":n,"exports":[...]}'
```

**Parameters**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `sourcesystemid` | string | Yes | System ID of the source chain |
| `notarizationtxid` | string | Yes | Transaction ID of the notarization backing these imports |
| `notarizationtxoutnum` | int | Yes | Output number of the notarization transaction |
| `exports` | array | Yes | Array of export objects |

**Export object fields**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `height` | int | Yes | Block height of the export |
| `txid` | string | Yes | Transaction ID of the export |
| `txoutnum` | int | Yes | Output number |
| `partialtransactionproof` | string | Yes | Hex-encoded partial transaction proof |
| `transfers` | array | Yes | Array of transfer objects |

**Result**

Array of objects:

| Field | Type | Description |
|-------|------|-------------|
| `currency` | string | Currency ID |
| `txid` | string | Transaction ID of the submitted import |
| `txoutnum` | int | Output number |

**Examples**

```bash
verus -testnet submitimports '{"sourcesystemid":"systemid","notarizationtxid":"txid","notarizationtxoutnum":0,"exports":[{"height":100,"txid":"hexid","txoutnum":0,"partialtransactionproof":"hexstr","transfers":[]}]}'
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Invalid source system | Source system ID is not recognized |
| Invalid notarization | Referenced notarization doesn't exist or is invalid |
| Proof verification failed | Partial transaction proof cannot be verified |

**Related Commands**

- [`getlastimportfrom`](#getlastimportfrom) — Get last import from a system
- [`getnotarizationdata`](#getnotarizationdata) — Get notarization data
- [`submitacceptednotarization`](#submitacceptednotarization) — Submit a notarization

**Notes**

- Used by bridge nodes to relay cross-chain transfers.
- Each export must include a valid partial transaction proof that can be verified against the referenced notarization.
- Typically called by automated bridge software, not end users.

**Tested On**

- **VRSCTEST** v1.2.14-2, block height 926990
- ⚠️ Not directly tested — requires active cross-chain bridge setup