# Troubleshooting: Transaction Problems

> Fixing stuck, missing, or failed transactions on Verus.

---

## Transaction Not Confirming

**Symptom:** Transaction shows in wallet but `confirmations` stays at 0.

**Diagnose:**
```bash
./verus gettransaction "TXID"
# Check "confirmations" field
```

**Causes and solutions:**

| Cause | Solution |
|-------|---------|
| Low fee | Wait — blocks arrive about every 60 seconds and the default fee is small (`paytxfee` 0.0001); a normal transaction is usually mined within a few blocks |
| Node not synced | Check `getblockchaininfo` — if `blocks < headers`, wait for sync |
| Network congestion (rare) | Wait a few more blocks |
| Transaction invalid | Read the error returned when it was sent (for example `bad-txns-inputs-spent` from `sendrawtransaction`) |

If a transaction is stuck for more than 10 blocks:
```bash
# Check mempool
./verus getmempoolinfo
./verus getrawmempool

# Check if your tx is in the mempool
./verus getrawmempool | grep "YOUR_TXID"
```

If not in the mempool, the transaction may have been rejected. Check `debug.log` for details.

---

## Double-Spend Errors

**Symptom:** `"error": "bad-txns-inputs-spent"` or similar when sending.

**Cause:** You're trying to spend UTXOs that were already spent in another transaction (possibly unconfirmed).

**Solution:**
```bash
# List unspent outputs
./verus listunspent

# If you see conflicting transactions
./verus listtransactions "*" 20

# Wait for pending transactions to confirm before sending more
```

If you intentionally need to replace a transaction (rare on Verus):
```bash
# No Replace-By-Fee (RBF) support was found in the v1.3.0 source
# Wait for the original to confirm or be dropped from mempool
```

---

## Unconfirmed Balance Stuck

**Symptom:** `getbalance` shows less than expected, `getunconfirmedbalance` shows a non-zero amount that won't clear.

**Diagnose:**
```bash
./verus getbalance
./verus getunconfirmedbalance
./verus getwalletinfo
```

**Solutions:**

### Wait for Confirmations
Most commonly, you just need to wait for mining:
```bash
# Check latest transactions
./verus listtransactions "*" 5
# Look at "confirmations" for recent entries
```

### Stuck Unconfirmed Transaction
If a transaction has been unconfirmed for a long time (50+ blocks):

```bash
# Restart the daemon: at start-up the wallet puts its unconfirmed transactions back into the mempool
./verus stop
./verusd -daemon -rescan

# Or rescan the chain with the RPC (this finds transactions already in blocks;
# it does not re-submit unconfirmed ones)
./verus rescanfromheight
```

### Orphaned Transaction
If the transaction was in a block that got orphaned (chain reorganization):
```bash
# The node puts the orphaned block's transactions back into the mempool
# If not, rescan:
./verus rescanfromheight
```

---

## Missing Transactions After Rescan

**Symptom:** After a rescan or wallet restore, some transactions are missing from history.

**Cause:** The wallet may not have all addresses indexed, especially if:
- You imported keys after initial sync
- You're using a restored `wallet.dat` from backup
- Change addresses aren't all accounted for

**Solution:**
```bash
# Full rescan from block 0
./verus rescanfromheight 0

# If you imported a key, make sure to rescan from before the first tx
./verus importprivkey "YOUR_KEY" "" true
# The 'true' parameter triggers a rescan

# For z-addresses
./verus z_importkey "YOUR_SPENDING_KEY" "yes"
# "yes" triggers rescan
```

Check that your addresses are in the wallet:
```bash
./verus getaddressesbyaccount ""
./verus z_listaddresses
```

---

## z_sendmany Operation Failures

**Symptom:** `z_sendmany` returns an operation ID, but `z_getoperationstatus` shows failure.

**Diagnose:**
```bash
# Get operation status
./verus z_getoperationstatus '["opid-xxxxx-xxxx-xxxx"]'
```

**Common failures:**

### "Insufficient transparent funds"
```json
{"id": "opid-...", "status": "failed", "error": {"code": -6, "message": "Insufficient transparent funds, have <amount>, need <amount>"}}
```

**Fix:** Check transparent balance:
```bash
./verus z_gettotalbalance
# Compare "transparent" vs "private" balances
```

### "Insufficient shielded funds, have X, need Y"
**Fix:** Check shielded balance:
```bash
./verus z_getbalance "zs1..."
```

### "Could not find enough UTXOs without shielding requirements to spend"
**Cause:** On VRSC and VRSCTEST, coinbase (mining) rewards are protected: they can only be sent to a single z-address recipient. The message continues "Protected coinbase UTXOs can only be sent to a single zaddr recipient." when the send has several recipients. Coinbase outputs also need 100 confirmations before they can be spent.

**Fix:** Shield the rewards first (for example with `z_shieldcoinbase`), or send them to one z-address.
```bash
# Check which outputs are coinbase and how mature they are
./verus listunspent 0 | grep -E '"confirmations"|"generated"'
```

### "Too many outputs, size of raw transaction would be larger than limit of N bytes"
**Cause:** The transaction would exceed the maximum transaction size. `z_sendmany` returns this error immediately instead of through the operation status.

**Fix:** Split into multiple operations with fewer recipients.

### Operation Stuck in "executing"
```bash
# Check all operations
./verus z_getoperationstatus

# If stuck for more than a few minutes, the proving may be slow
# z-transactions require zero-knowledge proof generation which takes time
# Wait several minutes before assuming failure (approximate; it depends on hardware)

# View completed/failed operations
./verus z_getoperationresult
# This returns AND removes completed operations from the list
```

---

## sendcurrency Failures

**Symptom:** [sendcurrency](../command-reference/multichain.md#sendcurrency) returns an error.

**Common errors:**

### "If source currency is specified, it must be valid."
`sendcurrency` returns this when the `currency` of an output cannot be resolved. `getcurrency` answers `Invalid currency or currency not found` for the same name.
```bash
# Verify the currency name/ID
./verus getcurrency "CURRENCY_NAME"
```

### "Insufficient transparent funds, have X, need Y"
**Cause:** Wallet has no spendable outputs for this currency. `sendcurrency` returns an operation id, and this error is reported by `z_getoperationstatus`.
```bash
./verus getbalance
./verus listunspent
```

### "Amount out of range"
**Cause:** The amount is negative or larger than the maximum possible supply. A balance that is too low gives an "Insufficient ... funds" error instead.

---

## Verifying a Transaction On-Chain

```bash
# By transaction ID
./verus gettransaction "TXID"

# Raw transaction details
./verus getrawtransaction "TXID" 1

# Check the block it's in
./verus gettransaction "TXID" | grep '"blockhash"'
./verus getblock "BLOCKHASH"
```

---

## See Also

- [Common Errors](./common-errors.md) — General error reference
- [Sync Issues](./sync-issues.md) — Chain sync problems
- [Identity Issues](./identity-issues.md) — Identity-specific transaction failures

---

*Last updated: 2026-02-07*
