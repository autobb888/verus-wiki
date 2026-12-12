---
label: Marketplace
icon: terminal
---


# Marketplace Commands


---

## closeoffers

> **Category:** Marketplace | **Version:** v1.3.0

Closes all listed offers if they are still valid and belong to this wallet. Always closes expired offers, even if no parameters are given.

**Syntax**

```bash
closeoffers ('["txid1","txid2",...]') (transparentorprivatefundsdestination) (privatefundsdestination)
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `offerids` | array | No | Array of hex transaction IDs of offers to close. If omitted, closes all expired offers. |
| 2 | `transparentorprivatefundsdestination` | string | No | Transparent or private address for closing funds |
| 3 | `privatefundsdestination` | string | No | Private (Sapling) address for native funds only |

**Result**

Returns `null` on success.

**Examples**

**Close all expired offers**

```bash
verus -testnet closeoffers
```

**Close specific offers**

```bash
verus -testnet closeoffers '["1a6d5dd71172c02c825984c77b0ffe2c1234af8823a13be8576f2309eca38ce7"]'
```

**Close offers with specific fund destination**

```bash
verus -testnet closeoffers '["txid1"]' "RMyTransparentAddress"
```

**Close with separate private fund destination**

```bash
verus -testnet closeoffers '["txid1"]' "RTransparentAddr" "zs1privateaddr..."
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `First parameter must be an array of transaction IDs that are offers from this wallet to close...` | First argument is not a JSON array (pass `'[]'` to close only expired offers while giving a destination) |
| `Invalid txid specified, txids must be hex strings with no prefix` | An entry is not a hex transaction id |
| `Closing open offers requires a transparent and/or private address to send funds to when closing` | Destination argument given as an empty string |
| `Close offer failed for <txid>: ...` | The closing transaction was rejected |

A transaction id that is not an offer of this wallet raises no error: it is skipped.

**Related Commands**

- [`makeoffer`](#makeoffer) — Create an offer
- [`listopenoffers`](#listopenoffers) — List wallet's open offers
- [`getoffers`](#getoffers) — List offers for a currency/identity
- [`takeoffer`](#takeoffer) — Accept an offer

**Notes**

- **Always run periodically** to reclaim funds locked in expired offers.
- When called with no arguments, automatically closes all expired offers in the wallet.
- Funds can be directed to both transparent and private (Sapling) addresses.
- The separate `privatefundsdestination` is for native currency only; other assets go to the first destination.

**Tested On**

- **VRSCTEST v1.3.0** — not run in the v1.3.0 audit (kept off the audit run list: it changes wallet or node state, exposes keys, or is heavy on a shared node); syntax checked against the v1.3.0 help text. Example output is from an earlier release.

---

## getoffers

> **Category:** Marketplace | **Version:** v1.3.0

Returns all open offers for a specific currency or identity.

**Syntax**

```bash
getoffers "currencyorid" (iscurrency) (withtx)
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `currencyorid` | string | Yes | Currency or identity to check for offers (both sale and purchase) |
| 2 | `iscurrency` | bool | No | Default `false`. If `false`, looks for ID offers; if `true`, currency offers |
| 3 | `withtx` | bool | No | Default `false`. If `true`, returns serialized hex of the exchange transaction for signing |

**Result**

Returns all available offers for or in the indicated currency or ID, organized by offer type.

**Examples**

**Get currency offers for VRSCTEST**

```bash
verus -testnet getoffers "VRSCTEST" true
```

**Result:**

```json
{
  "currency_iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq_for_ids": [
    {
      "identityid": "iSb6MzpWJU7nWkFnzQB1uyoLWvmRMwyWs3",
      "price": 0.02500000,
      "offer": {
        "offer": {
          "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 0.02500000
        },
        "accept": {
          "name": "OnyxSpark",
          "identityid": "iSb6MzpWJU7nWkFnzQB1uyoLWvmRMwyWs3",
          "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
          "original": 1
        },
        "blockexpiry": 1484386,
        "txid": "ac3d039fe1ed2949c8b1cec68ad4492b490fefd91b9d2a160555c9f474c3b947"
      }
    },
    ...
  ],
  "ids_for_currency_iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": [
    {
      "identityid": "i5wxrNSNXvSQhuVPCrpQ2FdtRbBUUavLJp",
      "price": 50.00000000,
      "offer": {
        "offer": {
          "name": "PulseDigital",
          "identityid": "i5wxrNSNXvSQhuVPCrpQ2FdtRbBUUavLJp",
          "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
          "original": 1
        },
        "accept": {
          "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 50.00000000
        },
        "blockexpiry": 1484440,
        "txid": "eb09a502717638314ce453fc346fee75902c89aeea029d0cb6b92d798f6f535d"
      }
    }
  ],
  "currency_i4cR8gbSGSPRRgfUHyBzJjrS5pVQC7m2SZ_offers_in_currency_iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": [
    {
      "currencyid": "i4cR8gbSGSPRRgfUHyBzJjrS5pVQC7m2SZ",
      "price": 100.00000000,
      "offer": {
        "offer": {
          "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq": 10.00000000
        },
        "accept": {
          "i4cR8gbSGSPRRgfUHyBzJjrS5pVQC7m2SZ": 1000.00000000
        },
        "blockexpiry": 40000000,
        "txid": "0aebe28ef3e38a3f49c89d2f632ebc062b32c9f6dbef067b6771215ed11ea88c"
      }
    }
  ]
}
```

> The result lists VRSCTEST offered for VerusIDs (`..._for_ids`), VerusIDs offered for VRSCTEST (`ids_for_currency_...`) and currency-for-currency offers (`..._offers_in_currency_...`). The first group is trimmed here; it held 52 offers when captured. Each entry's `price` is the sort key: the amount of currency the identity trade involves, or for currency-for-currency offers the amount of the other currency per unit of the queried currency (here 1000 / 10 = 100).

**Get identity offers (default)**

```bash
verus -testnet getoffers "someid@" false
```

**Common Errors**

| Error | Cause |
|-------|-------|
| `Identity specified as source is not valid` | Invalid identity name or ID when `iscurrency=false` |
| `Currency specified as source is not valid` | Currency name or ID not recognized when `iscurrency=true` |
| `Source identity not found` | The name is a valid identity format but is not registered |

**Related Commands**

- [`makeoffer`](#makeoffer) — Create an offer
- [`takeoffer`](#takeoffer) — Accept an offer
- [`listopenoffers`](#listopenoffers) — List wallet's open offers
- [`closeoffers`](#closeoffers) — Close/cancel offers

**Notes**

- Results are organized by offer direction. Group names seen for a currency query: `currency_X_for_ids` (currency offered for identities), `ids_for_currency_X` (identities offered for the currency), `currency_Y_offers_in_currency_X` (currency-for-currency). An identity query uses names such as `id_X_for_ids`, `ids_for_id_X`, `id_X_for_currency_Y` and `currency_Y_for_id_X`. Groups with no offers are omitted.
- The `blockexpiry` field shows when each offer expires.
- Use `withtx=true` to get the raw transaction hex needed for `takeoffer` with the `tx` parameter.
- With `withtx=true` each offer also carries a `tx` field holding the hex to pass to `takeoffer`.

**Tested On**

- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## listopenoffers

> **Category:** Marketplace | **Version:** v1.3.0

Shows offers outstanding in the current wallet.

**Syntax**

```bash
listopenoffers (unexpired) (expired)
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `unexpired` | bool | No | Default `true`. List offers that are not yet expired |
| 2 | `expired` | bool | No | Default `true`. List offers that have expired |

**Result**

Returns all open offers belonging to this wallet, both unexpired and expired (based on filters).

Each entry is an object with `expires` (block height), `txid`, `offer` and `for`. `offer` and `for` each describe one side of the swap: `type`, `spendableoutput`, `reqSigs`, `addresses`, `nativeout`, plus `commitmenthash` (a currency offer) or `identityprimary` (an identity) holding the details. Checked on VRSCTEST v1.3.0.

**Examples**

**List all wallet offers**

```bash
verus -testnet listopenoffers
```

**Result (wallet with no offers):**

*(No output — the daemon returns empty/whitespace with no JSON when there are no offers. This is a daemon quirk; there is no empty array or object returned.)*

**List only unexpired offers**

```bash
verus -testnet listopenoffers true false
```

**List only expired offers**

```bash
verus -testnet listopenoffers false true
```

**Common Errors**

No specific errors — returns empty if no offers exist.

**Related Commands**

- [`makeoffer`](#makeoffer) — Create an offer
- [`getoffers`](#getoffers) — List offers for a specific currency/identity
- [`closeoffers`](#closeoffers) — Close/cancel open offers
- [`takeoffer`](#takeoffer) — Accept an offer

**Notes**

- Only shows offers created by the current wallet.
- Use `getoffers` to see all offers on the network for a specific asset.
- Expired offers should be closed with `closeoffers` to reclaim funds.
- By default both unexpired and expired offers are shown.

**Tested On**

- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## makeoffer

> **Category:** Marketplace | **Version:** v1.3.0

⚠️ DOCUMENTED FROM HELP — Creates a fully decentralized, on-chain atomic swap offer for any blockchain asset including currencies, NFTs, identities, and contractual agreements.

**Syntax**

```bash
makeoffer fromaddress '{"changeaddress":"addr","expiryheight":n,"offer":{...},"for":{...}}' (returntx) (feeamount)
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `fromaddress` | string | Yes | VerusID, transparent address, Sapling address (native currency only) or wildcard (`"*"`, `"R*"`, `"i*"`) to send funds from |
| 2 | `offerparams` | object | Yes | Offer parameters (see below) |
| 3 | `returntx` | bool | No | Default `false`. If `true`, returns the offer transaction as hex instead of posting it on chain. The transaction that commits the offered funds (or identity) is still created and broadcast first |
| 4 | `feeamount` | number | No | Default `0.0001`. Custom fee amount |

**Offer parameters object**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `changeaddress` | string | Yes | Change destination for constructing transactions |
| `expiryheight` | int | No | Block height at which offer expires. Default: current + 20 blocks (~20 min). A value at or below the default is ignored |
| `offer` | object | Yes | What you're offering — currency amount or identity |
| `for` | object | Yes | What you want in return — currency amount or identity definition |

**Offer/For as currency**

```json
{"currency": "currencynameorid", "amount": 10.0}
```

**Offer/For as identity**

```json
{"identity": "idnameoriaddress"}
```

**For as new identity (auction/purchase)**

```json
{"name": "identityname", "parent": "parentid", "primaryaddresses": ["R-address"], "minimumsignatures": 1}
```

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `txid` | string | Offer id: the transaction that commits the offered funds. This is the id `takeoffer` and `closeoffers` use (when `returntx` is false) |
| `closefee` | number | Fee reserved for closing the offer later (only when non-zero) |
| `postingfee` | number | Fee paid by the posting transaction |
| `oprettxid` | string | Transaction that publishes the offer on chain |
| `signstatus` | string | `complete` or `incomplete` (when `returntx` is true, or the offer could not be fully signed) |
| `hex` | string | Serialized partial transaction (same cases as `signstatus`) |

**Examples**

**Offer 10 VRSCTEST for an identity**

```bash
verus -testnet makeoffer "*" '{"changeaddress":"RChangeAddr","expiryheight":1360000,"offer":{"currency":"VRSCTEST","amount":10},"for":{"name":"targetid","parent":"iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq","primaryaddresses":["RPrimaryAddr"],"minimumsignatures":1}}'
```

**Offer an identity for VRSCTEST**

```bash
verus -testnet makeoffer "i*" '{"changeaddress":"RChangeAddr","offer":{"identity":"myid@"},"for":{"address":"RReceiverAddr","currency":"VRSCTEST","amount":5}}'
```

**Get unsigned transaction (for review)**

```bash
verus -testnet makeoffer "*" '{"changeaddress":"RChangeAddr","offer":{"currency":"VRSCTEST","amount":1},"for":{"currency":"Bridge.vETH","amount":0.01}}' true
```

**Common Errors**

| Error | Cause |
|-------|-------|
| Insufficient funds | Wallet doesn't have enough of the offered asset |
| `Insufficient funds for offer` | Source has too little of the offered currency plus fees |
| `To offer an identity, this wallet must have signing authority over the identity offered` | Identity in `offer` is not controlled by the wallet |
| `identity, <name> (<i-address>), not found` | The identity named in a `name` `for` object is not registered; a `for` identity must already exist |
| `If source currency is specified, it must be valid.` | Currency name or ID not recognized |
| `changeaddress must be valid, transparent address, for privacy use fresh address` | Change address missing or invalid |

**Related Commands**

- [`takeoffer`](#takeoffer) — Accept an existing offer
- [`getoffers`](#getoffers) — List offers for a currency or identity
- [`listopenoffers`](#listopenoffers) — List wallet's open offers
- [`closeoffers`](#closeoffers) — Close/cancel open offers

**Notes**

- Offers are **fully on-chain** and **atomic** — either both sides complete or neither does.
- Can swap any combination: currency↔currency, currency↔identity, identity↔identity.
- The `expiryheight` defaults to ~20 blocks (~20 minutes). Set higher for longer-lasting offers; an `expiryheight` that is not above the default (current height + 20) is silently ignored, so use a height well above the current block.
- To offer an identity, the wallet needs signing authority for it. If its revocation or recovery authority is another identity, that identity must also be in the wallet or the returned transaction is only partially signed.
- Can be used as bids in on-chain auctions.
- Sources and destinations can be any valid transparent address capable of holding the specific asset.
- Wildcards: `"*"` = any address, `"R*"` = transparent only, `"i*"` = identity addresses only.

**Tested On**

- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026) between sandbox addresses and identities

---

## takeoffer

> **Category:** Marketplace | **Version:** v1.3.0

⚠️ DOCUMENTED FROM HELP — Accepts a swap offer on the blockchain, creates and posts the completing transaction.

**Syntax**

```bash
takeoffer fromaddress '{"txid":"txid","changeaddress":"addr","deliver":{...},"accept":{...}}' (returntx) (feeamount)
```

**Parameters**

| # | Name | Type | Required | Description |
|---|------|------|----------|-------------|
| 1 | `fromaddress` | string | Yes | VerusID, transparent address or wildcard (`"*"`, `"R*"`, `"i*"`) to send funds/fees from. A Sapling address is refused: `z-address for payment, not yet implemented` |
| 2 | `offerparams` | object | Yes | Offer acceptance parameters (see below) |
| 3 | `returntx` | bool | No | Default `false`. If `true`, returns hex transaction instead of posting |
| 4 | `feeamount` | number | No | Default `0.0001`. Custom fee amount instead of default miner's fee |

**Offer acceptance object**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `txid` | string | Conditional | Transaction ID of the offer to accept (use this OR `tx`) |
| `tx` | string | Conditional | Hex transaction to complete (use this OR `txid`) |
| `changeaddress` | string | Yes | Change destination address |
| `deliver` | object | Yes | What you're delivering — identity name/address OR `{"currency":"id","amount":n}` |
| `accept` | object | Yes | What you're accepting — `{"address":"id","currency":"id","amount":n}` OR identity definition |

**Result**

| Field | Type | Description |
|-------|------|-------------|
| `fee` | number | Fee used |
| `txid` | string | Transaction ID, when the transaction was complete and `returntx` is false |
| `tx` | string | Hex serialized transaction, when `returntx` is true or signing was incomplete |
| `errors` | array | Signing errors, present only if some input could not be signed |

**Examples**

**Buy an identity offered for currency (deliver currency, accept the identity)**

```bash
verus -testnet takeoffer "*" '{"txid":"<offer-txid>","changeaddress":"RChangeAddr","deliver":{"currency":"VRSCTEST","amount":1.5},"accept":{"name":"targetid","parent":"iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq","primaryaddresses":["RMyAddr"],"minimumsignatures":1}}'
```

**Sell an identity to an offer of currency (deliver the identity, accept the currency)**

```bash
verus -testnet takeoffer "i*" '{"txid":"<offer-txid>","changeaddress":"RChangeAddr","deliver":"myid@","accept":{"address":"RMyAddr","currency":"VRSCTEST","amount":10}}'
```

`accept.amount` must be greater than 0, and no more than the offer holds.

**Common Errors**

| Error | Cause |
|-------|-------|
| `Unable to fund currency delivery` / `Unable to fund delivery of identity` | Wallet can't afford the swap or its fee |
| `Offer transaction supplied is not valid or expired` | `tx` hex is invalid or too close to expiry |
| `Transaction <txid> not found` / `Unable to retrieve valid offer` | `txid` is not an offer transaction |
| `One of identity or currency to accept must be valid` | `accept` has an unknown currency or an amount of 0 or less |
| `Currency being delivered: ..., is less than requested: ...` | `deliver` amount is below what the offer asks |

**Related Commands**

- [`makeoffer`](#makeoffer) — Create an offer
- [`getoffers`](#getoffers) — List available offers
- [`listopenoffers`](#listopenoffers) — List wallet's open offers
- [`closeoffers`](#closeoffers) — Close/cancel offers

**Notes**

- The swap is **atomic** — both sides complete in a single transaction or neither does.
- You can use either `txid` (to reference an on-chain offer) or `tx` (hex transaction for offline signing workflows).
- Sapling (shielded) addresses cannot be used as the funding source in v1.3.0.
- The `deliver` field specifies what you give; `accept` specifies what you receive and where.

**Tested On**

- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026) between sandbox addresses and identities