# Pass B run list

Live checks that could not be done in pass A. Run serially by the lead auditor,
through `audit/vrsc.py`, on sandbox identities only, with every fee and amount
taken from the sandbox funding address (see `fixtures.md`). No `"*"`.

Each result goes into the page's evidence file (replace the `flagged` /
`pending-fixture` verdict) and, when it is a general fact, into
`truth/facts.md`. Anything that contradicts a source-only fix means the page is
corrected again before it is marked audited.

## 0. Before anything else

- [x] Testnet daemon answers `getblockcount`; delete `audit/PAUSE`.
- [x] Wrapper refuses `getcurrencyconverters` in object form with `amount` and
      no `slippage` (the call that hung the node on 2026-12-11, E001112).
- [x] `leakcheck.py` on every page changed while the daemon was down, then
      commit them: research (3), marketplace (2), concepts (13), for-agents (6),
      command-reference `identity.md` and `multichain.md`, `llms.txt`,
      `agent-index.json`.

## 1. Owner-approved test: name commitment with no funding source

One call only. `registernamecommitment <unused name> <empty sandbox address>`
with no further arguments. The control address must hold nothing and the name
must be free (check both first). If it succeeds, decode the commitment
transaction and record which addresses its inputs came from. Never run
`registeridentity` without a source. Result goes to `upstream-issues.md` 2.1 and
5.1.

## 2. Read-only re-runs (examples flagged "daemon unavailable during audit")

- [x] `command-reference/identity.md`: `getidentity` with height / `-1` /
      `txproof`, `getidentitycontent` (plain, `0 -1`, and with a `vdxfkey` plus
      `keepdeleted`), `getidentityhistory` (plain, `0 -1`, with `heightstart`),
      `getidentitytrust '[]'` and with one identity, `listidentities` (field
      names only), the three `getidentitieswith…` commands once each for the
      `-idindex` error text.
- [x] Signing with `wikiaudit@`: `signmessage`, `verifymessage`, `verifyhash`,
      `signfile` / `verifyfile`, `signdata` with `message`, then
      `verifysignature` with `datahash` and with `message` (settles whether a
      message-based check of a `signdata` signature works); `signdata` with
      `mmrdata` of two items (settles default `mmrhashtype`: help says blake2b,
      one run returned sha256).
- [x] `command-reference/marketplace.md`: `getoffers` identity form (use a
      sandbox identity, not a busy public one), the three `listopenoffers`
      forms (field names only; null or empty when there are none).
- [x] `command-reference/multichain.md`: `getcurrencystate`,
      `getcurrencytrust` (no argument, then `'[]'`), `getexports`, `getimports`
      and `getpendingtransfers` with no argument, `getinitialcurrencystate`,
      `getlastimportfrom`, `getlaunchinfo` (result field names),
      `getnotarizationdata`, `getnotarizationproofs`, `getreservedeposits`,
      `getsaplingtree`, `listcurrencies`. Re-capture the output blocks still at
      v1.2.14-2.
- [x] `concepts/utxo-model.md`: `listunspent` on the funding address,
      `getaddressutxos`.
- [x] `concepts/privacy-shielded-tx.md`: `z_getbalance`, `z_gettotalbalance`,
      `z_validateaddress` on the sandbox z-address.
- [x] `concepts/mining-and-staking.md`: `getgenerate`, testnet
      `getmininginfo` (read only; do not change the node's mining state).
- [x] `for-agents/*`: every example flagged in the five evidence files.

## 3. Builds that send nothing (`returntx` true, fee source stated)

- [x] `revokeidentity "wikiaudit@" true` → recovery-authority-is-itself error.
- [x] `revokeidentity "wikiaudit3@" true false 0 <funding>` → hex.
- [x] `revokeidentity "wikiaudit3@" true true 0 <funding>` → no control token.
- [x] `setidentitytimelock` with both fields → "non-zero value and not both";
      with `setunlockdelay` 99999999 → range error.
- [x] `updateidentity` with `tokenupdate` true → control-token error.
- [x] `updateidentity` with `returntx` true and no `feeoffer` → are fee inputs
      added? No: the returned transaction has one signed input (the identity)
      and one output (the identity) of value 0; no fee input or change
      (E002135, E002136). Sending that hex was not tried.
- [x] Removal refusals: raw hex `"0104"` under the removal key → refused;
      top-level `contentmultimapremove` field → ignored, same result as without.
- [x] `contentmultimap` value forms: lone hex string accepted, `["Alice"]`
      accepted with nothing stored, lone non-hex string refused.
- [x] `registeridentity` with `feeoffer` 1 on a fresh 5-argument commitment →
      "Fee offer must be at least".

**Not a dry run:** `makeoffer` with `returntx` true relays its commit
transaction according to the source. Treat it as a spend (section 4).

## 4. Writes on sandbox identities

Content (one update each, on `wikiaudit@` unless noted):

- [x] Write a value under a fresh key; update again without `contentmultimap`;
      compare `getidentity` and `getidentitycontent` (does the old value stay in
      the combined view only).
- [x] Removal action 3, then action 4, then action 1 against action 2 with two
      equal values; check `getidentitycontent` with and without `keepdeleted`.
- [x] Plain VDXF name as a multimap key; DataDescriptor JSON object round trip.
- [x] Size: measured instead: 5,573 bytes accepted, 5,581 refused (see
      `truth/facts.md`).

Identity life cycle:

- [x] Timelock on a throwaway identity (register one; do not lock
      `wikiaudit2@`, it is the recovery authority of `wikiaudit3@`): flags and
      `timelock` afterwards; can a locked identity still be updated.
- [x] Revoke `wikiaudit3@` (revocation authority `wikiaudit@`), recover it
      once with only `primaryaddresses` and once with both authorities stated.

Offers (short expiries so untaken offers lapse; `closeoffers` is not used):

- [x] Native coin for an identity, both directions, between sandbox
      identities: result keys of `makeoffer` and `takeoffer`, `getoffers`
      groups with `withtx`, `listopenoffers` fields.
- [x] `expiryheight` 1000 → expires at about tip + 20; tip + 200 honoured.
- [x] `makeoffer` with `returntx` true: is a transaction in the mempool
      afterwards.
- [x] `takeoffer` with accept amount 0, and with a Sapling source → the two
      error texts.

Sending:

- [x] `sendcurrency` from the funding address to a sandbox R-address; opid
      and `z_getoperationstatus`.
- [x] `z_sendmany` funding address → sandbox z-address 0.1; then z → z with a
      hex memo (accepted) and a plain-text memo (refused); `z_viewtransaction`.
- [x] `sendcurrency` to a z-address with a text memo, and to an R-address
      with a memo (refused).


All items in sections 0 to 4 were run on 2026-12-11 and 12; results and evidence
ids are in `truth/facts.md` (last section) and `upstream-issues.md`. Added to
the list during the run: a 2-of-3 identity, a currency-for-currency offer, the
unlock request on a delay-locked identity.

## 5. Needs a daemon started differently (ask the owner first)

- `-idindex=1`: the three reverse-lookup commands; `unspent` default
  (code says true, help says false).
- `-enablefileencryption=1`: `signdata` with `filename`, the `data` upload
  form of `updateidentity`, the 1,000,000-byte file limit, `decryptdata` with
  `retrieve`.
- Changing mining or staking state (`setgenerate true 4`, then `true 0`):
  not run on the owner's node without their say-so.

## 6. Waiting for DeFi

See `defi-retest.md` (generated list).
