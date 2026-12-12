# The findings on Verus v1.3.0-1

Verus v1.3.0-1 was published on 2026-12-12. This file says what became of
each item in [`../findings.md`](../findings.md) in that release. The items
keep their numbers.

- **Version:** VerusCoin tag `v1.3.0-1`, commit `8c6b11a0`; `getinfo` reports
  `"VRSCversion": "1.3.0-1"`, `"version": 2000753` (the same number as v1.3.0).
- **Node:** the same VRSCTEST node as before, upgraded to the official v1.3.0-1
  build; the VRSC mainnet node (also upgraded) for one read-only call.
- **When:** 2026-12-12, 15:48 to 16:35 UTC, VRSCTEST blocks 1357625 to 1357679.
- **How:** the 22 commits between the two tags were read, each item's function
  was compared between the tags, and the scripts of the 2026-12-12 re-check
  were run again unchanged. The commands and output are in
  [`transcripts/`](transcripts/), one file per item.

## Result

**Two items are fixed: 1.1 (the node freeze) and 1.5 (`clearrawmempool`).**
Every other item that was run again behaves as it did on v1.3.0, and the code
behind each of them is the same text in both tags.

| # | Item | On v1.3.0-1 | How this was checked | Transcript |
|---|---|---|---|---|
| 1.1 | `getcurrencyconverters` with `amount` and no `slippage` freezes the node | **Fixed** | Run live, last. The call that froze v1.3.0 twice returned in 0.1 s with 8 converters, each with `targetamount` and `sourceamounts`. Eight more forms returned within 0.3 s each; an amount no reserve can supply returned an empty list. The node answered `getblockcount` after every call and connected its next block. Source: commit `8c6b11a0` adds a range check and a limit of 500 passes to the search loop in `GetNecessaryAmountForConversion` | [1.1](transcripts/1.1-getcurrencyconverters-freeze.txt) |
| 1.2 | `-bootstrap` sets a misspelled option | Unchanged | Source: `OverrideSetArg("-zappwallettxes","2")` is still there, now at `src/init.cpp:1697`. Not run (it needs a `-bootstrap` start) | |
| 1.3 | CLI cannot pass a number to `getchaintxstats` | Unchanged | Run live: `getchaintxstats 2016` gives error -1 "JSON value is not an integer as expected". `src/rpc/client.cpp` is identical in both tags | [1.3](transcripts/1.3-getchaintxstats.txt) |
| 1.4 | `definecurrency` succeeds while DeFi is disabled | Unchanged | Run live: `definecurrency` returned a transaction, `sendrawtransaction` refused it with `bad-txns-failed-precheck`, and the reason is only in `debug.log` | [1.4](transcripts/1.4-definecurrency-defi-disabled.txt) |
| 1.5 | `clearrawmempool` reads only the first entry of its cache list | **Fixed** | Source only, as before: the loop at `src/rpc/blockchain.cpp:752` now runs over `params[0].size()`. Not run (it would empty the node's mempool) | |
| 1.6 | A bootstrapped node followed a side chain from its only peer and shut down | Not tested | It needs a fresh `-bootstrap` start with one peer. Two changes in v1.3.0-1 touch the same ground: the miner now waits while a bootstrap or reindex is supplying blocks, and a node with no outbound peer for two minutes asks its seed nodes for addresses again. Whether they prevent the shutdown was not tested | |
| 1.7 | `getsaplingtree` ignores its height argument | Unchanged | Run live at height 1357625: no argument, `1000000` and `1000000,1000010,5` all return the entry for the tip | [1.7](transcripts/1.7-getsaplingtree.txt) |
| 2.1 | Identity commands pay from the whole wallet when `sourceoffunds` is left out | Unchanged in source | Not run (it spends coins that are not test coins). `registernamecommitment`, `registeridentity`, `updateidentity`, `revokeidentity`, `recoveridentity` and `setidentitytimelock` are the same text in both tags | |
| 2.2 | `makeoffer` silently ignores a low `expiryheight` | Unchanged | Run live: `expiryheight` 1000 was accepted at height 1357626 and the offer expires at 1357647; tip + 200 was kept as given | [2.2](transcripts/2.2-makeoffer-expiryheight.txt) |
| 2.3 | An i-address in `primaryaddresses` is silently dropped | Unchanged | Run live with `returntx` true | [2.3](transcripts/2.3-primaryaddresses.txt) |
| 2.4 | `setgenerate` thread count and staking switch | Unchanged in source | `setgenerate` and `src/rpc/mining.cpp` are identical in both tags. Not run (it changes mining state) | |
| 2.5 | `makeoffer` with `returntx` true still broadcasts | Unchanged | Run live: the call returned `signstatus` and `hex`, and the funding transaction was in the mempool at once and confirmed. See the note below about the first attempt | [2.5](transcripts/2.5-makeoffer-returntx.txt) |
| 2.6 | A non-hex string inside a `contentmultimap` array is dropped | Unchanged | Run live with `returntx` true | [2.6](transcripts/2.6-contentmultimap-nonhex.txt) |
| 2.7 | `recoveridentity` without the authority fields resets both authorities | Unchanged | Run live on `wikiaudit3@`: revoked, recovered with the short JSON, both authorities became the identity itself; put back; revoked and recovered again with both named, and they were kept | [2.7](transcripts/2.7-recoveridentity-authorities.txt) |
| 3 | Help text that does not match the code (21 rows) | Unchanged | Rows 3.1 to 3.11 and 3.19 to 3.21 run live, same results. Rows 3.12 to 3.18: the help text of each command is the same in both tags. One help text outside this list was corrected (`getspentinfo`: `index` is now described as the output index) | [3](transcripts/3-help-text-mismatches.txt) |
| 4 | Behaviour notes | Unchanged | The content map and removal flow, the revoked-identity flow, both time-lock flows and the single-call notes were run live, same results. The maximum-supply question was not run again | [notes](transcripts/4-behaviour-notes.txt), [content map](transcripts/4-content-map-and-removal.txt), [revoked](transcripts/4-revoked-identity.txt), [absolute lock](transcripts/4-timelock-absolute.txt), [unlock delay](transcripts/4-timelock-unlock-delay.txt) |

## The run of 1.1 in more detail

All on the VRSCTEST node at height 1357678 to 1357679, none with `slippage`
except the control:

| Call (`getcurrencyconverters` with this JSON) | Returned after | Result |
|---|---|---|
| `{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10,"slippage":0.01}` (control) | 1.0 s | 5 converters |
| `{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}` (froze v1.3.0) | 0.1 s | 8 converters |
| the same with `"amount":0.00000001` | 0.1 s | 1 converter |
| the same with `"amount":50000` | 0.1 s | 3 converters |
| the same with `"amount":1000000000` | 0.1 s | empty list |
| the same with two source currencies | 0.3 s | 8 converters |
| `{"convertto":"VRSCTEST","fromcurrency":[{"currency":"USD"}],"amount":10}` | 0.1 s | 8 converters |
| the same with `"amount":1000000000` | 0.1 s | empty list |
| `{"convertto":"VRSC-USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}` | 0.1 s | 1 converter |

One more call used `"amount":100000000000`. That is more than the daemon can
hold as an amount, so it was read as no amount at all and returned the plain
list of five baskets without `targetamount`. It is in the transcript and
proves nothing about the fix.

## One new observation

The first attempt at 2.5 failed with error -26 "Unable to prepare offer tx:
bad-txns-inputs-spent". The call came 3 seconds after a `takeoffer` that
spent coins of the same address. `makeoffer` and `takeoffer` send their
transactions straight to the mempool and not through the wallet, so for a
moment the wallet still offers a coin that the mempool already counts as
spent. The same call from another address, with nothing pending, worked. The
offer functions are the same text in both tags, so this is not new in
v1.3.0-1; on v1.3.0 the same two calls ran in the same order and did not
collide. Seen once, cause read from the source and not tested further.

## Other changes in v1.3.0-1 that the wiki had to follow

Found while reading the diff, not part of the findings list.

- **`-fastload` is gone.** The option is no longer in `verusd -help` and no
  code reads it; a daemon started with it runs as if it were not there (the
  test node still has it on its command line). `-blocksolutioncache=<n>` is
  new (default 4096).
- **`getdeprecationinfo`** reports `deprecationheight` 4881160 (4868160 in
  v1.3.0).
- **The second cleanup window** ends 2026-12-23 19:00 UTC in the source
  (`PBAAS_SECONDBRIDGEEXPLOIT_CLEANUP_TIME_END = 1798052400`); it was
  2026-12-18 in v1.3.0. The comment on that line says "Friday"; the date is a
  Wednesday.
- **`fundrawtransaction`** funds a transaction with currency outputs or
  shielded value from the wallet when no UTXO list is given, skips listed
  UTXOs that are already spent in the mempool, adds dust change to the fee,
  and has three new error messages. Source only.
- **`sendcurrency`** has a new error for a cross-chain send whose converted
  fee would be more than a tenth of the converter's reserve. Source only.
- **`prunespentwallettransactions`** now keeps transactions that hold an
  unspent shielded note. Source only.
- The release notes call v1.3.0-1 mandatory, with activation on 2026-12-17
  19:00 UTC, and say the daemon uses about half the memory or less. The memory
  figure was not measured here.

## State of the test identities afterwards

VRSCTEST height 1357679, mempool empty.

- `wikiaudit@`: active, 270 VRSCTEST, one value under a new test key.
- `wikiaudit2@`: unchanged.
- `wikiaudit3@`: active, revocation `wikiaudit@`, recovery `wikiaudit2@`,
  time lock 1357661 (passed).
- `wikiauditnosrc@`: active, time lock 1357676 (passed).
- Two more offers were made: one expired at 1357647, one was taken by the
  test wallet itself. The funding output of this run's `makeoffer ... true`
  (0.02 VRSCTEST) stays locked, like those of the earlier runs.
