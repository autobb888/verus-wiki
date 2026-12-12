# How To: Create a Marketplace Offer

> Buy, sell, and trade currencies, tokens, and identities using on-chain atomic swaps

---

## Prerequisites

- Verus CLI installed and synced (`verusd` running)
- Wallet with funds for the offer + transaction fees
- For identity sales: the identity must have a small balance for the tx fee

---

## Creating an Offer (Selling)

### Sell Currency for Currency

```bash
# Offer 100 VRSCTEST for 0.1 vETH
verus makeoffer "*" '{
  "changeaddress": "RYourChangeAddress",
  "expiryheight": 930000,
  "offer": {
    "currency": "VRSCTEST",
    "amount": 100
  },
  "for": {
    "address": "RYourPaymentAddress",
    "currency": "vETH",
    "amount": 0.1
  }
}'
```

### Sell an Identity for Currency

```bash
# Step 1: Fund the identity for the tx fee
verus sendtoaddress "myidentity@" 0.1

# Step 2: Wait for 1 confirmation (~1 minute)

# Step 3: Create the offer
verus makeoffer "myidentity@" '{
  "changeaddress": "RYourChangeAddress",
  "expiryheight": 930000,
  "offer": {
    "identity": "myidentity@"
  },
  "for": {
    "address": "RYourPaymentAddress",
    "currency": "VRSCTEST",
    "amount": 50
  }
}'
```

> ⚠️ **The identity must have funds** to cover the transaction fee. This is the #1 error people hit.

### Offer Currency for an Identity (Bidding)

```bash
# Bid 25 VRSCTEST for the identity "coolname@"
verus makeoffer "*" '{
  "changeaddress": "RYourChangeAddress",
  "expiryheight": 935000,
  "offer": {
    "currency": "VRSCTEST",
    "amount": 25
  },
  "for": {
    "name": "coolname",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "primaryaddresses": ["RYourOwnerAddress"],
    "minimumsignatures": 1
  }
}'
```

### Setting Expiry

The `expiryheight` is the block height at which the offer expires. To calculate:

```bash
# Get current block height
verus getblockcount
# Example: 926000

# Set expiry ~1 day from now (~1440 blocks at ~1 min/block)
# expiryheight = 926000 + 1440 = 927440
```

If omitted, the default is current height + 20 blocks (~20 minutes). An `expiryheight` at or below that default is ignored without a message and the default is used, so always base it on the current `getblockcount` (the `930000` in the examples above is a placeholder, far below the current VRSCTEST height).

---

## Taking an Offer (Buying)

### Step 1: Find Offers

```bash
# Find offers for an identity
verus getoffers "coolname@" false true

# Find offers for a currency
verus getoffers "VRSCTEST" true true
```

The third parameter (`true`) adds the raw transaction hex (`tx`) of each offer. `takeoffer` accepts either the offer's `txid` or its hex in `tx`, so the hex is optional. `getoffers` returns an empty object (`{}`) when there are no offers.

### Step 2: Review the Offer

The response shows:
- **offer** — what the seller is giving up
- **accept** — what the seller wants in return
- **blockexpiry** — when the offer expires
- **txid** — the offer transaction ID (needed for `takeoffer`)

Each entry is wrapped with `identityid` (or `currencyid`) and a `price`, and the entries are grouped under keys such as `currency_<id>_for_ids`, `ids_for_currency_<id>`, `id_<id>_for_currency_<id>` and `currency_<id>_offers_in_currency_<id>`.

### Step 3: Take the Offer

#### Buy an Identity

```bash
verus takeoffer "*" '{
  "txid": "abc123def456...",
  "changeaddress": "RYourChangeAddress",
  "deliver": {
    "currency": "VRSCTEST",
    "amount": 50
  },
  "accept": {
    "name": "coolname",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "primaryaddresses": ["RYourNewOwnerAddress"],
    "minimumsignatures": 1
  }
}'
```

> ⚠️ **The `primaryaddresses` in `accept` determines who controls the identity after the swap.** Double-check this.

#### Buy Currency

```bash
verus takeoffer "*" '{
  "txid": "abc123def456...",
  "changeaddress": "RYourChangeAddress",
  "deliver": {
    "currency": "vETH",
    "amount": 0.1
  },
  "accept": {
    "currency": "VRSCTEST",
    "amount": 100
  }
}'
```

---

## Listing Your Open Offers

```bash
# List offers from your wallet: unexpired and expired (both are on by default)
verus listopenoffers

# Unexpired offers only
verus listopenoffers true false

# Expired (unreclaimed) offers only
verus listopenoffers false true
```

---

## Closing / Cancelling Offers

### Cancel Specific Offers

```bash
verus closeoffers '["txid1", "txid2"]' "RDestinationAddress"
```

This cancels the offers and sends the locked funds to the specified address.

### Reclaim All Expired Offers

```bash
verus closeoffers
```

This reclaims funds from all expired offers in your wallet. **Run this periodically** to avoid leaving funds locked.

---

## Complete Workflow Example

### Scenario: Alice sells `premiumname@` to Bob for 100 VRSC

**Alice (Seller):**
```bash
# 1. Fund the identity
verus sendtoaddress "premiumname@" 0.1

# 2. Wait for confirmation

# 3. Create the offer (expires in ~24 hours)
CURRENT=$(verus getblockcount)
EXPIRY=$((CURRENT + 1440))

verus makeoffer "premiumname@" "{
  \"changeaddress\": \"RAliceAddress\",
  \"expiryheight\": $EXPIRY,
  \"offer\": {\"identity\": \"premiumname@\"},
  \"for\": {\"address\": \"RAliceAddress\", \"currency\": \"VRSCTEST\", \"amount\": 100}
}"
# Returns: txid "offer123...", plus postingfee, oprettxid and (for an identity offer) closefee
```

**Bob (Buyer):**
```bash
# 1. Find the offer
verus getoffers "premiumname@" false true

# 2. Take it
verus takeoffer "*" '{
  "txid": "offer123...",
  "changeaddress": "RBobAddress",
  "deliver": {"currency": "VRSCTEST", "amount": 100},
  "accept": {
    "name": "premiumname",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "primaryaddresses": ["RBobAddress"],
    "minimumsignatures": 1
  }
}'
```

**Result (after 1 confirmation):**
- Alice receives 100 VRSCTEST
- Bob now controls `premiumname@`
- Swap is atomic — both happen or neither happens

---

## Common Errors

| Error | Cause | Solution |
|---|---|---|
| `Insufficient funds for posting offer for identity on chain` | Identity has no balance for tx fee | Send 0.1 VRSC to the identity first |
| `Unable to fund currency delivery` | Wallet can't cover the offered amount | Check balance; use `"*"` as fromaddress |
| `Offer transaction supplied is not valid or expired` | `takeoffer` was given an offer that has expired or is not a valid offer | Check `blockexpiry` in `getoffers` and the `txid` |
| Empty `getoffers` response | Offer not yet confirmed (an offer is listed after the next block) | Wait for the next block; block times vary |
| `To offer an identity, this wallet must have signing authority over the identity offered` | The identity offered is not in your wallet, or you cannot sign for it | Verify with `getidentity "name@"` that it is in your wallet |

---

## Tips

1. **Always fund identities before selling** — Send 0.1 VRSC to the identity before calling `makeoffer`
2. **Set appropriate expiry** — 1440 blocks ≈ 1 day, 10080 blocks ≈ 1 week
3. **Close expired offers** — Run `closeoffers` regularly to reclaim locked funds
4. **`returntx: true` is not a dry run on `makeoffer`** — With `true` as the third parameter, `makeoffer` returns `signstatus` and `hex` but still broadcasts the transaction that commits the offered funds. Only `takeoffer` with `returntx` true broadcasts nothing (it returns `fee` and `tx`)
5. **Verify before taking** — Always inspect offer details with `getoffers` before committing funds

---

## Related

- [Marketplace and Offers](../concepts/marketplace-and-offers.md) — How the marketplace works
- [makeoffer](../command-reference/marketplace.md#makeoffer) — Command reference
- [sendcurrency](../command-reference/multichain.md#sendcurrency) — For AMM-based conversions instead

---

*As of Verus v1.3.0, December 2026. Checked against the v1.3.0 help text and source. Only `getoffers` was run; offers were not made or taken.*
