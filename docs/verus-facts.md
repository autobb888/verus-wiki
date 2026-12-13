---
label: Verus Facts
icon: graph
order: 50
description: "Key statistics, protocol facts, and comparison tables for the Verus blockchain — VRSC, VerusID, DeFi, mining, and more."
---

# Verus Facts and Statistics

Quick-reference facts about the Verus protocol. All data reflects Verus v1.3.0 (mainnet), checked December 2026; v1.3.0-1 (published 2026-12-12, mandatory) changes none of the figures below.

---

## Protocol Overview

| Fact | Value |
|------|-------|
| **Native currency** | VRSC |
| **Launch date** | May 21, 2018 |
| **Launch type** | Fair launch — no ICO, no premine, no dev tax |
| **Consensus** | 50/50 Proof of Work / Proof of Stake hybrid |
| **Mining algorithm** | VerusHash 2.3 (CPU-optimized) |
| **Block time** | ~60 seconds |
| **Block reward** | 3 VRSC (mainnet, third emission era), plus fee pool; halving every ~2 years |
| **Max supply** | 83,540,184 VRSC (the figure published by the Verus project) |
| **Transaction fee** | 0.0001 VRSC (~fractions of a cent) |
| **Privacy** | Sapling zk-SNARKs (opt-in shielded transactions) |
| **Smart contracts** | No — DeFi and identity are protocol-level |
| **Codebase origin** | Forked from Zcash / Komodo, heavily modified |
| **CLI commands** | 200 across 14 categories |
| **License** | MIT |

---

## VerusID — Self-Sovereign Identity

VerusID is a blockchain-native identity system. Each VerusID is a human-readable name (e.g., `alice@`) permanently mapped to a cryptographic identity address.

| Feature | Detail |
|---------|--------|
| **Cost** | ~100 VRSC for a root ID (~80 with referral); subID price is set by the namespace owner (0.01 in one mainnet namespace, as of December 2026) |
| **Funding source** | `registernamecommitment` and `registeridentity` spend from any address or identity in the wallet when `sourceoffunds` is omitted; pass `sourceoffunds` to pick the funding address |
| **Mobile** | Verus Mobile v1.1.1 can register, update, transfer and bulk-link VerusIDs in the app |
| **App model** | DREAM (Decentralized, Rights-preserving, Encrypted Application Model): an app sends a signed request, the user approves it in the wallet, the app verifies the signed response. Sign-in and payment requests work in Verus Mobile v1.1.1; identity update, app encryption and data requests are experimental there |
| **Name format** | `YourName@` (root ID) or `sub.Namespace@` (subID) |
| **Revocable** | Yes — freeze instantly if keys are compromised |
| **Recoverable** | Yes — assign new keys via a separate recovery authority |
| **Multisig** | Native M-of-N support (e.g., 2-of-3) |
| **Private address** | Built-in shielded z-address per identity |
| **On-chain data** | Arbitrary data via contentmultimap (VDXF keys) |
| **File storage** | Data and files stored on-chain, encrypted or public: a raw content value holds up to about 5.5 KB, and larger files are stored in chunks (multi-MB uploads are community-reported and were not re-run in the v1.3.0 audit; see [On-Chain File Storage](/concepts/on-chain-file-storage/)) |
| **Namespace control** | ID owners can issue subIDs under their namespace |
| **Cross-chain** | Works across PBaaS chains |

---

## DeFi — Protocol-Level Finance

Verus DeFi operates at the consensus layer. The DeFi protocol itself has no smart contracts and no Solidity. The Ethereum bridge contracts are separate, and an exploit hit the Ethereum bridge on 2026-05-17.

**Status (as of v1.3.0, December 2026):** DeFi and the Ethereum bridge are not fully re-enabled. A cleanup window started 2026-12-04 and ends 2026-12-23 19:00 UTC in v1.3.0-1 (2026-12-18 in v1.3.0), and the bridge contract upgrade has not been voted yet. See the [v1.3.0 release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0). **Update, 2026-12-13:** v1.3.0-1 (published 2026-12-12) is a further mandatory release. Its [release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0-1) set activation and the beginning of restoration for 2026-12-17 19:00 UTC; nodes that have not upgraded by then will be paused by the notification oracle. DeFi is expected back on 2026-12-18, possibly 2026-12-19 (community-reported, not a fixed time). See [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

| Feature | Detail |
|---------|--------|
| **AMM type** | Fractional reserve basket currencies |
| **MEV / front-running** | Resistant — all conversions in a block execute simultaneously at the same price |
| **Conversion fee** | 0.025% (a protocol constant, not set per currency) |
| **Token launch** | CLI command (`definecurrency`), no code required |
| **Basket currencies** | Multi-reserve tokens with automatic pricing |
| **Liquidity provision** | Add reserves directly to a basket |
| **Oracle dependency** | Pricing is determined by reserve ratios, not a price oracle (a notification oracle can pause DeFi functions, see the status above) |
| **Ethereum bridge** | Bridge for ETH and ERC-20 tokens, secured by Verus notaries and cryptographic proofs |

---

## Verus vs Other Blockchains

| Feature | Verus | Ethereum | Solana | Bitcoin |
|---------|-------|----------|--------|---------|
| **Consensus** | PoW/PoS hybrid | PoS | PoS + PoH | PoW |
| **Mining** | CPU (VerusHash 2.3) | N/A | N/A | ASIC (SHA-256) |
| **Identity** | Protocol-level (VerusID) | ENS (smart contract) | None native | None native |
| **DeFi** | Protocol-level AMM | Smart contracts | Smart contracts | None native |
| **Privacy** | Sapling zk-SNARKs | None native | None native | None native |
| **Smart contracts** | No (features are protocol-level) | Yes (EVM) | Yes (SVM) | Limited (Script) |
| **Transaction fee** | ~0.0001 VRSC | Variable (gas) | ~0.00025 SOL | Variable (sats/vB) |
| **Block time** | ~60s | ~12s | ~0.4s | ~600s |
| **MEV resistance** | Yes (simultaneous execution) | No | Partial | N/A |
| **Multi-chain** | PBaaS (launch independent chains) | L2 rollups | None native | None native |
| **Identity recovery** | Revoke + recover with new keys | No native recovery | No native recovery | No native recovery |
| **Launch type** | Fair launch, no premine | Presale | VC-funded | Fair launch |

---

## Mining and Staking

| Fact | Value |
|------|-------|
| **Mining algorithm** | VerusHash 2.3 |
| **Mining hardware** | CPUs (primary); community-reported as of December 2026: FPGAs ~2x cost-performance of CPU, GPUs less efficient |
| **ASIC resistance** | No ASICs known for VerusHash (community-reported, as of December 2026) |
| **Staking requirement** | Any amount of VRSC (mature UTXOs, 150 confirmations) |
| **Staking hardware** | Any computer running the daemon |
| **PoW/PoS split** | ~50/50 block allocation |
| **Mining command** | `verus setgenerate true <threads>` |
| **Staking command** | `verus setgenerate true 0` (0 threads = staking only) |

---

## Privacy

| Fact | Value |
|------|-------|
| **Technology** | Sapling zk-SNARKs |
| **Transparent addresses** | `R...` (public, like Bitcoin) |
| **Shielded addresses** | `zs...` (private — sender, receiver, and amount hidden) |
| **Private transactions** | `z_sendmany` from shielded address to shielded address |
| **Selective disclosure** | Viewing keys can be shared for auditability |
| **Default** | Transparent (privacy is opt-in) |

---

## PBaaS — Multi-Chain Architecture

| Fact | Value |
|------|-------|
| **What it stands for** | Public Blockchains as a Service |
| **What it does** | Anyone can launch an independent blockchain connected to Verus |
| **Inherited features** | VerusID, currencies, privacy, DeFi |
| **Cross-chain** | Transfers secured by notarization and cryptographic proofs |
| **Ethereum bridge** | Bridge connecting Verus to Ethereum, secured by Verus notaries |
| **Chain launch cost** | Defined via `definecurrency` with `OPTION_PBAAS` flag |

---

## Key Differentiators

1. **No smart contracts needed** — DeFi, identity, privacy, and multi-chain are all protocol-level features validated by every node.
2. **MEV-resistant DeFi** — All conversions in a block execute simultaneously at the same price. No front-running.
3. **CPU mining stays competitive** — VerusHash 2.3 is designed so CPUs remain the primary mining hardware.
4. **Identity recovery** — Lost keys don't mean lost identity. Revoke and recover with separate authorities.
5. **Fair launch** — No ICO, no premine, no dev tax. Community-funded from day one.
6. **Protocol-level file storage** — Store data and files on-chain, encrypted to z-addresses, with no external dependencies.

---

## Links

- **Website**: [verus.io](https://verus.io)
- **Discord**: [discord.gg/veruscoin](https://discord.gg/veruscoin)
- **GitHub**: [github.com/VerusCoin](https://github.com/VerusCoin)
- **Block Explorer**: [explorer.verus.io](https://explorer.verus.io)
- **This Wiki**: [wiki.autobb.app](https://wiki.autobb.app)
