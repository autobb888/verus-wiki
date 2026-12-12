# Troubleshooting: Sync Issues

> Diagnosing and fixing blockchain synchronization problems.

---

## Stuck on a Specific Block

**Symptom:** `getblockchaininfo` shows `blocks` stuck at a number while `headers` is higher, or blocks stop advancing. (`getinfo` has `blocks` and `longestchain`, but no `headers` field.)

**Cause:** Could be a network issue, corrupted block data, or being on a fork.

**Solution:**

```bash
# Check current state
./verus getblockchaininfo | grep -E '"blocks"|"headers"'
./verus getinfo | grep '"connections"'

# If blocks < headers, daemon is still syncing — be patient
# If blocks == headers and not advancing:

# 1. Check peer count
./verus getpeerinfo | grep -c '"addr"'
# If 0 peers, see "Peer Connection Problems" below

# 2. Check for chain forks
./verus getchaintips
```

`getchaintips` always lists old, abandoned branches (`valid-fork`, `headers-only`) next to the `active` tip, so their presence is normal and does not by itself mean you are on a stale chain. Compare the `active` tip's height and hash with another node or an explorer. See "Fork Detection" below.

---

## Fork Detection and Recovery

**Symptom:** Your node disagrees with the network about recent blocks. Transactions seem to disappear or reappear.

**Diagnose:**

```bash
./verus getchaintips
```

Output shows all known chain tips:
```json
[
  {
    "height": 3500000,
    "hash": "000000...",
    "branchlen": 0,
    "status": "active"          ← Your current chain
  },
  {
    "height": 3499998,
    "hash": "000000...",
    "branchlen": 3,
    "status": "valid-fork"      ← Alternative chain exists
  }
]
```

**Status meanings:**
| Status | Meaning |
|--------|---------|
| `active` | Your current best chain |
| `valid-fork` | Fully validated branch that is not part of the active chain |
| `valid-headers` | All blocks are available, but they were never fully validated |
| `headers-only` | Not all blocks for this branch are available, but the headers are valid |
| `invalid` | Branch contains at least one invalid block |

**If you suspect you're on the wrong fork:**

**Method 1: Invalidate the bad block (faster)**

```bash
# Invalidate the block where the fork started
./verus invalidateblock "HASH_OF_BAD_BLOCK"

# The node disconnects that block and switches to the best valid chain it already knows of
# If needed, reconsider a block later:
./verus reconsiderblock "BLOCK_HASH"
```

**Method 2: Full reindex (slower, use as last resort)**

```bash
# Stop daemon properly
./verus stop

# Restart with reindex
./verusd -reindex
```

⚠️ Reindexing replays the entire blockchain and can take many hours. Try `invalidateblock` first. **Always stop with `verus stop`** — never kill the process, as this can corrupt the database.

---

## Bootstrap for Fast Sync

**When to use:** Fresh install, or data is corrupted and reindex would take too long.

**What it is:** The `-bootstrap` flag tells `verusd` to delete the existing chain data (`blocks`, `chainstate` and some other state files, including `peers.dat`), then download and extract a blockchain snapshot and sync from there instead of from block 0. (Official docs also reference a separate `fetch-bootstrap` script in the CLI package — both methods achieve the same result.)

**Steps:**

```bash
# 1. Stop daemon (if running)
./verus stop          # mainnet
./verus -testnet stop # testnet

# 2. Start with -bootstrap
./verusd -bootstrap          # mainnet
./verusd -testnet -bootstrap # testnet
```

That's it — the daemon handles the download and extraction automatically. First-time sync with `-bootstrap` takes **under 3 hours** (vs ~3 days without it); times are community-reported and approximate, as of December 2026.

### Later Starts

If you shut down the daemon cleanly with `verus stop`, start it again with no extra flag:

```bash
./verusd          # mainnet
./verusd -testnet # testnet
```

Only use `-bootstrap` for first-time sync or after data corruption.

> **`-fastload` is gone as of v1.3.0-1 (December 2026).** Earlier versions had a `-fastload` start flag that loaded faster at the cost of up to 4 GB more RAM. v1.3.0-1 removed it: the flag is no longer in `verusd -help`, and a daemon started with it runs as if it were not there. Remove it from scripts and service files when you upgrade.

---

## When to Reindex

**Use `-reindex` when:**
- Chain data is corrupted (daemon crashes on startup)
- You've added `txindex=1` or `idindex=1` after initial sync
- You suspect you're on a wrong fork
- Bootstrap isn't available

```bash
./verus stop
./verusd -daemon -reindex    # mainnet
./verusd -testnet -daemon -reindex  # testnet
```

**Expected time** (community-reported and approximate, as of December 2026; it depends on hardware):
| Network | Approximate Reindex Time |
|---------|-------------------------|
| Testnet | 2–6 hours |
| Mainnet | 12–48 hours |

Monitor progress:
```bash
./verus getblockchaininfo | grep -E '"blocks"|"headers"'
```

---

## Peer Connection Problems

**Symptom:** `getpeerinfo` returns empty array or very few peers. Chain not syncing.

**Diagnose:**

```bash
# Check peer count
./verus getpeerinfo | grep -c '"addr"'

# Check the connection count
./verus getinfo | grep '"connections"'
```

**Solutions:**

### No Peers at All

```bash
# 1. Check your config has no restrictive settings
cat ~/.komodo/VRSC/VRSC.conf | grep -E "connect=|maxconnections="

# 2. Add known nodes to VRSC.conf (this address is only an example of a community-listed node and may be offline)
echo "addnode=195.248.234.41" >> ~/.komodo/VRSC/VRSC.conf

# 3. Or add at runtime
./verus addnode "seed_node_ip:27485" "add"

# 4. Remove stale peer cache and restart
rm ~/.komodo/VRSC/peers.dat
./verus stop && ./verusd -daemon

# 5. Check firewall
# Default p2p ports: mainnet=27485, testnet=18842
sudo ufw allow 27485    # if using ufw
```

> 💡 **Tip:** The Verus Discord has a `/peerinfo` command that can provide current node addresses (community-reported, as of December 2026).

### Few Peers / Slow Sync

The default is `maxconnections=384`, so raising the limit does not normally help. Check that your config does not set a lower one (see step 1 above), then restart:

```bash
./verus stop && ./verusd -daemon
```

### Peers Connected but Not Syncing

```bash
# Check if peers are on same chain version
./verus getpeerinfo | grep -E '"subver"|"synced_headers"'

# Disconnect bad peers
./verus disconnectnode "bad_peer_ip:port"
```

---

## Daemon Won't Start

**Symptom:** `verusd` exits immediately or crashes on startup.

**Diagnose:**

```bash
# Check the debug log
tail -100 ~/.komodo/VRSC/debug.log       # mainnet
tail -100 ~/.komodo/vrsctest/debug.log    # testnet
```

**Common causes:**

| Log Message | Cause | Fix |
|-------------|-------|-----|
| "Cannot obtain a lock on data directory" | Another instance running | Stop the other instance |
| "Corrupted block database detected" | Bad chain data | Reindex: `./verusd -daemon -reindex` |
| "Error: Disk space is low!" | Disk full | Free up space (mainnet block files alone are about 25 GB, with chainstate and other data on top) |
| "Error loading block database" | Interrupted shutdown | Reindex |
| "Cannot find the Zcash network parameters in the following directory" | Missing ZK params | The daemon tries to download missing parameters itself at start-up; this message means they are still missing (for example the download failed). Run `./fetch-params`, then restart `verusd` |

---

## Checking Sync Progress

```bash
# Quick check
./verus getblockchaininfo | grep -E '"blocks"|"headers"'
./verus getinfo | grep '"connections"'

# Detailed sync status
./verus getblockchaininfo | grep -E '"blocks"|"headers"|"verificationprogress"'

# verificationprogress: 0.0 to 1.0 (1.0 = fully synced)
```

**Monitoring loop (run in terminal):**
```bash
while true; do
  echo "$(date): $(./verus getblockchaininfo 2>/dev/null | grep -E '"blocks"|"headers"' | tr -d ' \n')"
  sleep 60
done
```

---

## See Also

- [Common Errors](./common-errors.md) — General error reference
- [Transaction Problems](./transaction-problems.md) — Transaction-specific issues

---

*Last updated: 2026-02-07*
