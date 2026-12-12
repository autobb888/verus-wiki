# Verus v1.3.0: findings from a documentation audit

Prepared for Mike Toutonghi and the Verus core developers.

A community wiki for Verus (wiki.autobb.app) was checked against a running
v1.3.0 daemon and the v1.3.0 source: every command example was run and every
factual claim was looked up. This directory holds what that turned up in the
daemon itself, as opposed to mistakes in the wiki. Every item was then checked
a second time, on 2026-12-12, and the commands and output of that second pass
are included.

| File | Contents |
|---|---|
| [`findings.md`](findings.md) | Every item in full: what was run, what came back, the source lines, a suggested fix where there is one. |
| [`transcripts/`](transcripts/) | Commands and output of the re-check, one file per item. |
| [`v1.3.0-1/`](v1.3.0-1/README.md) | What became of each item in v1.3.0-1, with the commands and output of that run. |

## Update: v1.3.0-1 (2026-12-12)

The list went to the lead developer, whose reply (relayed by the wiki's owner)
was: "The freeze is fixed in my dev branch and will be in today's release. The
rest were either already fixed, by design, or low pri."

v1.3.0-1 came out the same day and every item was checked on it:

- **1.1 is fixed.** The call that froze v1.3.0 twice returned in 0.1 seconds
  on the same node, and eight variations returned within 0.3 seconds each.
- **1.5 is fixed** as well (`clearrawmempool` now reads its whole list; read
  in the source, not run).
- **Everything else that was run behaves as on v1.3.0**, and the code behind
  it is the same text in both tags. 1.6 was not tested.

The per-item table is in [`v1.3.0-1/README.md`](v1.3.0-1/README.md). The rest
of this file describes v1.3.0 and is left as it was written.

## Where to start

Five items seem worth a developer's time before the rest.

1. **1.1 A read-only RPC call freezes the node.** `getcurrencyconverters` with
   `amount` and no `slippage` never returns. Within a minute the node stops
   answering every other RPC call, and it connects no more blocks, with one
   RPC worker thread at 100% CPU. It does not recover and it ignores
   `SIGTERM`: both times the daemon had to be killed. In the second run it
   stood still for 75 minutes while the network produced 61 blocks. Seen on 2026-12-11 and again in the re-check,
   as its last step; the same call with a `slippage` value returns in 3
   seconds. Any client with RPC access can do this with one call. The search
   loop in `GetNecessaryAmountForConversion` has no iteration limit and runs
   under `cs_main`.
2. **2.1 Identity commands spend from the whole wallet, and the change moves
   to the control address.** With `sourceoffunds` left out,
   `registernamecommitment` took a coin from an address that was never named
   and sent all of the change to the control address. `registeridentity`,
   `updateidentity`, `revokeidentity`, `recoveridentity` and
   `setidentitytimelock` share the default; only the first two say so in
   their help.
3. **2.7 `recoveridentity` with the short JSON removes the separate
   revocation and recovery authorities.** Both are reset to the identity
   itself, without a message. `updateidentity` keeps fields that are left out,
   so the two commands differ on exactly the fields that protect an identity.
4. **1.7 `getsaplingtree` ignores its height argument.** Every height and
   every range returns the tree at the chain tip, with no error. The cause is
   one condition at `src/rpc/pbaasrpc.cpp:13444`.
5. **2.5 `makeoffer` with `returntx` true still broadcasts.** The transaction
   that commits the offered funds is relayed before the `returntx` branch, so
   a caller using it as a dry run has already moved the funds.

## What is in the list

| Section | Items | What they are |
|---|---|---|
| 1 | 7 | Bugs |
| 2 | 7 | Defaults that can cost or surprise a user |
| 3 | 21 rows | Help text that does not match the code |
| 4 | 14 notes, 1 question | Behaviour that is probably intended and is not documented; the question is which maximum supply is right, the one in `README.md` or the sum of the reward schedule |

## Environment

- **Version:** VerusCoin tag `v1.3.0`, commit `b77518fc`. `getinfo` reports
  `"VRSCversion": "1.3.0"`, `"version": 2000753`.
- **Build:** the official Linux x86_64 CLI release, run in Docker.
- **Networks:** VRSCTEST for everything that writes. A VRSC mainnet node for a
  few read-only calls (`getlaunchinfo`, `getblocksubsidy`).
- **State of the test network:** the notification oracle had DeFi functions
  disabled throughout, so currency definitions and conversions could be built
  and not sent. Item 1.4 is about what a user sees in that state.
- **Test identities:** `wikiaudit@`, `wikiaudit2@`, `wikiaudit3@` and
  `wikiauditnosrc@` on VRSCTEST, registered for this audit and funded from one
  address. They appear in the transcripts and can be looked up on the chain.
- **Source paths** are relative to the VerusCoin repository at tag `v1.3.0`.

## How each item was checked

Each item in `findings.md` carries one of three labels:

| Label | Meaning |
|---|---|
| Reproduced live | Run on a v1.3.0 node. The command and output are quoted and it can be repeated. |
| Observed live, once | Happened on a v1.3.0 node and was not repeated on purpose; the reason is given. |
| Source only | Read in the v1.3.0 code and not run; the reason is given. |

Source-only items are leads to confirm, not established faults. During the
audit, three readings of the source turned out wrong when they were run and
are not in this list; that is why the label is kept separate.

## Result of the re-check (2026-12-12)

**Every item gave the same result as the first time.** Nothing had to be
withdrawn or changed, apart from one line number (`:783` to `:784` in 1.5).
Item 1.1, the node freeze, was run last because it takes the node down: it
froze the node again.

| # | Item | Second check | Result | Transcript |
|---|---|---|---|---|
| 1.1 | `getcurrencyconverters` with `amount` and no `slippage` freezes the node | Run again, once, last | **Froze again**: no return, RPC dead from the first minute, one thread at 100% CPU, no block connected for 75 minutes, `SIGTERM` ignored | [1.1-getcurrencyconverters-freeze.txt](transcripts/1.1-getcurrencyconverters-freeze.txt) |
| 1.2 | `-bootstrap` sets a misspelled option (`-zappwallettxes`), so its wallet clean-up never runs | Source re-read; log of both `-bootstrap` starts re-read | Same | [1.2-bootstrap-zapwallettxes.txt](transcripts/1.2-bootstrap-zapwallettxes.txt) |
| 1.3 | The CLI cannot pass a number to `getchaintxstats` | Run again | Same | [1.3-getchaintxstats.txt](transcripts/1.3-getchaintxstats.txt) |
| 1.4 | `definecurrency` succeeds while DeFi is disabled; the reason is only in `debug.log` | Run again | Same | [1.4-definecurrency-defi-disabled.txt](transcripts/1.4-definecurrency-defi-disabled.txt) |
| 1.5 | `clearrawmempool` reads only the first entry of its cache list | Source re-read (not run) | Same; one line number corrected (`:784`) |  |
| 1.6 | A freshly bootstrapped node followed a side chain from its only peer, then shut down on the 99-block reorg limit | Log re-read (not repeated) | Same | [1.6-bootstrap-side-chain-shutdown.txt](transcripts/1.6-bootstrap-side-chain-shutdown.txt) |
| 1.7 | `getsaplingtree` ignores its height argument | Run again | Same | [1.7-getsaplingtree.txt](transcripts/1.7-getsaplingtree.txt) |
| 2.1 | Identity commands pay from the whole wallet when `sourceoffunds` is left out; change goes to the control address | Transaction read back from the chain (call not repeated) | Same | [2.1-sourceoffunds-default.txt](transcripts/2.1-sourceoffunds-default.txt) |
| 2.2 | `makeoffer` silently ignores a low `expiryheight` | Run again | Same | [2.2-makeoffer-expiryheight.txt](transcripts/2.2-makeoffer-expiryheight.txt) |
| 2.3 | An i-address in `primaryaddresses` is silently dropped | Run again | Same | [2.3-primaryaddresses.txt](transcripts/2.3-primaryaddresses.txt) |
| 2.4 | `setgenerate` thread count and staking switch | Source re-read (not run) | Same |  |
| 2.5 | `makeoffer` with `returntx` true still broadcasts a transaction | Run again | Same | [2.5-makeoffer-returntx.txt](transcripts/2.5-makeoffer-returntx.txt) |
| 2.6 | A non-hex string inside a `contentmultimap` array is dropped without an error | Run again | Same | [2.6-contentmultimap-nonhex.txt](transcripts/2.6-contentmultimap-nonhex.txt) |
| 2.7 | `recoveridentity` without the authority fields resets revocation and recovery to the identity itself | Run again | Same | [2.7-recoveridentity-authorities.txt](transcripts/2.7-recoveridentity-authorities.txt) |
| 3 | Help text that does not match the code: 15 rows checked live | Run again | Same, all 15 | [3-help-text-mismatches.txt](transcripts/3-help-text-mismatches.txt) |
| 3 | Help text: 6 rows from the source (3.13 to 3.18) | Source and help text re-read (not run) | Same |  |
| 4 | Behaviour notes: short checks (default identity cannot be revoked, removal forms that are refused or ignored, `returntx` without a fee, removed commands, name reservation `version`, referral payout) | Run again | Same | [4-behaviour-notes.txt](transcripts/4-behaviour-notes.txt) |
| 4 | `updateidentity` replaces the content map on every update; removal actions 1 to 4 | Run again, on fresh keys | Same | [4-content-map-and-removal.txt](transcripts/4-content-map-and-removal.txt) |
| 4 | A revoked identity: send error that does not name the revocation; updates accepted | Run again | Same | [4-revoked-identity.txt](transcripts/4-revoked-identity.txt) |
| 4 | An unlock request waits the delay plus the transaction expiry window | Run again | Same (25 blocks for a delay of 3) | [4-timelock-unlock-delay.txt](transcripts/4-timelock-unlock-delay.txt) |
| 4 | `unlockatblock` on an identity that is not delay-locked sets an absolute lock | Run again | Same | [4-timelock-absolute.txt](transcripts/4-timelock-absolute.txt) |
| 4 | Open question: maximum supply in `README.md` against the reward schedule | Mainnet reward sampled again at 27 heights and summed | Same: about 84,568,000 against 83,540,184 | [4-maximum-supply.txt](transcripts/4-maximum-supply.txt) |

## What was not run again, and why

- **1.2 and 1.6** need a start with `-bootstrap`, which deletes the chain data
  and downloads the archive again. The log lines they rest on were read again
  from the node's `debug.log` and are in the transcripts, with the addresses of
  peers removed.
- **1.5** (`clearrawmempool`) empties the mempool of a node other people use.
- **2.1**: the call without `sourceoffunds` spends from whatever the wallet
  selects, so it was made once. The transaction it produced was read back from
  the chain. The address that paid belongs to the node's owner and is withheld.
- **2.4** (`setgenerate`) changes the mining and staking state of the node.
- **Rows 3.13 to 3.18** were read from the source and the help text. 3.13
  needs a daemon started with `-idindex=1`; 3.15 and 3.16 need a currency
  launch, which DeFi being disabled rules out; 3.17 is an upgrade-control
  command. 3.14 and 3.18 could be run and were not.

## Limits

- One node, one platform (Linux x86_64), one test network. Nothing here was
  tried on Windows, macOS or ARM.
- Conversions, currency launches and cross-chain transfers could not be sent
  while DeFi was disabled, so that part of the daemon is covered by read-only
  calls and source reading only.
- The suggested fixes are suggestions from outside the codebase. The
  observations are what is offered as fact.
