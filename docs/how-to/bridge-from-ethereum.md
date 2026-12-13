# How To: Bridge from Ethereum

> Transfer ETH and ERC-20 tokens to Verus, and send VRSC back to Ethereum

> **Status (as of v1.3.0, December 2026):** the Ethereum bridge is not fully working. The bridge was exploited on 2026-05-17, and the network's notification oracle has DeFi functions temporarily disabled: any transaction with a cross-chain import or export, which includes bridge transfers and conversions, is rejected (a plain token definition was rejected on VRSCTEST on 2026-12-11). The v1.3.0 release notes say DeFi is not yet fully re-enabled, and that the bridge contract upgrade has not yet been voted on; an announcement or a minor release will follow. Do not send funds through the bridge until Verus announces it is re-enabled. The read-only commands below (`getcurrency`, `estimateconversion`, `getimports`, `getexports`) still answer, but that does not show transfers are being processed. Expected timeline: [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

---

## Prerequisites

- **Ethereum wallet** (MetaMask or similar) with ETH for gas + the amount to bridge
- **Verus wallet** — either Verus Desktop or Verus CLI (`verusd`) running and synced
- A **Verus destination address** (R-address) or **VerusID** to receive funds
- For CLI operations: Verus daemon running and synced with Bridge.vETH active

---

## Part 1: Ethereum → Verus (Web UI)

The simplest method. No coding required.

### Step 1: Open the Bridge Interface

Go to [eth.verusbridge.io](https://eth.verusbridge.io/)

### Step 2: Connect Your Ethereum Wallet

1. Click **Connect Wallet**
2. Select MetaMask (or your wallet)
3. Approve the connection

### Step 3: Select the Token to Bridge

Choose from:
- **ETH** — arrives as **vETH** on Verus
- **DAI** — arrives as **DAI.vETH** on Verus
- **MKR** — arrives as **MKR.vETH** on Verus

### Step 4: Enter Your Verus Destination

Enter your Verus R-address or VerusID (e.g., `myidentity@`).

> ⚠️ **Double-check the address.** Cross-chain transfers cannot be reversed.

### Step 5: Enter the Amount

Specify how much to bridge. The UI shows estimated fees and output.

### Step 6: Confirm the Transaction

1. Review the details
2. Click **Send**
3. Confirm the transaction in MetaMask
4. Pay the gas fee

### Step 7: Wait for Completion

The times below are community-reported approximations as of December 2026.

| Stage | Time |
|---|---|
| Ethereum confirmation | ~15 minutes |
| Bridge notarization | ~10-20 minutes |
| Verus import | ~1-2 minutes |
| **Total** | **~30-60 minutes** |

### Step 8: Verify on Verus

```bash
# Check your balance
verus getbalance

# Check specific currency balance (vETH, DAI.vETH, etc.)
verus getcurrencybalance '*'
```

---

## Part 2: Verus → Ethereum (CLI)

Send VRSC or other Verus-side currencies back to Ethereum.

### Step 1: Verify Bridge Status

```bash
verus getcurrency "Bridge.vETH"
```

Confirm the bridge is active and has reserves.

### Step 2: Send to Ethereum

Use [sendcurrency](../command-reference/multichain.md#sendcurrency) with `exportto`:

```bash
# Send VRSC to your Ethereum address
verus sendcurrency '*' '[{
  "address": "0xYourEthereumAddress",
  "amount": 10,
  "currency": "VRSC",
  "exportto": "vETH",
  "feecurrency": "veth"
}]'
```

```bash
# Send vETH back to Ethereum as ETH
verus sendcurrency '*' '[{
  "address": "0xYourEthereumAddress",
  "amount": 0.5,
  "currency": "vETH",
  "exportto": "vETH",
  "feecurrency": "veth"
}]'
```

### Step 3: Wait for Completion

Same timing as ETH → Verus: approximately 30-60 minutes (~1 hour typical) for notarization and import on the Ethereum side.

### Step 4: Verify on Ethereum

Check your Ethereum wallet or use a block explorer (Etherscan) to confirm receipt.

---

## Part 3: Bridge + Convert in One Step

You can bridge **and** convert simultaneously. For example, convert vETH to VRSC through the Bridge.vETH basket:

```bash
# Convert vETH → VRSC through Bridge.vETH
verus sendcurrency '*' '[{
  "address": "myidentity@",
  "amount": 0.5,
  "currency": "vETH",
  "convertto": "VRSC",
  "via": "Bridge.vETH"
}]'
```

Or estimate first:

```bash
verus estimateconversion '{"currency":"vETH","convertto":"VRSC","via":"Bridge.vETH","amount":0.5}'
```

---

## Contract Addresses

> **Warning:** nothing in these tables is a deposit address. Do not send ETH or tokens to any address shown here; make bridge transfers through the bridge website. The hex values in the "Verus currency id in hex" column are Verus currency identifiers written in hex (the identifier used inside bridge calls), not Ethereum contracts. The "Ethereum address recorded by the daemon" column holds what the daemon reports in `nativecurrencyid` (as of v1.3.0, December 2026): for DAI and MKR that is the token's own ERC-20 contract; for vETH it is the bridge contract address the chain was defined with (ETH itself is not an ERC-20 token), and it may change when the bridge contracts are upgraded.

### Ethereum Mainnet

| Name | Verus currency id in hex (identifier used inside bridge calls, not a token contract) | Ethereum address recorded by the daemon (`nativecurrencyid`) |
|---|---|---|
| VRSC Token | not applicable | `0xBc2738BA63882891094C99E59a02141Ca1A1C36a` (not verified by the v1.3.0 audit; confirm on the bridge website before use) |
| vETH | `0x454CB83913D688795E237837d30258d11ea7c752` | `0x71518580f36feceffe0721f06ba4703218cd7f63` (bridge contract address in the chain definition; not an ERC-20 token, not a deposit address) |
| Bridge.vETH | not applicable | `0xE6052Dcc60573561ECef2D9A4C0FEA6d3aC5B9A2` (not verified by the v1.3.0 audit; confirm on the bridge website before use) |
| DAI.vETH | `0x8b72F1c2D326d376aDd46698E385Cf624f0CA1dA` | `0x6b175474e89094c44da98b954eedeac495271d0f` |
| MKR.vETH | `0x65b5AaC6A4aa0Eb656AB6B8812184e7545b6A221` | `0x9f8f72aa9304c8b593d555f12ef6589cc3a579a2` |

### Sepolia Testnet

| Name | Verus currency id in hex (identifier used inside bridge calls, not a token contract) | Ethereum address recorded by the daemon (`nativecurrencyid`) |
|---|---|---|
| VRSCTEST | `0xA6ef9ea235635E328124Ff3429dB9F9E91b64e2d` | not recorded |
| vETH | `0x67460C2f56774eD27EeB8685f29f6CEC0B090B00` | `0xcaa98a4ec79dac8a06cb3bfdcf5351b6576d939f` (bridge contract address in the chain definition; not an ERC-20 token, not a deposit address) |
| Bridge.vETH | `0xffEce948b8A38bBcC813411D2597f7f8485a0689` | not recorded |

---

## Fees

The Ethereum gas, export fee and ETH budget figures below are community-reported approximations as of December 2026; the daemon cannot check them.

| Fee Type | Amount | Notes |
|---|---|---|
| Ethereum gas | Variable (~$5-50) | Depends on network congestion |
| Bridge export fee | ~0.003 ETH | Fixed bridge fee |
| Verus transaction fee | 0.0001 VRSC | Standard Verus fee |
| AMM conversion fee | 0.025% per conversion (0.05% for a reserve-to-reserve conversion through a basket, e.g. vETH → VRSC via Bridge.vETH) | Only if converting |

**Budget approximately 0.01 ETH for fees** on top of the amount you want to bridge.

---

## Testnet Notes

- Use **Sepolia** testnet on the Ethereum side
- Use **VRSCTEST** on the Verus side
- Testnet bridge may not always be active — check with `verus -testnet getcurrency "Bridge.vETH"`
- Get Sepolia ETH from faucets (e.g., sepoliafaucet.com)
- The testnet bridge UI is also at [eth.verusbridge.io](https://eth.verusbridge.io/) (select testnet)

---

## Troubleshooting

| Issue | Solution |
|---|---|
| Transaction stuck on Ethereum | Wait for finality (~15 min). If gas was too low, speed up in MetaMask. |
| Funds not appearing on Verus | Wait up to 45 minutes. Check `verus getimports "Bridge.vETH"` for pending imports. |
| "Bridge not launched" error | Bridge.vETH may not be active. Check with `verus getcurrency "Bridge.vETH"`. |
| Invalid destination address | Ensure the Verus R-address or i-address is valid. Verify with `verus validateaddress "address"`. |
| Ethereum gas too high | Wait for lower gas or increase your gas limit. Bridge transactions use ~200-500k gas. |
| Wrong token received | ETH arrives as vETH, not VRSC. Use a conversion to swap vETH → VRSC if needed. |

### Checking Transfer Status

```bash
# Check pending imports from Ethereum
verus getimports "Bridge.vETH"

# Check pending exports to Ethereum
verus getexports "Bridge.vETH"

# Check bridge reserves and status
verus getcurrency "Bridge.vETH"
```

---

## Related

- [Bridge and Cross-Chain](../concepts/bridge-and-crosschain.md) — How the bridge works
- [How To: Convert Currencies](convert-currencies.md) — Convert bridged assets
- [sendcurrency](../command-reference/multichain.md#sendcurrency) — Command reference
- [Basket Currencies and DeFi](../concepts/basket-currencies-defi.md) — Bridge.vETH as a basket

---

*Checked against the Verus v1.3.0 help text and source. Bridge transfers are paused as of December 2026, so the examples were not re-run.*
