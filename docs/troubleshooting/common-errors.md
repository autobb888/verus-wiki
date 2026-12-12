# Troubleshooting: Common Errors

> Quick reference for Verus CLI error messages — what they mean and how to fix them.

---

## "Identity not found"

**When:** Calling [getidentity](../command-reference/identity.md#getidentity) after registering a new identity.

**Cause:** The registration transaction hasn't been mined yet, or the name is misspelled or was never registered. (Error code -5, message `Identity not found`.)

**Solution:**
```bash
# Wait for at least 1 confirmation, then retry
./verus getinfo | grep blocks
./verus getidentity "yourname@"
```

Also check the spelling. On testnet both `yourname@` and `yourname.VRSCTEST@` resolve to the same identity; `getidentity` reports the second form as `fullyqualifiedname`.

---

## "bad-txns-failed-precheck"

**When:** Broadcasting any transaction whose identity or currency rules fail the node's pre-check. `bad-txns-failed-precheck` is the generic reject reason for all of them, so it does not name the cause: the specific reason is written to `debug.log`. As of v1.3.0, December 2026, it is also what a currency launch, conversion or bridge transfer returns while DeFi is disabled on the network.

**Cause (SubID updates):** `updateidentity` finds the SubID by `name` plus `parent`. If the parent is missing or wrong, the call normally stops earlier with `identity, <name> (<i-address>), not found`. Give the parent's i-address in `parent`, or use the full name such as `mysubid.parentname`.

**Solution:**
```bash
# Include the parent field in your updateidentity call
./verus updateidentity '{
  "name": "mysubid",
  "parent": "iXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
  "primaryaddresses": ["YOUR_R_ADDRESS"],
  "minimumsignatures": 1
}'
```

Find your parent's i-address:
```bash
./verus getidentity "parentname@" | grep '"identityaddress"'
```

---

## "Invalid parent currency"

**When:** Calling [registernamecommitment](../command-reference/identity.md#registernamecommitment) with the fourth argument, `parentnameorid`.

**Cause:** The parent currency cannot be resolved: it is misspelled, does not exist on this chain, or ends in `@`. The argument accepts a friendly currency name (e.g., `VRSCTEST`) or the currency's i-address, so a name alone is not the problem.

**Solution:** Check that the currency exists, and pass its name without `@` or its i-address:

```bash
./verus registernamecommitment "name" "R_ADDR" "referral@" "VRSCTEST"
./verus registernamecommitment "name" "R_ADDR" "referral@" "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq"
```

Look up the i-address:
```bash
./verus getcurrency "VRSCTEST" | grep '"currencyid"'
```

---

## "Cannot obtain a lock on data directory ... Verus is probably already running."

**When:** Starting `verusd` (this is a start-up error, not an RPC error).

**Cause:** Another process already holds the lock on the data directory, usually another instance of `verusd` using the same directory. The `.lock` file itself is created empty on every start, so its presence is normal and deleting it does not release a lock held by a running process.

**Solution:**
```bash
# Check for running instances
ps aux | grep verusd

# If another instance exists, stop it
./verus stop

# Restart
./verusd -daemon
```

---

## "requires -idindex=1 when starting the daemon"

**When:** Calling `getidentitieswithaddress`, `getidentitieswithrevocation`, or `getidentitieswithrecovery`.

**Cause:** The daemon wasn't started with identity indexing enabled. These lookup commands require an index. The error is code -32602 with the message `getidentitieswithaddress requires -idindex=1 when starting the daemon` (the command name changes).

**Solution:** Add to your config file and restart:

```ini
# In VRSC.conf or vrsctest.conf
idindex=1
```

Then restart and let it reindex:
```bash
./verus stop
./verusd -daemon -reindex
```

⚠️ Reindexing can take hours. Only enable if you need these commands.

---

## "coinsupply" Daemon Lockup

**When:** Calling `coinsupply` on large chains.

**Cause:** `coinsupply` walks every block from height 1 up to the requested height (the current tip if none is given), loading blocks it has not cached yet and taking the main chain lock (`cs_main`) for each one. On a long chain such as mainnet this can leave the daemon unresponsive to other calls.

**Solution:**
- Avoid calling `coinsupply` in production loops
- If the daemon is locked up, wait — it may complete eventually
- If stuck, stop cleanly and restart: `./verus stop && ./verusd`
- Use `getblockchaininfo` for general chain stats instead (it does not report coin supply)

---

## "error: couldn't connect to server" / RPC Connection Refused

**When:** Any `./verus` CLI call.

**Cause:** The daemon (`verusd`) isn't running, or you're connecting to the wrong port.

**Solution:**
```bash
# Check if daemon is running
ps aux | grep verusd

# If not running, start it
./verusd          # mainnet (or -bootstrap if first time)
./verusd -testnet # testnet (or -bootstrap if first time)

# If running but still failing, check your config ports
cat ~/.komodo/VRSC/VRSC.conf | grep rpcport
# Default: mainnet=27486, testnet=18843

# Verify with curl
curl -s -u rpcuser:rpcpassword http://127.0.0.1:27486 \
  -d '{"method":"getinfo"}' -H "Content-Type: application/json"
```

Common port mismatches:
| Network | Default RPC Port |
|---------|-----------------|
| Mainnet | 27486 |
| Testnet | 18843 |

---

## "Insufficient funds"

**When:** Sending transactions, registering identities, or updating identities. Some commands add detail, for example `Insufficient funds for identity commitment registration` (`registernamecommitment`) and `Insufficient funds for identity registration` (`registeridentity`).

**Cause:** Your wallet doesn't have enough VRSC to cover the transaction amount plus fee.

**Solution:**
```bash
# Check balance
./verus getbalance

# Check specific address balances
./verus listaddressgroupings

# If balance shows but is unconfirmed
./verus getunconfirmedbalance
```

A root VerusID on mainnet costs ~100 VRSC (or 80 VRSC with a referral). Cheaper alternatives exist (community-reported, as of December 2026): free IDs from the Valu community program, cheap IDs on PBaaS chains (pennies), or subIDs under an existing namespace (fractions of a cent). Transaction fees are ~0.0001 VRSC. Make sure you have enough for both the operation and the fee.

**Which funds are used:** `registernamecommitment`, `registeridentity`, `updateidentity`, `revokeidentity`, `recoveridentity` and `setidentitytimelock` take an optional last argument, `sourceoffunds`. If you leave it out, the daemon may pay from any address or identity in the wallet. To pay from one address only, pass it, for example `registernamecommitment "name" "R_ADDR" "" "" "R_ADDR"` (the two `""` skip the optional referral and parent).

---

## "Invalid commitment salt or referral ID" / Salt Mismatch

**When:** Calling [registeridentity](../command-reference/identity.md#registeridentity).

**Cause:** The `salt` (or the referral) in your `registeridentity` call doesn't match the one from your `registernamecommitment` output. The full message is `Invalid commitment salt or referral ID, got hash: <hash>, expected: <hash>`.

**Solution:**
- Copy the **exact** `salt` value from the commitment response
- Don't modify, truncate, or re-encode it
- If you've lost the salt, you must create a new commitment (the old one is wasted)

```bash
# The commitment output looks like this — save ALL of it:
{
  "txid": "abc123...",
  "namereservation": {
    "version": 1,
    "name": "myname",
    "salt": "7f8a9b2c3d...",   ← Use this EXACT value (and keep "version": a reservation without it is read as the older plain form and fails with this same error)
    "referral": "",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "nameid": "iXYZ..."
  }
}
```

---

## "Identity already exists."

**When:** Calling `registernamecommitment` or `registeridentity`.

**Cause:** Someone else already registered this name. (The command help for `registernamecommitment` says a commitment for an existing name "may succeed", but the v1.3.0 code refuses it with this error.)

**Solution:**
```bash
# Verify
./verus getidentity "desiredname@"

# If it exists, choose a different name
# A name that is already registered cannot be registered again
```

---

## "Invalid name for commitment" / Forbidden Characters

**When:** Calling `registernamecommitment`.

**Cause:** The name contains forbidden characters, or has leading or trailing spaces. The message is `Invalid name for commitment. Names must not have leading or trailing spaces and must not include any of the following characters between parentheses (\/:*?"<>|@)`. A `.` in a name is read as a sub-name separator, so a root name cannot contain one.

**Solution:** Remove the forbidden characters (`\ / : * ? " < > | @`) and any leading or trailing spaces; the command help also rules out consecutive spaces. Names are case-insensitive (`Alice` and `alice` are the same).

---

## JSON Parse Errors

**When:** Any RPC call with JSON parameters.

**Cause:** Malformed JSON in your command. Common issues:
- Single quotes inside JSON (use `\"`)
- Trailing commas
- Missing brackets

**Solution:**
```bash
# Validate your JSON first
echo '{"name":"test","primaryaddresses":["Raddr"]}' | python3 -m json.tool

# On the CLI, wrap JSON in single quotes and use double quotes inside:
./verus updateidentity '{"name":"test","primaryaddresses":["R..."],"minimumsignatures":1}'
```

**Windows quoting (not tested on Windows):** the single-quote wrapping above is a bash/Unix-shell convention.
- `cmd.exe` does not treat single quotes as quoting. Wrap the whole JSON argument in double quotes and escape each inner double quote as `\"`:
  `verus updateidentity "{\"name\":\"test\",\"primaryaddresses\":[\"R...\"],\"minimumsignatures\":1}"`
- PowerShell differs again: keep the single quotes around the argument, but the inner double quotes usually still have to be escaped as `\"` for the program to receive them:
  `verus updateidentity '{\"name\":\"test\",\"primaryaddresses\":[\"R...\"],\"minimumsignatures\":1}'`

---

## "bad-txns-oversize" / "Transaction too large"

**When:** Updating identity with large contentmultimap data.

**Cause:** The total transaction size exceeds the maximum. The node rejects it with `bad-txns-oversize` ("size limits failed"); the limit is 2,000,000 bytes (the maximum block size) once Sapling is active, 100,000 before. Content multimap data is stored on-chain, and there's a per-transaction size limit. (`z_sendmany` has its own check: `Too many outputs, size of raw transaction would be larger than limit of <N> bytes`.)

**Identity content has a much smaller limit.** The whole serialized identity must stay under about 6,000 bytes, so a single `contentmultimap` value can be at most about 5,570 bytes on an identity with one primary address and no other content (a 5,573-byte value was accepted by VRSCTEST; 5,581 bytes was refused with `bad-txns-failed-precheck`; about 5,717 bytes is refused at broadcast with `bad-txns-script-element-too-large`; larger values fail at build time with `Invalid JSON ID parameter`). Other identity fields reduce it.

**Solution:**
- Reduce the amount of data stored in a single update
- Split large data across multiple VDXF keys over multiple updates
- Store large blobs off-chain and reference them by hash

---

## `-fastload` No Longer Does Anything

**When:** Starting `verusd` v1.3.0-1 or later with `-fastload`, usually from an old script, systemd unit or Docker command.

**What happens:** Nothing visible. The daemon starts and syncs normally, but the flag is ignored: v1.3.0-1 removed it. It is no longer listed in `verusd -help`, and the daemon does not report an unknown option. On v1.3.0 and earlier the flag traded up to 4 GB of RAM for a faster load.

**Solution:** Remove `-fastload` from your start command and from `VRSC.conf` (`fastload=1`) if you set it there. Start with plain `./verusd` (or `./verusd -testnet`). Leaving the flag in place does no harm, but it has no effect.

---

## See Also

- [Sync Issues](./sync-issues.md) — Blockchain sync problems
- [Transaction Problems](./transaction-problems.md) — Transaction-specific errors
- [Identity Issues](./identity-issues.md) — Identity registration and update issues

---

*Consolidated from Ari's testing notes · Last updated: 2026-02-07*
