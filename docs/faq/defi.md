---
label: DeFi
icon: sync
order: 80
description: "Frequently asked questions about Verus DeFi — basket currencies, protocol-level AMM, MEV resistance, and the Ethereum bridge."
---

# DeFi FAQ

Common questions about decentralized finance on Verus — how it works without smart contracts.

---

## When will DeFi be back?

**DeFi is expected back on 2026-12-18, possibly 2026-12-19.** That is the expectation passed on to this wiki from the Verus community on 2026-12-13; neither the release notes nor the source code gives a date for it. It is not a fixed time: DeFi returns when the network's notification oracle lifts its switch, after the developers have checked that the balance adjustments described below came out right.

| Step | When | Where this comes from |
|------|------|-----------------------|
| v1.3.0 activates, the second cleanup window opens, VerusHash 2.3 starts | 2026-12-04 19:00 UTC | v1.3.0 source and release notes |
| v1.3.0-1 published, a mandatory update | 2026-12-12 | [v1.3.0-1 release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0-1) |
| "Activation and beginning of restoration" on all chains; nodes not on v1.3.0-1 are paused | 2026-12-17 19:00 UTC | v1.3.0-1 release notes |
| Balances and baskets affected by the exploit are adjusted (the "rebalance") | 2026-12-18 | Community-reported; not in the release notes |
| DeFi switched back on | Expected 2026-12-18, may run into 2026-12-19 | Community-reported; the switch belongs to the notification oracle |
| Latest time the cleanup window can stay open | 2026-12-23 19:00 UTC | v1.3.0-1 source (`src/pbaas/crosschainrpc.h`; it was 2026-12-18 in v1.3.0). The oracle can close the window earlier |

**What happens during the restoration.** The source code describes the planned sequence (a comment in `src/txdb.cpp`, the same in v1.3.0 and v1.3.0-1). This is the developers' plan as written there, not something observed on chain:

1. DeFi runs with restrictions inside the cleanup window: pending cross-chain transfers complete, refunds are made, and no new conversions or cross-chain sends are accepted, except those that come out of an import or are signed by an adjustment identity.
2. Outputs that hold a currency affected by the exploit come under the control of one adjustment identity per chain (`bridgecleanupadjuster.vrsc@`, and one each for vARRR, vDEX and CHIPS).
3. Adjustment transactions reduce the affected currency amounts, in addresses and in basket reserves, and reimburse holders of affected baskets.
4. Each address's loss is recorded as credit toward a restitution currency, measured in vETH and tBTC.vETH.
5. The vote on the Ethereum bridge contract upgrade runs at the same time.
6. When the contract upgrade and all adjustment transactions are complete, the window closes, the adjustment identities are burned, and full DeFi is re-enabled.

Community reports speak of a new basket and a restitution token being distributed to affected holders. The release notes name neither, and the source speaks only of a "restitution currency", so this page gives no name or amount for them.

**Until the switch is lifted,** any transaction that converts, launches a currency or crosses to another chain is rejected. Launching a currency was tried on a v1.3.0-1 testnet node on 2026-12-12 and failed with `bad-txns-failed-precheck`. Plain sends, VerusID operations and marketplace offers work (all run on that node the same day).

---

## How does Verus DeFi work without smart contracts?

**Verus DeFi is built directly into the protocol's consensus rules. The AMM, currency conversions, and token launches are validated by every node — like how Bitcoin validates "you can't spend coins you don't have."**

On Ethereum, DeFi runs in smart contracts — separate programs deployed on the blockchain that can have bugs, exploits, and admin keys. On Verus, the equivalent functionality is part of the node software itself:

| Ethereum DeFi | Verus DeFi |
|---------------|-----------|
| Smart contract (Solidity code) | Protocol consensus rules |
| Can have bugs/exploits | Same code secures every basket |
| Contract owner can change rules | A currency's rules are set when it is defined; protocol changes come with network upgrades |
| High gas costs | 0.0001 VRSC per transaction |
| Requires audit | No separate contract to audit (the node software itself was audited for v1.3.0, per the release notes) |

This doesn't mean Verus is "better" for all use cases — you can't write arbitrary DeFi logic. But for the features it provides (AMM, token launch, conversions), the protocol-level approach eliminates entire categories of risk.

> **Status (as of v1.3.0, December 2026):** DeFi on Verus is not fully re-enabled after the Ethereum bridge exploit of 2026-05-17. Verus v1.3.0 (published 2026-12-02) is the mandatory security release that prepares for re-enabling it; a second cleanup window started 2026-12-04 and ends 2026-12-23 19:00 UTC in v1.3.0-1 (2026-12-18 in v1.3.0), and the v1.3.0 release notes say one more release may follow before DeFi is fully re-enabled. v1.3.0-1 (published 2026-12-12) is that further mandatory release: its notes set activation and the beginning of restoration for 2026-12-17 19:00 UTC and say nodes that have not upgraded by then will be paused by the notification oracle. DeFi is expected back on 2026-12-18 or 2026-12-19 (community-reported); see [When will DeFi be back?](#when-will-defi-be-back) above. The mechanisms described on this page are unchanged, but check the [v1.3.0](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0) and [v1.3.0-1](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0-1) release notes before relying on conversions, baskets or the bridge. On mainnet, `estimateconversion` still returns estimates for `Bridge.vETH`.

Learn more: [Basket Currencies and DeFi](/concepts/basket-currencies-defi/) | [Currencies and Tokens](/concepts/currencies-and-tokens/)

---

## What is a basket currency?

**A basket currency is a token backed by reserves of one or more other currencies, with automatic on-chain conversion via a protocol-level AMM. Think of it like a decentralized ETF.**

When someone buys a basket currency with one of its reserves, that reserve flows into the basket and new tokens are minted. When someone sells, tokens are burned and reserves flow out. The price adjusts automatically based on reserve ratios.

Example:
```
MYBASKET (basket currency)
├── Reserve: VRSC  (weight: 50%)
└── Reserve: USDC  (weight: 50%)

Buy MYBASKET with VRSC → VRSC enters reserves, MYBASKET minted
Sell MYBASKET for VRSC → MYBASKET burned, VRSC exits reserves
```

Basket currencies are created with a single CLI command (`definecurrency`) — no code required.

Learn more: [Basket Currencies and DeFi](/concepts/basket-currencies-defi/) | [How to Convert Currencies](/how-to/convert-currencies/)

---

## Does Verus have MEV?

**Verus is MEV-resistant by design. All currency conversions within a single block execute simultaneously at the same price, making front-running impossible.**

On Ethereum, miners/validators can reorder transactions to extract value (MEV). Bots watch the mempool and insert transactions before yours to profit from price changes. This is a major problem:

- **Sandwich attacks**: Bot buys before you, sells after you
- **Front-running**: Bot copies your trade at a better price
- **Back-running**: Bot trades immediately after a large order

On Verus, all conversions in a block are batched and executed at one price. There's no ordering advantage — a transaction submitted first gets the same price as one submitted last (within the same block). This eliminates the entire MEV category.

Learn more: [Basket Currencies and DeFi — MEV Resistance](/concepts/basket-currencies-defi/#mev-resistance-fair-pricing)

---

## How do I swap currencies on Verus?

**Use the `sendcurrency` command with a `convertto` parameter. The protocol handles the conversion through the basket currency's reserves.**

```bash
# Convert 100 VRSC to Bridge.vETH (via the basket currency)
verus sendcurrency '*' '[{"currency":"VRSC","convertto":"Bridge.vETH","amount":100,"address":"your_address@"}]'
```

You can estimate the conversion first:
```bash
verus estimateconversion '{"currency":"VRSC","convertto":"Bridge.vETH","amount":100}'
```

The conversion fee is 0.025%, a fixed protocol constant rather than a per-currency setting. The price is determined by reserve ratios after all conversions in the block are applied, so a large conversion moves the price; `estimateconversion` takes pending conversions, fees and slippage into account.

Learn more: [How to Convert Currencies](/how-to/convert-currencies/)

---

## How do I launch a token on Verus?

**Use the `definecurrency` CLI command. No programming, no Solidity, no deployment scripts — just specify the parameters and the protocol creates it.**

Simple token:
```bash
verus -chain=vrsctest definecurrency '{"name":"MyToken","options":32,"preallocations":[{"my_address@":1000000}]}'
```

Basket currency (with reserves):
```bash
verus definecurrency '{"name":"MyBasket","options":33,"currencies":["VRSC","Bridge.vETH"],"initialcontributions":[1000,5],"conversions":[1,1],"initialsupply":1000}'
```

`definecurrency` builds the definition transaction, which is broadcast with `sendrawtransaction`; the identity with the same name pays for it. Once that transaction is mined and the currency has launched, the token exists as a first-class protocol object that can be sent, received, converted, and traded on the marketplace.

Learn more: [How to Launch a Token](/how-to/launch-token/) | [Tutorial: Launch Your First Token](/tutorials/launch-your-first-token/)

---

## What is the Ethereum bridge?

**A decentralized bridge, secured by Verus notaries and cryptographic proofs, that connects Verus and Ethereum, allowing transfers of ETH, ERC-20 tokens, VRSC, and Verus currencies between the two networks.**

The bridge uses a notarization system — Verus notaries monitor both chains and confirm cross-chain transactions. The bridge is designed so that no single entity controls it, and its proofs are checked by the same consensus mechanism as the rest of the protocol.

What you can do:
- Send ETH and ERC-20 tokens from Ethereum to Verus
- Send VRSC and Verus currencies from Verus to Ethereum
- Use ETH and ERC-20 tokens in Verus DeFi (basket currencies)

> **Status (as of v1.3.0, December 2026):** Following the Ethereum bridge exploit of 2026-05-17, the above is not fully available right now. The bridge contract upgrade has not been voted yet: v1.3.0 does not include the hash needed to vote, and an announcement or a minor release will follow. Max reserve currencies per basket is 20 in v1.3.0 (previously 10), for new currency definitions after the cleanup window closes. See the [v1.3.0 release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0). Expected timeline: [When will DeFi be back?](#when-will-defi-be-back).

Learn more: [How to Bridge from Ethereum](/how-to/bridge-from-ethereum/) | [Bridge and Cross-Chain](/concepts/bridge-and-crosschain/)
