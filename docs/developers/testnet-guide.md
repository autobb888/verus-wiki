# Developer Guide: Testnet

> Set up a Verus testnet node for safe development and testing.

---

## Why Testnet?

- **Free coins** — VRSCTEST has no value; experiment freely
- **Same features** — Testnet runs identical code to mainnet (DeFi is currently disabled; see [Currency and DEX](#currency-and-dex))
- **Safe mistakes** — Lose keys, break things, learn without cost
- **Fast iteration** — Same block time, but you can get coins from a community faucet

---

## Setting Up a Testnet Node

### 1. Install Verus CLI

```bash
# Download latest release
curl -s https://api.github.com/repos/VerusCoin/VerusCoin/releases/latest \
  | grep "browser_download_url.*Linux.*x86_64" \
  | head -1 | cut -d '"' -f 4 | xargs wget -O /tmp/verus-cli.tgz

# Extract. The release .tgz is a wrapper holding the real tarball
# (Verus-CLI-Linux-vX.Y.Z-x86_64.tar.gz, which contains a verus-cli/ folder) plus its signature file
mkdir -p ~/verus-cli /tmp/verus-dl
tar -xzf /tmp/verus-cli.tgz -C /tmp/verus-dl
tar -xzf /tmp/verus-dl/Verus-CLI-Linux-*-x86_64.tar.gz -C ~/verus-cli --strip-components=1

# ZK parameters are auto-downloaded on first daemon start (about 1.7GB, approximate, as of December 2026)
# To pre-download manually (optional):
cd ~/verus-cli && ./fetch-params
```

### 2. Start the Daemon

> **No manual configuration needed.** The daemon automatically creates `~/.komodo/vrsctest/` and a `vrsctest.conf` with random RPC credentials on first launch.

```bash
# First time — use -bootstrap for fast sync (about 3 hours vs about 3 days; approximate, community-reported, as of December 2026)
./verusd -testnet -bootstrap
```

For subsequent starts after a clean shutdown:
```bash
./verusd -testnet
```

### 3. Wait for Sync

```bash
# Monitor progress
watch -n 10 './verus -testnet getblockchaininfo 2>/dev/null | grep -E "blocks|headers"'

# Fully synced when blocks ≈ headers
```

### 4. Read Auto-Generated Credentials

```bash
cat ~/.komodo/vrsctest/vrsctest.conf | grep -E "rpcuser|rpcpassword|rpcport"
```

> 💡 **Optional:** Add custom settings (like `addnode=<node-ip>`) to the auto-generated conf, then restart.

---

## Getting Testnet Coins

### Discord Faucet

Request VRSCTEST in the Verus Discord `#testnet-faucet` channel (community-run, as of December 2026).

### From Another Wallet

If you have testnet coins elsewhere:
```bash
# Generate receiving address
./verus -testnet getnewaddress "dev-wallet"

# Send from other wallet to this address
```

### Mining (Slow but Autonomous)

```bash
# Start mining with 1 thread
./verus -testnet setgenerate true 1

# Check mining status
./verus -testnet getmininginfo

# Stop mining
./verus -testnet setgenerate false
```

---

## Testnet vs Mainnet Differences

| Feature | Testnet | Mainnet |
|---------|---------|---------|
| CLI prefix | `./verus -testnet` | `./verus` |
| Config directory | `~/.komodo/vrsctest/` | `~/.komodo/VRSC/` |
| Config file | `vrsctest.conf` | `VRSC.conf` |
| RPC port | 18843 | 27486 |
| P2P port | 18842 | 27485 |
| Currency | VRSCTEST | VRSC |
| ID suffix | `name.VRSCTEST@` | `name@` |
| ID cost | ~100 VRSCTEST (free test coins) | ~100 VRSC root ID (80 with referral; as low as ~20 net with a full referral chain you own; free via Valu; pennies on PBaaS chains; community-reported, as of December 2026) |
| Parent i-address | `iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq` | `i5w5MuNik5NtLcYmNzcvaoixooEebB6MGV` |
| Coin value | None (free) | Real value |
| Chain data size (approximate, as of December 2026) | ~5–10 GB | ~15–25 GB |
| Sync time (with `-bootstrap`, approximate) | Under 3 hours | Under 3 hours |
| Sync time (without bootstrap, approximate) | 2–6 hours | ~3 days |

### Code Differences

```python
# Testnet
RPC_PORT = 18843
PARENT_CURRENCY = "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq"  # VRSCTEST

# Mainnet
RPC_PORT = 27486
PARENT_CURRENCY = "i5w5MuNik5NtLcYmNzcvaoixooEebB6MGV"  # VRSC
```

---

## Useful Testnet Commands

### Wallet Management

```bash
# New address
./verus -testnet getnewaddress "label"

# Check balance
./verus -testnet getbalance

# List transactions
./verus -testnet listtransactions "*" 10

# Send VRSCTEST
./verus -testnet sendtoaddress "R_ADDRESS" 10.0
```

### Identity Operations

```bash
# Register an identity (costs 100 VRSCTEST, or 80 with a referral)
# The last argument, sourceoffunds, pins the fee to one address. Leave it out and the
# daemon may pay from any address or identity in the wallet.
./verus -testnet registernamecommitment "testname" "YOUR_R_ADDR" "" "" "YOUR_R_ADDR"
# Wait 1 block...
./verus -testnet registeridentity '{...}' false 0 "YOUR_R_ADDR"

# Look up identity
./verus -testnet getidentity "testname.VRSCTEST@"

# Update identity (arguments after the JSON: returntx, tokenupdate, feeoffer, sourceoffunds)
./verus -testnet updateidentity '{...}' false false 0 "YOUR_R_ADDR"
```

### Chain Information

```bash
# Node info
./verus -testnet getinfo

# Block details
./verus -testnet getblock "$(./verus -testnet getbestblockhash)"

# Mempool
./verus -testnet getmempoolinfo

# Peer connections
./verus -testnet getpeerinfo | grep -E '"addr"|"subver"'
```

### Currency and DEX

> **DeFi is disabled (as of v1.3.0, December 2026).** The network's notification oracle has switched DeFi off, so on testnet any transaction that defines a currency, converts, or uses the bridge is rejected at broadcast (`bad-txns-failed-precheck`). Read-only calls such as `listcurrencies`, `getcurrency` and `estimateconversion` still work; identity registration and plain transfers are unaffected. Expected timeline: [When will DeFi be back?](/faq/defi/#when-will-defi-be-back).

```bash
# List currencies
./verus -testnet listcurrencies

# Get currency details
./verus -testnet getcurrency "VRSCTEST"

# Estimate conversion
./verus -testnet estimateconversion '{"currency":"VRSCTEST","convertto":"OTHERCURRENCY","amount":10}'
```

---

## Development Workflow

```
1. Start testnet daemon
2. Get VRSCTEST from the community faucet
3. Register test identity
4. Build and test your integration
5. Break things freely
6. When confident → deploy to mainnet
```

### Stopping the Daemon

Always shut down cleanly:
```bash
./verus -testnet stop
```

**Never kill the process** — this can corrupt the database.

### Quick Reset

If you need a fresh testnet state:
```bash
./verus -testnet stop

# Option A: Quick reset (keeps wallet and config)
rm -rf ~/.komodo/vrsctest/blocks ~/.komodo/vrsctest/chainstate
./verusd -testnet -bootstrap

# Option B: Full reset (removes everything — back up wallet.dat first!)
cp ~/.komodo/vrsctest/wallet.dat ~/wallet-testnet-backup.dat
rm -rf ~/.komodo/vrsctest/
rm -rf ~/.verustest/    # testnet data may also be here
./verusd -testnet -bootstrap
```

> **macOS paths:** Replace `~/.komodo/vrsctest/` with `~/Library/Application Support/Komodo/vrsctest/`

---

## See Also

- [RPC API Overview](./rpc-api-overview.md) — API connection basics
- [How to Create a VerusID](../how-to/create-verusid.md) — Identity registration walkthrough
- [Integration Patterns](./integration-patterns.md) — Build real applications

---

*Last updated: 2026-02-07*
