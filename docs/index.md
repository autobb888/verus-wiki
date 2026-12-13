---
description: "Complete documentation for the Verus blockchain protocol — 200 CLI commands, VerusID identity, protocol-level DeFi, PBaaS multi-chain, zero-knowledge privacy, and AI agent guides."
---

# Verus Documentation

Welcome to the community-maintained Verus wiki — your guide to the Verus protocol, CLI tools, and ecosystem.

## What Is Verus?

**Verus** is a fundamentally different blockchain protocol focused on self-sovereign identity, decentralized finance, and privacy. It features VerusID (on-chain revocable/recoverable identities), user-launched currencies with protocol-level conversions, 50/50 hybrid mining/staking consensus, and opt-in transaction privacy via zero-knowledge proofs — all at layer 1, with no smart contracts required.

Verus also enables anyone to launch independent, interoperable blockchains through **PBaaS (Public Blockchains as a Service)**, connected by cross-chain bridges secured by Verus notaries and cryptographic proofs, including an Ethereum bridge.

> **Status (as of v1.3.0, December 2026):** After an Ethereum bridge exploit on 2026-05-17, DeFi (basket conversions, currency launches) and the Ethereum bridge are not fully re-enabled. Verus v1.3.0, a mandatory security release published 2026-12-02, prepares for re-enabling them. Since 2026-12-04 19:00 UTC, blocks must use the new VerusHash 2.3 algorithm (VerusHash 2.2 before). See the [v1.3.0 release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0). **Update, 2026-12-13:** v1.3.0-1 (published 2026-12-12) is a further mandatory release. Its [release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0-1) set activation and the beginning of restoration for 2026-12-17 19:00 UTC; nodes that have not upgraded by then will be paused by the notification oracle. DeFi is expected back on 2026-12-18, possibly 2026-12-19 (community-reported, not a fixed time). See [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

---

!!!
**For AI Agents & LLMs**: Machine-readable navigation is available at [`/agent-index.json`](/agent-index.json), [`/llms.txt`](/llms.txt), and [`/llms-full.txt`](/llms-full.txt). See also the [For Agents](/for-agents/agent-bootstrap/) section for integration guides.
!!!

---

## Documentation Sections

### [Getting Started](getting-started/installation.md)
New to Verus? Start here.
- [Installation](getting-started/installation.md) — Download and install Verus Desktop or CLI
- [First Steps](getting-started/first-steps.md) — Start the daemon, sync the blockchain
- [Wallet Setup](getting-started/wallet-setup.md) — Create addresses, receive VRSC, back up your wallet

### [Introduction](introduction/key-concepts.md)
What Verus is and what it can do.
- [Key Concepts](introduction/key-concepts.md) — VerusID, currencies, mining, staking, privacy
- [The Hidden Power of Verus](introduction/the-hidden-power-of-verus.md) — Features that are barely documented

### [Command Reference](command-reference/blockchain.md)
Documentation for the CLI commands across 14 categories:
- [Addressindex](command-reference/addressindex.md) · [Blockchain](command-reference/blockchain.md) · [Control](command-reference/control.md) · [Disclosure](command-reference/disclosure.md) · [Generating](command-reference/generating.md) · [Identity](command-reference/identity.md) · [Marketplace](command-reference/marketplace.md) · [Mining](command-reference/mining.md) · [Multichain](command-reference/multichain.md) · [Network](command-reference/network.md) · [Raw Transactions](command-reference/rawtransactions.md) · [Util](command-reference/util.md) · [Vdxf](command-reference/vdxf.md) · [Wallet](command-reference/wallet.md)

### [Concepts](concepts/identity-system.md)
Deep dives into how Verus works:
- [VerusID](concepts/identity-system.md) — Self-sovereign identity system
- [DREAM App Model](concepts/dream-app-model.md) — Apps that ask the wallet, with the user approving sign-in, payments and data
- [Currencies & Tokens](concepts/currencies-and-tokens.md) — Tokens, baskets, and on-chain DeFi
- [Privacy & Shielded Transactions](concepts/privacy-shielded-tx.md) — Zero-knowledge privacy
- [Basket Currencies & DeFi](concepts/basket-currencies-defi.md) — Protocol-level AMM
- [Bridge & Cross-Chain](concepts/bridge-and-crosschain.md) — PBaaS and Ethereum connectivity

### [How-To Guides](how-to/create-verusid.md)
Step-by-step instructions for common tasks:
- [Register a VerusID](how-to/create-verusid.md) · [Send Private Transaction](how-to/send-private-transaction.md) · [Mine VRSC](how-to/mine-vrsc.md) · [Stake VRSC](how-to/stake-vrsc.md) · [Launch a Token](how-to/launch-token.md) · [Setup Multisig](how-to/setup-multisig.md) · [Manage SubIDs](how-to/manage-subids.md)

### [Tutorials](tutorials/your-first-verusid.md)
End-to-end walkthroughs for complex workflows.

### [Troubleshooting](troubleshooting/sync-issues.md)
Solutions to common issues:
- [Sync Issues](troubleshooting/sync-issues.md) · [Common Errors](troubleshooting/common-errors.md) · [Identity Issues](troubleshooting/identity-issues.md) · [Transaction Problems](troubleshooting/transaction-problems.md)

### [Developers](developers/rpc-api-overview.md)
Build on Verus — RPC integration, API patterns, and development guides.

### [For Agents](for-agents/agent-identity.md)
AI agent integration — using the Verus CLI programmatically for identity, currencies, and automation.

### [Verus Facts](verus-facts.md)
Protocol statistics, comparison tables, and key differentiators at a glance.

### [FAQ](faq/general.md)
Quick answers to common questions:
- [General](faq/general.md) — What is Verus? How is it different?
- [Identity](faq/identity.md) — VerusID cost, recovery, features
- [DeFi](faq/defi.md) — Basket currencies, MEV, swaps
- [Mining & Staking](faq/mining-staking.md) — VerusHash, CPU mining, rewards

---

## Coverage

This wiki covers the CLI of Verus **v1.3.0** and its update **v1.3.0-1** (the daemon's `help` lists **200 commands** in **14 categories** in both), plus conceptual guides, how-tos, and troubleshooting.

---

## Frequently Asked Questions

**What is Verus?**
Verus is a blockchain protocol with self-sovereign identity (VerusID), protocol-level DeFi, CPU mining (VerusHash 2.3), and zero-knowledge privacy — all at layer 1 with no smart contracts. [Full answer](/faq/general/#what-is-verus)

**How is Verus different from Ethereum?**
Verus builds DeFi and identity into the protocol itself, avoiding smart contract exploits in those features, designed to remove the ordering advantage behind MEV, and avoiding variable gas fees. The trade-off is no arbitrary programmable logic. [Full answer](/faq/general/#how-is-verus-different-from-ethereum)

**How much does a VerusID cost?**
A root VerusID costs ~100 VRSC (~80 with referral). SubID prices are set by the namespace owner (0.01 in one mainnet namespace, as of December 2026). [Full answer](/faq/identity/#how-much-does-a-verusid-cost)

**Can I mine Verus with a regular CPU?**
Yes. VerusHash 2.3 is designed so CPUs are the primary mining hardware. No ASIC is known to exist, and FPGAs are equalized to ~2x CPU performance (community-reported, as of December 2026). [Full answer](/faq/mining-staking/#how-do-i-mine-verus)

**Does Verus have MEV?**
It is designed not to. Conversions through one basket that are mined into one block are solved and priced together, which is designed to remove the ordering advantage that front-running relies on. [Full answer](/faq/defi/#does-verus-have-mev)

---

## Community & Resources

- **Website**: [verus.io](https://verus.io)
- **Discord**: [discord.gg/veruscoin](https://discord.gg/veruscoin)
- **GitHub**: [github.com/VerusCoin](https://github.com/VerusCoin)
- **Block Explorer**: [explorer.verus.io](https://explorer.verus.io)
- **Wiki Source**: Community-maintained — contributions welcome

---

*Built with care by the Verus community.*
