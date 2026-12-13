# How To: Convert Currencies

> Swap between currencies using the protocol-level AMM — estimate first, then execute

> **Status (as of v1.3.0, December 2026):** executing conversions does not work on the network right now. The network's notification oracle has DeFi functions temporarily disabled (after the 2026-05-17 Ethereum bridge exploit), and every transaction with a cross-chain import or export, which includes conversions, is rejected. The read-only calls in this guide (`getcurrencyconverters`, `estimateconversion`, `getcurrency`) still answer on VRSCTEST, but an estimate is not proof that a conversion would be mined. Expected timeline: [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

---

## Prerequisites

- Verus CLI installed and synced (`verusd` running)
- Wallet with sufficient balance of the source currency
- Knowledge of available basket currencies (conversion paths)

---

## Step 1: Find Available Conversion Paths

Not all currencies can convert directly. Conversions work between **reserve currencies** and their **basket (fractional) currency**. Use `getcurrencyconverters` to find paths:

```bash
# Find converters between VRSC and a USD token
verus getcurrencyconverters "VRSCTEST" "USD"
```

This returns basket currencies that have both VRSCTEST and USD as reserves — meaning you can convert between them.

### Understanding Conversion Paths

```
Direct conversions (one step):
  Reserve → Basket       (e.g., VRSCTEST → VRSC-USD)
  Basket  → Reserve      (e.g., VRSC-USD → VRSCTEST)

Cross-conversions via basket (two steps internally, one command):
  Reserve A → Reserve B  (e.g., VRSCTEST → USD via VRSC-USD)
  Requires the "via" parameter
```

---

## Step 2: Estimate the Conversion

**Always estimate before executing.** Use [estimateconversion](../command-reference/multichain.md#estimateconversion) to see what you'll receive:

### Reserve → Basket (Direct)

```bash
verus estimateconversion '{"currency":"VRSCTEST","convertto":"VRSC-USD","amount":10}'
```

Example output:
```json
{
  "inputcurrencyid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "netinputamount": 9.99750000,
  "outputcurrencyid": "i4QdaEnkSxkAK4FRhRJcq7V7WgRN2XhzMD",
  "estimatedcurrencyout": 53.30897428,
  "estimatedcurrencystate": { ... }
}
```

Read this as: "Sending 10 VRSCTEST (net 9.9975 after fees) will yield approximately 53.31 VRSC-USD."

### Reserve → Reserve (Via Basket)

```bash
verus estimateconversion '{"currency":"VRSCTEST","convertto":"USD","via":"VRSC-USD","amount":100}'
```

Example output:
```json
{
  "netinputamount": 99.95000000,
  "estimatedcurrencyout": 568.27012650
}
```

Read this as: "100 VRSCTEST ≈ 568.27 USD through the VRSC-USD basket."

### Understanding the Fees

Compare `amount` vs `netinputamount`:
- **amount**: What you specified (e.g., 100)
- **netinputamount**: What actually enters the conversion (e.g., 99.95)
- **Difference**: the conversion fee only: 0.025% for one conversion (basket↔reserve), 0.05% when routed through a basket (reserve↔reserve, two conversions). A network transaction fee is paid separately and is not part of `netinputamount`

---

## Step 3: Execute the Conversion

Use [sendcurrency](../command-reference/multichain.md#sendcurrency) with the `convertto` parameter:

### Reserve → Basket

```bash
verus sendcurrency '*' '[{
  "address": "myidentity@",
  "amount": 10,
  "currency": "VRSCTEST",
  "convertto": "VRSC-USD"
}]'
```

### Basket → Reserve

```bash
verus sendcurrency '*' '[{
  "address": "myidentity@",
  "amount": 50,
  "currency": "VRSC-USD",
  "convertto": "VRSCTEST"
}]'
```

### Reserve → Reserve (Via Basket)

```bash
verus sendcurrency '*' '[{
  "address": "myidentity@",
  "amount": 100,
  "currency": "VRSCTEST",
  "convertto": "USD",
  "via": "VRSC-USD"
}]'
```

**Note:** For reserve-to-reserve conversions, you **must** use the `via` parameter to specify which basket to route through.

---

## Step 4: Verify the Result

The command returns an operation ID. Check the status:

```bash
# Check operation status
verus z_getoperationstatus '["opid-abc123-..."]'

# Check your balance
verus getbalance

# Check currency balances
verus getcurrencybalance '*'
```

---

## Multi-Hop Conversions

Sometimes there's no single basket connecting two currencies. You can chain conversions:

```
Example: Convert TokenA → TokenB
  No direct basket has both TokenA and TokenB

  Solution — two steps:
  1. TokenA → VRSC  (via BasketA which has TokenA + VRSC)
  2. VRSC → TokenB  (via BasketB which has VRSC + TokenB)
```

```bash
# Step 1: TokenA → VRSC
verus sendcurrency '*' '[{
  "address": "myidentity@",
  "amount": 100,
  "currency": "TokenA",
  "convertto": "VRSCTEST",
  "via": "BasketA"
}]'

# Wait for confirmation (~1 block)

# Step 2: VRSC → TokenB
verus sendcurrency '*' '[{
  "address": "myidentity@",
  "amount": 50,
  "currency": "VRSCTEST",
  "convertto": "TokenB",
  "via": "BasketB"
}]'
```

---

## Fees and Slippage

### Fee Structure

| Fee | Rate | Description |
|---|---|---|
| Conversion fee | 0.025% per conversion (0.05% via a basket) | Protocol constant, not set per currency. Visible in `netinputamount` vs `amount` |
| Transaction fee | Paid separately | Network fee for the transaction; not included in `netinputamount` |

### Slippage

The estimated output from `estimateconversion` may differ from the actual output because:
- Other conversions in the same block affect the price
- Conversions through one basket in the same block are solved and priced together, which is designed to remove the ordering advantage (v1.3.0 release notes)
- Large conversions relative to reserve size cause more price impact

**Tips to minimize slippage:**
1. Check reserve sizes with `getcurrency "BasketName"` — larger reserves = less slippage
2. Split large conversions across multiple blocks
3. Compare the estimate to the actual result and adjust future amounts accordingly

---

## Common Errors

| Error | Cause | Solution |
|---|---|---|
| `Source currency cannot be converted to destination` | No valid conversion path | Use `getcurrencyconverters` to find paths; use `via` for reserve↔reserve |
| `Insufficient funds` | Not enough source currency | Check balance with `getbalance` |
| `Invalid "convertto" currency <name> specified` | Typo in currency name | Verify with `getcurrency "name"` |
| `<name> must be a fractional currency or prior to start block to estimate a conversion price` | Reserve-to-reserve estimate without `via` (`<name>` is the target currency) | Add `"via":"<basket>"` |
| No output / zero estimated | Amount too small | Increase amount or check if basket has liquidity |

---

## Quick Reference

```bash
# Find conversion paths
verus getcurrencyconverters "CurrencyA" "CurrencyB"

# Estimate (direct)
verus estimateconversion '{"currency":"SRC","convertto":"DST","amount":N}'

# Estimate (via basket)
verus estimateconversion '{"currency":"SRC","convertto":"DST","via":"BASKET","amount":N}'

# Execute (direct)
verus sendcurrency '*' '[{"address":"DEST","amount":N,"currency":"SRC","convertto":"DST"}]'

# Execute (via basket)
verus sendcurrency '*' '[{"address":"DEST","amount":N,"currency":"SRC","convertto":"DST","via":"BASKET"}]'
```

---

## Related

- [estimateconversion](../command-reference/multichain.md#estimateconversion) — Estimate command reference
- [sendcurrency](../command-reference/multichain.md#sendcurrency) — Send/convert command reference
- [Basket Currencies and DeFi](../concepts/basket-currencies-defi.md) — How the AMM works
- [Bridge and Cross-Chain](../concepts/bridge-and-crosschain.md) — Converting bridged assets

---

*Checked against the Verus v1.3.0 help text and source. Conversions are paused network-wide as of December 2026, so the examples were not re-run.*
