# How To: Stake VRSC

> Earn block rewards by staking your VRSC coins — no special hardware needed.

**Estimated time:** 5 minutes to enable (first reward may take hours/days)  
**Cost:** None (you keep your coins)  
**Difficulty:** Beginner

## Prerequisites

- Verus CLI installed and daemon fully synced
- VRSC (or VRSCTEST) in your wallet
- Coins must be **mature** (150+ confirmations, ~2.5 hours on mainnet)

## How Staking Works

Verus uses a hybrid PoW/PoS consensus. When you stake:
- Your wallet automatically creates stake transactions using your mature UTXOs
- Larger UTXOs = higher chance of being selected to stake a block (the chance for each UTXO grows in proportion to its value)
- There is no minimum balance requirement (technically 0.00000001 VRSC)
- You earn the full block reward when you successfully stake
- Your coins stay in your wallet: the stake transaction pays them back to the same address

## Steps

### 1. Check Your Balance

```bash
./verus -testnet getbalance
```

Ensure you have coins available. For meaningful staking, more is better.

### 2. Verify Coins Are Mature

Coins need 150+ confirmations before they're eligible for staking:

```bash
./verus -testnet listunspent 150
```

This shows only UTXOs with 150+ confirmations. If empty, your coins aren't mature yet — wait.

### 3. Enable Staking

```bash
./verus -testnet setgenerate true 0
```

The `0` turns staking on without setting any mining threads. It does not reset a thread count set earlier (for example by `setgenerate true 4` or `-genproclimit`): to go back to staking only, run `setgenerate false` first and then `setgenerate true 0`. A bare `setgenerate true` also turns staking on and reuses the stored thread count, which is 0 on a daemon started without `-gen` or `-genproclimit`.

**Expected output:** (none — silence means success)

### 4. Verify Staking Is Active

```bash
./verus -testnet getmininginfo
```

**Expected output** (real output from a VRSCTEST v1.3.0 daemon *before* staking is turned on; after `setgenerate true 0` the fields `generate` and `staking` read `true` while `genproclimit` and `numthreads` stay `0`):
```json
{
  "blocks": 1356307,
  "currentblocksize": 1119,
  "currentblocktx": 1,
  "averageblockfees": 0.16923204,
  "difficulty": 13939287.53818553,
  "stakingsupply": 6075356.66385358,
  "errors": "",
  "genproclimit": 0,
  "localhashps": 0,
  "networkhashps": 4624848,
  "pooledtx": 1,
  "testnet": true,
  "chain": "main",
  "generate": false,
  "staking": false,
  "numthreads": 0,
  "mergemining": 0
}
```

**Key fields to check:**
- `"generate": true` — generation is enabled
- `"staking": true` — staking is active
- `"numthreads": 0` — not mining (staking only)

### 5. Monitor for Rewards

Check your balance periodically:

```bash
./verus -testnet getbalance
```

Or check recent transactions:

```bash
./verus -testnet listtransactions "*" 10
```

Staking activity appears as `"category": "stake"` (the stake transaction) or `"mint"` (coinbase outputs of proof-of-stake blocks). `"generate"` is the category for mined (proof-of-work) blocks.

### 6. Stop Staking (When Needed)

```bash
./verus -testnet setgenerate false
```

This stops **both** mining and staking.

## How Long Until My First Stake?

It depends on your balance relative to the total staking supply:

| Your Balance | Network Staking Supply | Approx. Time Between Stakes |
|-------------|----------------------|---------------------------|
| 1,000 VRSC | 15,000,000 VRSC | ~21 days |
| 10,000 VRSC | 15,000,000 VRSC | ~2 days |
| 100,000 VRSC | 15,000,000 VRSC | ~5 hours |
| 1,000,000 VRSC | 15,000,000 VRSC | ~30 minutes |

**Formula:** `(Staking Supply ÷ Your Balance) ÷ 720 = days between stakes` (720 = avg PoS blocks per day at a 50/50 split). The table uses a staking supply of about 15 million, which is roughly what `getmininginfo` (`stakingsupply`) showed on VRSC mainnet in December 2026 (it is an estimate and varied between about 13 and 15 million from call to call); read the current value from your own node. These are rough estimates — staking is probabilistic.

## Auto-Start Staking on Boot

Add to your Verus config file (`~/.komodo/VRSC/VRSC.conf` or `~/.komodo/vrsctest/vrsctest.conf`):

```ini
mint=1
```

This enables staking every time the daemon starts. Do not add `gen=1` unless you also want to mine: with `gen=1` and no `genproclimit`, the daemon mines with all CPU cores. (`gen=1` with `genproclimit=0` does not start staking; only `mint=1` or a `setgenerate` call does.)

## Pool Staking

You can also stake through **non-custodial staking pools** using VerusID. This lets you combine staking power with other users without giving up control of your coins:

- **Non-custodial (VerusID-based)**: Your coins remain in your wallet, but your VerusID delegates staking power to a pool. You do not transfer custody of your coins.
- **Custodial**: You send coins to a pool operator (requires trust).

Check the Verus Discord for current staking pools (e.g., Synergy Pool; community-reported, as of December 2026).

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|---------|
| `"staking": false` | Staking is not switched on (`staking` only reflects the setting, not whether you have mature coins) | Run `setgenerate true 0` or start with `mint=1`; separately check `listunspent 150` for mature coins |
| `"generate": false` | Staking not enabled | Run `setgenerate true 0` |
| No rewards after days | Balance too small relative to network | Normal — increase balance or be patient |
| `"stakingsupply": 0` | The estimate uses the last 100 blocks: it is 0 when the chain height is 200 or less (for example early in sync) or none of those blocks is proof-of-stake | Wait for full sync (`getinfo` — blocks should match headers) |
| Wallet is encrypted | Locked wallet can't stake | Unlock: `walletpassphrase "YOUR_PASSPHRASE" 99999999` (passphrase and timeout in seconds; the command takes exactly these two arguments, there is no "staking only" flag) |

## What Could Go Wrong

- **Your coins stay yours** — staking pays them back to the same address instead of spending them elsewhere. If staking fails, your coins remain untouched.
- **Orphaned stakes** — occasionally a stake gets orphaned (another block wins). The reward disappears but your coins are safe.
- **Daemon must stay running** — if the daemon stops, staking stops. Use `screen` or systemd for persistence.

---

*Last updated: 2026-12-11 (checked against Verus v1.3.0; `setgenerate` and the config options were verified from source and help only, not run).*
