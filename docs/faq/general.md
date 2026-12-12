---
label: General
icon: question
order: 100
description: "Frequently asked questions about the Verus blockchain — what it is, how it differs from Ethereum, and its origins."
---

# General FAQ

Common questions about the Verus protocol, answered directly.

---

## What is Verus?

**Verus is a blockchain protocol with self-sovereign identity, protocol-level DeFi, CPU mining, and zero-knowledge privacy — all built into layer 1 with no smart contracts.**

Verus (VRSC) launched in May 2018 as a fair launch with no ICO, no premine, and no developer tax. It provides features that most blockchains implement through smart contracts — identity, decentralized exchange, multi-chain interoperability, and privacy — directly at the protocol level, validated by every node in the network.

Key capabilities:
- **VerusID**: Human-readable, revocable, recoverable on-chain identity
- **Basket currencies**: Protocol-level AMM with MEV resistance
- **50/50 hybrid mining/staking**: CPU-mineable with VerusHash 2.3
- **Sapling privacy**: Full zero-knowledge shielded transactions
- **PBaaS**: Launch independent, interoperable blockchains
- **Ethereum bridge**: Bridge to Ethereum, secured by Verus notaries and cryptographic proofs

> **Status (as of v1.3.0, December 2026):** After an Ethereum bridge exploit on 2026-05-17, DeFi (basket conversions, liquidity pools) and the Ethereum bridge are not fully re-enabled. Verus v1.3.0, a mandatory security release published 2026-12-02, prepares for re-enabling them, and the Ethereum bridge contract upgrade has not been voted yet. See the [v1.3.0 release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0). Since 2026-12-04 19:00 UTC, blocks must use the new VerusHash 2.3 algorithm (VerusHash 2.2 before). **Update, 2026-12-12:** v1.3.0-1 is a further mandatory release (hardening and performance). Its release notes set activation for 2026-12-17 19:00 UTC and say nodes that have not upgraded by then will be paused by the notification oracle; see the [v1.3.0-1 release notes](https://github.com/VerusCoin/VerusCoin/releases/tag/v1.3.0-1).

Learn more: [Key Concepts](/introduction/key-concepts/) | [The Hidden Power of Verus](/introduction/the-hidden-power-of-verus/)

---

## How is Verus different from Ethereum?

**Verus builds DeFi and identity into the protocol itself, while Ethereum relies on smart contracts. This avoids smart contract exploits in those features, is designed to remove the ordering advantage behind MEV, and avoids variable gas fees.**

| Aspect | Verus | Ethereum |
|--------|-------|----------|
| DeFi | Protocol-level AMM | Smart contracts (Uniswap, etc.) |
| Identity | VerusID (protocol-native) | ENS (smart contract) |
| MEV | Resistant (simultaneous execution) | Rampant |
| Privacy | Sapling zk-SNARKs | No native privacy |
| Fees | ~0.0001 VRSC | Variable gas fees |
| Smart contracts | No (not needed) | Yes (EVM/Solidity) |
| Mining | CPU (VerusHash 2.3) | N/A (Proof of Stake) |
| Token launch | CLI command, no code | Requires Solidity contract |

The trade-off: Ethereum has a much larger ecosystem and supports arbitrary programmable logic. Verus's features are powerful but fixed — you can't write custom smart contract logic, because the protocol provides the most-needed features natively.

Learn more: [Verus Facts — Comparison Table](/verus-facts/#verus-vs-other-blockchains)

---

## Is Verus a fork of Zcash?

**Yes, originally. Verus forked from Komodo (which forked from Zcash), but has been so heavily modified that the codebase is now fundamentally different.**

The Zcash heritage gives Verus its Sapling zero-knowledge proof system for private transactions. However, Verus has added:

- An entirely new identity system (VerusID)
- Protocol-level DeFi (basket currencies and AMM)
- PBaaS multi-chain architecture
- VerusHash 2.3 mining algorithm
- A native marketplace with atomic swaps
- VDXF structured data standard
- On-chain file storage
- An Ethereum bridge secured by Verus notaries and cryptographic proofs
- 200 CLI commands (vs ~80 in base Zcash)

The relationship is similar to how Android started from Linux — the foundation is there, but the end product is a different system entirely.

---

## Who created Verus?

**Verus was created by Michael Toutonghi, former VP and Technical Fellow at Microsoft, where he co-invented the .NET platform.**

The project launched in 2018 with a fair launch model: no ICO, no premine, no investor allocation, and no developer tax. Development is funded by the community. The protocol is open-source under the MIT license.

- **GitHub**: [github.com/VerusCoin](https://github.com/VerusCoin)
- **Website**: [verus.io](https://verus.io)

---

## Is Verus decentralized?

**Yes. Verus has no governance token voting, and protocol rules change only through network-wide upgrades.** A bridge contract upgrade needs a notary vote, and a notification oracle can temporarily disable DeFi functions (see the status note above).

Key decentralization properties:
- **Fair launch**: No premine or insider allocation
- **CPU mining**: VerusHash 2.3 keeps mining accessible to regular hardware
- **No smart contract admin**: Protocol features are not contracts with an owner; rule changes need a network-wide upgrade
- **No dev tax**: Community-funded development
- **Hybrid consensus**: Both miners and stakers secure the network

---

## What is VRSC used for?

**VRSC is the native currency of Verus, used for transaction fees, VerusID registration, staking, mining rewards, and as reserve backing for basket currencies.**

Specific uses:
- **Transaction fees**: 0.0001 VRSC per transaction
- **VerusID registration**: ~100 VRSC for a root identity (~80 with referral)
- **SubID registration**: Set by the namespace owner (0.01 in one mainnet namespace, as of December 2026)
- **Staking**: Earn block rewards by staking mature coins (150 confirmations) held in your wallet
- **Mining rewards**: Earned by mining blocks with CPU
- **Currency reserves**: Used as reserve backing in basket currencies
- **Marketplace**: Buy and sell currencies, tokens, and identities

---

## How do I get started with Verus?

**Download the software, sync the blockchain, and create a wallet address. The whole process takes roughly 30 minutes (mostly waiting for sync; approximate, as of December 2026, and it depends on your hardware and network).**

1. [Install Verus](/getting-started/installation/) — Download Verus Desktop (GUI) or CLI
2. [First Steps](/getting-started/first-steps/) — Start the daemon and sync
3. [Wallet Setup](/getting-started/wallet-setup/) — Create addresses and receive VRSC
4. [Key Concepts](/introduction/key-concepts/) — Understand VerusID, currencies, mining, staking, privacy

For AI agents: [Agent Bootstrap Guide](/for-agents/agent-bootstrap/)
