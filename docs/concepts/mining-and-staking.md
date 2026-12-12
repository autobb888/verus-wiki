# Mining and Staking on Verus

> How Verus secures its network with a 50/50 hybrid of Proof of Work and Proof of Stake

---

## The Hybrid Consensus Model

Verus uses a **50/50 hybrid** of Proof of Work (PoW) and Proof of Stake (PoS). This means that roughly half of all blocks are found by miners (using computational power) and half by stakers (using coin holdings).

```
Block N   [PoW] ← Miner solves hash puzzle
Block N+1 [PoS] ← Staker selected by UTXO size
Block N+2 [PoW] ← Miner solves hash puzzle
Block N+3 [PoS] ← Staker selected by UTXO size
  ...
```

The alternation isn't strictly every-other-block, but over time the ratio balances to approximately 50/50. The protocol enforces this by adjusting difficulty independently for PoW and PoS.

### Why Hybrid?

Each consensus mechanism has weaknesses. Combining them provides stronger security:

| Attack | PoW Only | PoS Only | Verus Hybrid |
|---|---|---|---|
| 51% hashrate attack | Vulnerable | N/A | Need hashrate AND stake |
| Nothing-at-stake | N/A | Vulnerable | PoW blocks anchor the chain |
| Centralization via ASICs | High risk | N/A | VerusHash equalizes FPGAs, no ASICs exist |
| Wealth concentration | N/A | Rich get richer | Mining provides alternative path |

To attack Verus, you'd need to control both significant hashrate *and* significant coin holdings simultaneously — a much harder proposition than attacking either mechanism alone.

---

## Proof of Work: VerusHash 2.3

### What Is VerusHash?

VerusHash is Verus's custom mining algorithm, designed with a specific goal: **keep mining accessible to everyday CPUs**. The current version is **VerusHash 2.3** (block solution version 9), active since **2026-12-04 19:00 UTC** (activation is by time, not by block height). It replaced VerusHash 2.2 because a fast path through 2.2 was being exploited by staging proof-of-work operations. Miners and pools must run software that supports 2.3.

Most crypto mining algorithms eventually get dominated by specialized hardware:
- **SHA-256** (Bitcoin) → ASICs dominate, home mining is dead
- **Ethash** (old Ethereum) → GPUs dominated
- **RandomX** (Monero) → CPU-friendly but still FPGA-vulnerable

VerusHash uses a combination of techniques — including AES and AVX instructions — that map well to modern CPU architectures. FPGAs **can** mine Verus but are intentionally equalized to roughly ~2x CPU cost-performance, preventing them from dominating. No ASICs exist for VerusHash. GPUs can also mine (ccminer has had a Verus GPU branch) but generally perform worse than modern CPUs. CPUs remain the primary and most cost-effective mining hardware. (The hardware comparisons in this paragraph are community-reported, as of December 2026.)

**The result:** As of v1.3.0, CPU mining remains competitive on Verus. A modern desktop CPU can meaningfully participate in mining, which supports decentralization.

### Mining in Practice

To start mining:

```bash
# Enable mining with 4 CPU threads
verus setgenerate true 4

# Check mining status
verus getmininginfo
```

The [getmininginfo](../command-reference/mining.md#getmininginfo) command shows key metrics:

- **localhashps** — Your local hash rate
- **networkhashps** — Estimated total network hash rate
- **difficulty** — Current PoW difficulty
- **generate** — Whether mining is active
- **numthreads** — How many CPU threads are mining

### Mining Pools vs. Solo Mining

**Solo mining** means your node finds blocks independently. You get the full block reward when you find a block, but blocks may be infrequent depending on your hashrate relative to the network.

**Pool mining** means you contribute hashrate to a pool that combines many miners' power. Rewards are split proportionally. More consistent payouts, but you pay a pool fee (roughly 0.1–5% depending on the pool, community-reported as of December 2026).

For most miners, pools provide more predictable income. Solo mining is viable mainly for those with significant hashrate.

---

## Proof of Stake: Staking

### How Staking Works

Staking on Verus works differently from delegated PoS systems (like Ethereum). There's no minimum stake, no validators to delegate to, and no slashing.

Here's the process:

1. You hold VRSC in your wallet
2. You enable staking (`verus setgenerate true 0` turns staking on; on a daemon started without `-gen` or `-genproclimit` it mines with no threads, so it is staking only), or start the daemon with `-mint` (`mint=1` in the config file)
3. Your wallet must remain **unlocked** and **online** (`walletpassphrase "passphrase" <seconds>`, the wallet relocks after that many seconds; there is no "staking only" unlock option)
4. The protocol selects stakers based on **UTXO size** — larger UTXOs have a higher probability of being selected to stake a block
5. When selected, your wallet automatically creates a PoS block and earns the block reward

```
Staking Selection (simplified):

  Larger UTXO → Higher probability of being selected
  
  After staking, the stake is paid back as a new output,
  which needs 150 confirmations before it can stake again
```

### Staking Requirements

| Requirement | Details |
|---|---|
| Minimum amount | Effectively none (minimum 0.00000001 VRSC) |
| Coin maturity | UTXOs must have 150 confirmations (~2.5 hours) |
| Wallet state | Must be unlocked |
| Node state | Must be running and synced to the network |
| Network | Must be connected to peers |

### Staking Tips

- **Keep your wallet running 24/7** for maximum staking opportunity
- **Larger UTXOs stake more often**; after staking, the new output needs 150 confirmations again before it can stake
- **Split large holdings** into multiple UTXOs for more consistent staking (though this has diminishing returns)
- Use `verus setgenerate true 0` to stake without mining (saves CPU)

---

## Block Rewards and Halving

### Reward Schedule

Verus follows a halving schedule similar to Bitcoin, but with its own parameters:

| Period | Block Range | Block Reward | Notes |
|---|---|---|---|
| 1 | 1 – 10,080 | Rising linearly from ~0.1 to ~384 VRSC | Launch phase (~485K VRSC, timelocked) |
| 2 | 10,080 – 53,280 | 384 VRSC | Timelocked |
| 3 | 53,280 – 96,480 | 192 VRSC | Timelocked |
| 4 | 96,480 – 139,680 | 96 VRSC | |
| 5 | 139,680 – 182,880 | 48 VRSC | |
| 6 | 182,880 – 1,278,000 | 24 VRSC | |
| 7 | 1,278,000 – 2,329,920 | 12 VRSC | |
| 8 | 2,329,920 – 3,381,840 | 6 VRSC | |
| 9 | 3,381,840 – 4,433,760 | **3 VRSC** (current on mainnet) | |
| 10 | 4,433,760 – 5,485,680 | 1.5 VRSC | Next halving at block 4,433,760 (the mainnet tip was about 4,360,000 in December 2026, roughly 50 days away at 60 seconds per block) |

These periods are reward steps. The chain itself defines three emission **eras** (`getcurrency VRSC` shows them in `eras`): blocks 1 – 10,080 (ramp-up), 10,080 – 226,080 (384 VRSC, halving every 43,200 blocks) and from block 226,080 on (24 VRSC, halving every 1,051,920 blocks).

Since block 226,080 the halving interval is **1,051,920 blocks** (~2 years at ~60s average block time). On VRSCTEST the reward is also 3 per block (since block 1,051,924).

*(Source: [docs.verus.io — Economy](https://docs.verus.io/economy/))*

> **Tip:** Use `getblocksubsidy` to check the current block reward. Use `getcurrency VRSC` to see the halving interval in the `eras` field.

Each block reward is split between the miner/staker who found the block. Since blocks alternate between PoW and PoS, both miners and stakers earn comparable total rewards over time.

### Supply

The figure published by the Verus project for the maximum supply is **83,540,184 VRSC**. The halving schedule means emission decreases geometrically.

---

## Merged Mining

Verus supports **merged mining** — the ability to mine Verus and PBaaS chains simultaneously, with the same hashrate.

```
Your CPU Hashrate
       │
       ├──→ Verus (VRSC) blocks
       ├──→ PBaaS Chain A blocks
       └──→ PBaaS Chain B blocks
       
Same work, multiple rewards
```

When PBaaS chains are launched with PoW consensus, Verus miners can opt in to merged mining. The [getmininginfo](../command-reference/mining.md#getmininginfo) output includes `mergemining` (number of chains being merge-mined) and `mergeminedchains` (their names).

This is significant because:
- New chains get security from the existing Verus mining network from day one
- Miners earn additional rewards without additional hardware
- It strengthens the entire PBaaS ecosystem

---

## Staking Pools

While mining pools are straightforward (combine hashrate, split rewards), **staking pools** on Verus come in two forms:

### Non-Custodial (VerusID-based)

Your coins remain in your wallet. Using VerusID, you can delegate staking power to a pool without transferring custody. The pool combines staking power from multiple participants without holding anyone's coins.

Example: **Synergy Pool** uses this model (community-reported, as of December 2026).

### Custodial

A pool operator runs a 24/7 node and participants send coins to a shared wallet. Rewards are distributed proportionally. This requires trusting the operator with your coins.

**Recommendation:** Prefer non-custodial VerusID staking pools when available — you retain full control of your funds.

---

## Mining Distribution

The `setminingdistribution` command allows miners to automatically distribute their mining rewards to multiple destinations:

```bash
verus setminingdistribution '{"<R-address-1>":0.5, "<R-address-2>":0.3, "<R-address-3>":0.2}'
```

The argument is a JSON **object** of destination address to relative weight (the values are relative to each other, not percentages). Passing an array is silently ignored. Use `getminingdistribution` to read the current setting.

This is useful for:
- Automatically paying pool participants
- Splitting rewards between a hot wallet and cold storage
- Directing a percentage of mining income to a specific identity or project
- Tax management (separate mining income into different addresses)

---

## Practical Setup Guide

### Mining Only (CPU)

```bash
# Start mining with all available threads
verus setgenerate true -1

# Start mining with specific thread count
verus setgenerate true 4

# Stop mining
verus setgenerate false
```

### Staking Only

```bash
# If the wallet is encrypted, unlock it (passphrase, seconds)
verus walletpassphrase "your-passphrase" 99999999

# Enable staking (on a daemon started without -gen / -genproclimit this is staking only)
verus setgenerate true 0
```

Only the `-mint` start-up option (or `mint=1` in the config file) turns staking on at start-up. `gen=1` alone starts mining on all cores and does not stake.

### Mining + Staking

```bash
# If the wallet is encrypted, unlock it (passphrase, seconds)
verus walletpassphrase "your-passphrase" 99999999

# Mine with 4 threads (this alone does not turn staking on)
verus setgenerate true 4

# Turn staking on; the thread count set above is kept
verus setgenerate true 0
```

`setgenerate true N` with N above 0 only sets the mining thread count. `setgenerate true 0` turns staking on without resetting that count, and `setgenerate false` turns both off. Alternatively start the daemon with `-mint` together with `-gen` (and optionally `-genproclimit=N`).

### Check Status

```bash
# Full mining info
verus getmininginfo

# Quick generate status
verus getgenerate
```

---

## Key Takeaways

1. **50/50 hybrid** — Verus combines PoW and PoS for stronger security than either alone.
2. **CPU-friendly** — VerusHash 2.3 keeps mining accessible to regular computers.
3. **Low barrier to stake** — No minimum stake, no delegation, no slashing. Just hold coins and keep your wallet open.
4. **Merged mining** — Mine Verus and PBaaS chains simultaneously for additional rewards.
5. **Halving schedule** — Block rewards decrease over time, creating a deflationary emission curve.

---

## Related Commands

- [getmininginfo](../command-reference/mining.md#getmininginfo) — Check mining and staking status
- [setgenerate](../command-reference/generating.md#setgenerate) — Enable/disable mining and staking
- [getgenerate](../command-reference/generating.md#getgenerate) — Check generate status
- [getnetworksolps](../command-reference/mining.md#getnetworksolps) — Network hash rate details

---

*As of Verus v1.3.0, December 2026. VerusHash 2.3.*
