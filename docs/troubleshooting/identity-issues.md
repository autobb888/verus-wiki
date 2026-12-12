# Troubleshooting: Identity Issues

> Fixing problems with VerusID registration, updates, and management.

---

## Commitment Not Accepted at Registration

**Symptom:** `registeridentity` fails after a successful `registernamecommitment`.

**Cause:** The v1.3.0 source has no age limit on a name commitment: neither `registeridentity` nor the consensus checks compare the commitment's height with the current height, other than requiring that it is already in a block. The errors you can get are:
- `Invalid or unconfirmed commitment transaction id` or `Invalid or unconfirmed commitment`: the commitment is not in a block of the active chain yet.
- `Invalid commitment salt or referral ID, got hash: ..., expected: ...`: the name, salt or referral does not match the commitment.
- `Identity already exists.`: someone registered the name first.
- `Invalid or revoked recovery, or revocation identity.`: the recovery or revocation authority you set is not a valid, unrevoked identity.

**Solution:**
```bash
# Check that the commitment is confirmed
./verus gettransaction "COMMITMENT_TXID" | grep '"confirmations"'

# If the commitment is lost or does not match, create a new one
./verus registernamecommitment "yourname" "YOUR_R_ADDRESS" "" "" "YOUR_R_ADDRESS"
```

The fifth argument, `sourceoffunds`, pins the fee to one address (the two `""` skip the optional referral and parent). If you leave it out, the daemon may pay from any address or identity in the wallet. The same holds for the last argument of `registeridentity`, `updateidentity`, `revokeidentity` and `recoveridentity`.

Use the exact `name`, `salt` and `referral` from the `namereservation` the commitment returned.

---

## Identity Update Not Reflecting

**Symptom:** Called [updateidentity](../command-reference/identity.md#updateidentity) but [getidentity](../command-reference/identity.md#getidentity) still shows old data.

**Cause:** The update transaction hasn't been mined yet.

**Solution:**
```bash
# Check if the update tx is confirmed
./verus gettransaction "UPDATE_TXID"

# Wait for at least 1 confirmation, then query again
./verus getidentity "yourname@"
```

If the update transaction was rejected:
```bash
# Check debug log for errors
tail -50 ~/.komodo/VRSC/debug.log | grep -i "identity\|error"
```

---

## SubID Parent Field Issues

**Symptom:** Updating a SubID fails: `identity, <name> (<i-address>), not found` when the parent is missing or wrong, or `bad-txns-failed-precheck` (a generic reject reason; the cause is in `debug.log`) when the transaction is rejected.

**Cause:** `updateidentity` finds the SubID by `name` plus the parent's i-address in `parent` (or the full name, `mysubid.parentname`). Without the right parent it looks for a different, non-existent identity.

**Solution:**
```bash
# Find the parent currency's i-address
./verus getcurrency "parentcurrency" | grep '"currencyid"'

# Include parent in ALL SubID updates
./verus updateidentity '{
  "name": "mysubid",
  "parent": "iPARENT_CURRENCY_IADDRESS",
  "primaryaddresses": ["YOUR_R_ADDRESS"],
  "minimumsignatures": 1,
  "contentmultimap": { ... }
}' false false 0 "YOUR_R_ADDRESS"
```

**Common mistake:** Using the i-address of the wrong name. An identity and the currency of the same name share one i-address (`getidentity "VRSCTEST@"` and `getcurrency "VRSCTEST"` both give `iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq`), so the parent's identity i-address and currency i-address are the same. If `alice@` created a currency called `alicecoin`, SubIDs under it need the `alicecoin` i-address, not `alice`'s.

---

## Revoked Identity Recovery

**Symptom:** Identity is revoked (`getidentity` shows `"status": "revoked"`) and you can't use it.

**Cause:** The revocation authority revoked the identity (intentionally or due to compromise).

**Solution:**

Only the **recovery authority** can restore a revoked identity, and it does so with `recoveridentity` (it refuses an identity that is not revoked):

```bash
# Check who the recovery authority is
./verus getidentity "revokedname@"
# Look at "recoveryauthority" field

# The recovery authority must call recoveridentity to restore
# This reassigns primary addresses and clears revocation
./verus recoveridentity '{
  "name": "revokedname",
  "primaryaddresses": ["NEW_SAFE_R_ADDRESS"],
  "minimumsignatures": 1,
  "revocationauthority": "myrevoker@",
  "recoveryauthority": "myrecoverer@"
}' false false 0 "YOUR_R_ADDRESS"
```

⚠️ **Name both authorities in the JSON.** `recoveridentity` does not keep the old ones: a recovery with only `name` and `primaryaddresses` resets **both** the revocation and the recovery authority to the identity itself (observed on VRSCTEST in v1.3.0), after which the identity can no longer be revoked ("recovery authority is itself"). Do not set them to the identity itself unless you accept that.

⚠️ You must control the recovery authority's keys to do this. If you set recovery to an identity you don't control, only they can recover it.

**If you set revocation and recovery to yourself (common choice — note these are explicit fields you set at registration, not silent defaults):**
```bash
# The revocation authority revokes, recovery authority restores
# v1.3.0 refuses to revoke an identity whose recovery authority is itself
# ("Identity's recovery authority is itself; revoking would make it irrecoverable"),
# unless the ID has tokenized ID control
```

**Prevention:** Set revocation and recovery to **different** identities with keys stored separately. See [Identity System](../concepts/identity-system.md).

---

## contentmultimap Format Errors

**Symptom:** `updateidentity` fails or stores garbled data in contentmultimap.

### Problem: Bare String vs Array

**Cause:** contentmultimap values are normally **arrays**, even for single values. A bare hex string is also accepted by v1.3.0, but an array is the form the help and examples use.

```bash
# WRONG — bare string
"contentmultimap": {
  "iXXXXX": "2241726922"
}

# RIGHT — array
"contentmultimap": {
  "iXXXXX": ["2241726922"]
}
```

### Problem: Not Hex-Encoded

**Cause:** Values must be hex-encoded strings, not raw JSON. A string that is not valid hex (non-hex characters or an odd number of digits) is skipped without an error, so the data is silently missing.

```bash
# WRONG — raw JSON
"contentmultimap": {
  "iXXXXX": ["hello"]
}

# RIGHT — hex-encoded
# echo -n '"hello"' | xxd -p | tr -d '\n'  →  2268656c6c6f22
"contentmultimap": {
  "iXXXXX": ["2268656c6c6f22"]
}
```

### Problem: Overwriting Existing Data

**Cause:** `updateidentity` replaces the **entire** contentmultimap: each update transaction carries only the entries you pass, and an update that passes none stores an empty map. `getidentity` then shows only the latest entries (`{}` after an update without `contentmultimap`). Earlier values stay readable through `getidentitycontent` and `getidentityhistory`, but they are no longer part of the identity itself.

**Solution:** Include ALL the contentmultimap entries you want `getidentity` to keep showing when updating:

```bash
# 1. Get current identity
./verus getidentity "yourname@"

# 2. Copy ALL existing contentmultimap entries
# 3. Add your new entry
# 4. Include everything in the update

./verus updateidentity '{
  "name": "yourname",
  "contentmultimap": {
    "iEXISTING_KEY_1": ["existing_hex_1"],
    "iEXISTING_KEY_2": ["existing_hex_2"],
    "iNEW_KEY": ["new_hex_data"]
  }
}' false false 0 "YOUR_R_ADDRESS"
```

---

## Registration Fails: "Invalid or unconfirmed commitment"

**Symptom:** `registeridentity` returns `Invalid or unconfirmed commitment transaction id` or `Invalid or unconfirmed commitment`.

**Cause:** The commitment transaction hasn't been mined yet (0 confirmations).

**Solution:**
```bash
# Check commitment confirmations
./verus gettransaction "COMMITMENT_TXID" | grep confirmations

# Wait for at least 1 confirmation (~1 minute)
# Then retry registeridentity
```

---

## Wrong Identity Version

**Symptom:** Identity features don't work as expected.

**Cause:** Identity was created with an older protocol version.

**Diagnose:**
```bash
./verus getidentity "yourname@"
# Check "version" field — current is 3
```

**Solution:** Update the identity. The update will use the current protocol version. Addresses and authorities you leave out are kept, but the `contentmultimap` is replaced (emptied, if you pass none):
```bash
./verus updateidentity '{
  "name": "yourname",
  "primaryaddresses": ["YOUR_R_ADDRESS"],
  "minimumsignatures": 1
}' false false 0 "YOUR_R_ADDRESS"
```

---

## Can't Find My Identity in Wallet

**Symptom:** `listidentities` doesn't show your registered identity.

**Cause:** The wallet doesn't have the keys associated with the identity, or you need to rescan.

**Solution:**
```bash
# List all wallet identities
./verus listidentities true true false

# If not listed, check if the identity exists on-chain
./verus getidentity "yourname@"

# If it exists but isn't in your wallet, you may need to import keys
# or the identity's primary address isn't in this wallet
```

---

## See Also

- [Common Errors](./common-errors.md) — General error reference
- [How to Create a VerusID](../how-to/create-verusid.md) — Step-by-step registration
- [Identity System](../concepts/identity-system.md) — How identities work

---

*Last updated: 2026-02-07*
