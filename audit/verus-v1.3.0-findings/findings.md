# Verus v1.3.0: findings from a documentation audit

For the Verus core developers. Found while checking every command and claim in
a community wiki against a running v1.3.0 daemon and the v1.3.0 source. The
overview, and the result of checking every item a second time, are in
[README.md](README.md).

- **Version:** VerusCoin tag `v1.3.0`, commit `b77518fc`; `getinfo` reports
  `"VRSCversion": "1.3.0"`, `"version": 2000753`.
- **Nodes:** official Linux x86_64 CLI build in Docker. VRSCTEST for anything
  that writes; a VRSC mainnet node for read-only calls.
- **Dates:** found on 2026-12-11 and 12 (UTC). Every item was checked again on
  2026-12-12; each has a "Re-check" line with the result.
- **v1.3.0-1** (published 2026-12-12) fixes items 1.1 and 1.5; the other
  items are unchanged there. The check of every item on that release is in
  [`v1.3.0-1/README.md`](v1.3.0-1/README.md).
- **Source paths** are relative to the VerusCoin repository at that tag.
- **Evidence ids** (E...) are entries in the audit's call log. The commands
  and output of the re-check are in [`transcripts/`](transcripts/), one file
  per item, each call with its own id.

## How each item was checked

Every item carries one of these labels. Nothing here is reported on the
strength of a guess.

| Label | Meaning |
|---|---|
| **Reproduced live** | Run on a v1.3.0 node. The command and the output are quoted, and it can be repeated. |
| **Observed live, once** | Happened on a v1.3.0 node and was deliberately not repeated; the reason is given. |
| **Source only** | Read in the v1.3.0 code and not run; the reason is given. Three source-only readings in this audit turned out wrong when run, so treat these as leads to confirm. |

## Summary

| # | Issue | Kind | Checked |
|---|---|---|---|
| 1.1 | `getcurrencyconverters` with `amount` and no `slippage` freezes the node (**fixed in v1.3.0-1**) | Bug, high | Reproduced live (two runs, a day apart) + source |
| 1.2 | `-bootstrap` sets a misspelled option, so its wallet clean-up never runs | Bug | Reproduced live + source |
| 1.3 | CLI cannot pass a number to `getchaintxstats` | Bug | Reproduced live |
| 1.4 | `definecurrency` succeeds while DeFi is disabled; the reason for the rejection is only in `debug.log` | Bug / usability | Reproduced live |
| 1.5 | `clearrawmempool` reads only the first entry of its cache list (**fixed in v1.3.0-1**) | Bug | Source only |
| 1.6 | A freshly bootstrapped node followed a side chain from its only peer, then shut down on the 99-block reorg limit | Bug / robustness | Observed live, once + source |
| 1.7 | `getsaplingtree` ignores its height argument and always returns the chain tip | Bug | Reproduced live + source |
| 2.1 | Identity commands pay from the whole wallet when `sourceoffunds` is left out | Risky default | Reproduced live + source |
| 2.2 | `makeoffer` silently ignores a low `expiryheight` | Risky default | Reproduced live + source |
| 2.3 | An i-address in `primaryaddresses` is silently dropped | Risky default | Reproduced live + source |
| 2.4 | `setgenerate` thread count and staking switch | Undocumented behaviour | Source only |
| 2.5 | `makeoffer` with `returntx` true still broadcasts a transaction | Risky default | Reproduced live + source |
| 2.6 | A non-hex string inside a `contentmultimap` array is dropped without an error | Risky default | Reproduced live + source |
| 2.7 | `recoveridentity` without the authority fields resets revocation and recovery to the identity itself | Risky default | Reproduced live |
| 3 | Help text that does not match the code (21 rows) | Documentation | Per row |
| 4 | Behaviour worth documenting upstream | Documentation | Per item |
| 4 | Open question: maximum supply in `README.md` (83,540,184) against the reward schedule (about 84.57 million) | Question | Reproduced live |

## 1. Bugs

### 1.1 `getcurrencyconverters` with `amount` and no `slippage` freezes the node (high)

**Fixed in v1.3.0-1.** Run on 2026-12-12 on the same node after its upgrade: the
call below returned in 0.1 s and eight variations returned within 0.3 s each
([transcript](v1.3.0-1/transcripts/1.1-getcurrencyconverters-freeze.txt)). Commit
`8c6b11a0` adds a range check and a limit of 500 passes to the search loop. What
follows describes v1.3.0.

**Checked: reproduced live on VRSCTEST, twice, plus source.** The first time
was by accident on 2026-12-11. The second was deliberate, on 2026-12-12, as the
last step of the re-check, because the only way out the first time was to kill
the daemon.

**Re-check, 2026-12-12:** froze again
([transcript](transcripts/1.1-getcurrencyconverters-freeze.txt)).

| Time (UTC) | Event |
|---|---|
| 03:03:49 | Node healthy: height 1356889, equal to `longestchain`, 2 connections; `getblockcount` answers at once. |
| 03:03:52 | Control, with `"slippage":0.01`: returns in 3.0 s. |
| 03:03:57 | The same call without `slippage` is sent, with a client timeout of 900 s. |
| 03:04:12 | `getblockcount` is still answered. One `verus-httpworker` thread is at 99.9% CPU. |
| 03:05:17 to 03:19:30 | `getblockcount` is not answered (five attempts, 20 s each). The same thread is at 99.5 to 99.9% CPU at every look; its CPU time grows from 11:20 to 26:38. |
| 03:19:10 | The call ends with the client's timeout, not with an answer. |

No block was connected after the call: the last `UpdateTip` is at 03:02:37,
height 1356889. The node stayed like that for 75 minutes, until it was
restarted at 04:18:37, with the same thread still at 99.9% CPU (85 minutes of
CPU time by then). `SIGTERM` was ignored again: the daemon did not exit within
a 120 s grace period and was killed. After the restart it connected blocks
1356890 to 1356960; 61 of them have a block time inside the freeze, so the
network was producing blocks throughout and the node took none of them. The
wallet and chain data were intact after the forced stop.

One difference from the first run: an RPC call was still answered 15 seconds
in. That fits the code. `LOCK(cs_main)` at `:7266` is taken once per converter
inside the loop over candidate converters, so the lock is released whenever the
search for one converter ends, and held for good once it reaches a converter
for which the search does not end.

**First run, 2026-12-11.** What was run, one second apart, on the same node:

```
17:32:48  getcurrencyconverters '{"convertto":"USD","fromcurrency":"VRSCTEST","amount":10,"slippage":0.01}'
          -> returned normally (one converter, VRSC-USD)
17:32:49  getcurrencyconverters '{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}'
          -> never returned
```

What followed:

- No RPC call of any kind was answered after 17:32:49 (`getblockcount`,
  `getinfo`, `listidentities`, `getoffers` all timed out at 180 s).
- The last `UpdateTip` in `debug.log` is at 17:32:38 (height 1356324). No block
  was connected after that, while peers stayed connected.
- One `verus-httpworker` thread sat at 100% CPU from then on. It was still
  spinning 76 minutes later.
- `SIGTERM` did not stop the daemon. It was killed by `SIGKILL` at 18:53 after
  a 5-minute grace period, without a clean shutdown.

The two calls differ in two ways: the second has no `slippage`, and it passes
`fromcurrency` as an array of objects. The array form is not the cause. After
the node was rebuilt, the hanging call was run again with one change, a
`slippage` value, and it returned normally:

```
getcurrencyconverters '{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10,"slippage":0.01}'
-> returned the VRSC-USD converter (E001561, VRSCTEST, 2026-12-12)
```

That leaves the missing `slippage` as the only difference, and the source
agrees:

- `GetNecessaryAmountForConversion`, `src/rpc/pbaasrpc.cpp:6775-6934`, searches
  for the input amount in a `do { … } while (nextError > 0);` loop (ends at
  line 6933) with no iteration limit.
- Its only early exits are "Price too high" (`:6837`, `:6883`) and "Slippage
  too high" (`:6892`). Both tests start with `if (maxPriceTarget && …)` /
  `if (maxSlippage && …)`, so both are skipped when the caller gave neither.
- When the requested output cannot be reached, `nextError` stays positive and
  the input grows by as little as one satoshi per pass (`:6925-6930`). A basket
  that holds less of the target currency than `amount` can never deliver it, so
  the loop has no end. A testnet with many small baskets makes that likely.
- The caller holds `cs_main` around the search (`LOCK(cs_main)` at `:7266`),
  which is why block processing and every other RPC stop too.

Why it matters: any client with RPC access can freeze a node with one
read-only call that the help text presents as normal (`amount` and `slippage`
are listed as separate optional fields). The node does not recover and does
not shut down cleanly.

Suggested fix: cap the iterations; stop when the error term no longer shrinks
or the input exceeds the available reserve; do the search without `cs_main`.

To confirm on a disposable node: run the second call above on a VRSCTEST node
you can afford to kill. Expect the call to hang, `getblockcount` from a second
terminal to hang with it within a minute, and one `verus-httpworker` thread at
100% CPU. Whether it happens depends on the baskets on the chain: it needs a
converter that cannot deliver the requested amount. VRSCTEST had one on both
days.

### 1.2 `-bootstrap` sets a misspelled option, so its wallet clean-up never runs

**Checked: reproduced live on VRSCTEST (one `-bootstrap` start), plus source.**

**Re-check, 2026-12-12:** not started with `-bootstrap` again. The source lines are
unchanged, and the node's `debug.log`, which covers both `-bootstrap` starts,
has no zap line and shows the wallet's transaction count carried across them
([transcript](transcripts/1.2-bootstrap-zapwallettxes.txt)).

- `src/init.cpp:1699`: `OverrideSetArg("-zappwallettxes","2");` under the
  comment "wipe transactions from wallet to create a clean slate".
- The real option is `-zapwallettxes` (`src/init.cpp:449`, read at `:1020`,
  `:2071`, `:2210`). Nothing reads the spelling with two p's.
- Effect: `-bootstrap` removes the chain data (`blocks`, `chainstate`,
  `notarisations`, `peers.dat`, `komodostate`, `signedmasks`) and leaves the
  wallet's transactions as they were.

Live result, node started with `verusd -testnet -fastload -bootstrap` at
18:53:55 UTC:

| What `-zapwallettxes` would produce | What `debug.log` shows for this start |
|---|---|
| `parameter interaction: -zapwallettxes=<mode> -> setting -rescan=1` (`src/init.cpp:1022`) | absent |
| `Zapping all transactions from wallet...` (`src/init.cpp:2072`) | absent |
| a rescan of the whole chain | `Rescanning last 609 blocks (from block 1348116)...` |
| wallet transaction count reset, then rebuilt by the rescan | `mapWallet.size() = 2039`; the previous start that morning logged `2031` |

A second `-bootstrap` start the same evening (21:17:55, see 1.6) gave the same
picture: no zap lines, `mapWallet.size() = 2039`.

The practical effect is mild: transactions newer than the snapshot stay in the
wallet and confirm again as the node catches up. The stated intent of the code
is not carried out, though.

### 1.3 The CLI cannot pass a number to `getchaintxstats`

**Checked: reproduced live (VRSCTEST).**

**Re-check, 2026-12-12:** same result. `getchaintxstats 2016` fails with the same
error (E002360); the raw JSON-RPC request with a number returns
`window_block_count` 2016 ([transcript](transcripts/1.3-getchaintxstats.txt)).

```
$ verus getchaintxstats
{ "time": 1797008285, "txcount": 3857044, … "window_block_count": 43200, … }

$ verus getchaintxstats 2016
error code: -1
error message:
JSON value is not an integer as expected
```

Cause (source): `src/rpc/client.cpp` has no parameter-conversion entry for
`getchaintxstats`, so the CLI sends `nblocks` as a string;
`src/rpc/blockchain.cpp:1142` expects an integer. A JSON-RPC client that sends
a number is unaffected: a raw request with `"params": [2016]` returned
`window_block_count` 2016 on VRSCTEST (checked 2026-12-12).

### 1.4 `definecurrency` succeeds while DeFi is disabled; the reason for the rejection is only in `debug.log`

**Checked: reproduced live (VRSCTEST).**

**Re-check, 2026-12-12:** same result. `definecurrency` returned a transaction
(E002374), `sendrawtransaction` refused it with -26 (E002375), and the reason
appeared in `debug.log` in the same second
([transcript](transcripts/1.4-definecurrency-defi-disabled.txt)).

With the notification oracle's DeFi switch set:

```
$ verus definecurrency '{"name":"wikiaudit","options":32,"proofprotocol":2,
    "idregistrationfees":0.01,"idreferrallevels":0,"preallocations":[{"wikiaudit@":1000}]}'
{ "tx": { "txid": "94b2ce08…b861", … }, "hex": "0400008085202f89…" }      <- success

$ verus sendrawtransaction 0400008085202f89…
error code: -26
error message:
16: bad-txns-failed-precheck
```

The reason appears only in `debug.log`: "All DeFi functions temporarily
disabled for security alert by notification oracle. Import rejected."
(`src/pbaas/pbaas.cpp:505-513`).

Suggestion: have `definecurrency` (and conversions through `sendcurrency`)
refuse up front with that message, or return the precheck reason in the RPC
error.

### 1.5 `clearrawmempool` reads only the first entry of its cache list

**Fixed in v1.3.0-1.** The loop now runs over `params[0].size()`
(`src/rpc/blockchain.cpp:752` at tag `v1.3.0-1`). Read in the source, not run. What
follows describes v1.3.0.

**Checked: source only.** Not run: it empties the node's mempool.

**Re-check, 2026-12-12:** still source only; the cited lines were read again and are
as described.

- `src/rpc/blockchain.cpp:754`: the loop over the cache names is
  `for (int i = 0; i < params.size(); i++)` and reads `params[0][i]`.
  `params.size()` is the number of RPC arguments (1), not the length of the
  array, so only the first name is honoured.
  `clearrawmempool '["evidence","offermap"]'` clears the evidence cache only.
- `mempool.clear()` at `:784` runs in every case. A list narrows which caches
  are cleared but the mempool is always emptied; the help reads as if the list
  selects what is cleared.

### 1.6 A freshly bootstrapped node followed a side chain from its only peer, then shut down on the 99-block reorg limit

**Checked: observed live, once, on VRSCTEST, plus source.** Not repeated on
purpose: each attempt costs a full bootstrap.

**Re-check, 2026-12-12:** not repeated. The lines quoted in the table were read
again from the node's `debug.log`
([transcript](transcripts/1.6-bootstrap-side-chain-shutdown.txt)); the source lines are unchanged.

What happened (all times UTC, 2026-12-11, from the node's `debug.log`):

| Time | Event |
|---|---|
| 20:50-21:01 | Bootstrap archive unpacked and loaded. `Loaded 0 addresses from peers.dat` (the file is removed by `-bootstrap`); `nBestHeight = 1348725`. |
| 21:02:42 | First peer connects: `/MagicBean:2.0.73/`, `blocks=1355840`. It is the only peer for the next 12 minutes. |
| 21:12:21 | `Leaving InitialBlockDownload`. |
| 21:14:27 | Tip reaches height 1355878, hash `99ad4c09...8265d`, block time 21:13:47. |
| 21:14:27 | Second peer connects: `/MagicBean:2.0.73/`, `blocks=1356535`. |
| 21:14:30 | `A block chain reorganization has been detected that would roll back 108 blocks! This is larger than the maximum of 99 blocks, and so the node is shutting down for your safety.` Fork point: height 1355770, `00000007446a...a4d9`. |

The chain served by the first peer is a side chain:

| | Height 1355771 hash | Block time of 1355771 | Tip seen |
|---|---|---|---|
| Chain the same node was on before (it had synced it live that morning) | `21c6c3c88c8ae00f71e88acbd9adb12a5f5316e3c639df690383a85a48da3836` | 07:56:44 | 1356321 at 17:32, 1356535 reported by the second peer at 21:14 |
| Chain served by the first peer | `00000005a4bac509bae47c668b68e64961514e5919aec95011fbfb0e8345c0d3` | 10:25:42 | 1355878 at 21:13:47 |

The side chain's first block was produced about two and a half hours after the
block it competes with, and it was still being extended at 21:13 (heights
1355840 to 1355878 carry block times 20:12:00 to 21:13:47).

The second bootstrap, two hours later, went through: its first peer reported
`blocks=1356656` (the main chain) and the node was at the tip, height 1356660,
four minutes after its first connection. Whether a new node survives therefore
depends on which peer answers first.

Why it matters:

- `src/main.cpp:6209-6229`: the reorg-length check in `ActivateBestChainStep`
  has no allowance for a node that has only just synced. One peer on a side
  chain more than 99 blocks long is enough to take a new or bootstrapped node
  out, although the chain with more work is available minutes later.
- Read from the code, not observed: a plain restart would meet the same reorg
  at start-up and stop again, because the side chain is still the active tip
  on disk. That was not seen here, since the restart that followed deleted the
  chain data (next point).
- With `-bootstrap` on the command line and a supervisor that restarts the
  daemon, the shutdown turns into a loop: every restart deletes the chain data
  and downloads the 7.7 GB archive again (see section 4).
- Separately, the VRSCTEST side chain itself may deserve a look: blocks were
  being added on top of height 1355770 from 10:25 onwards while the rest of
  the network was hundreds of blocks ahead, and a peer announcing the same
  `/MagicBean:2.0.73/` agent as the main-chain peer was serving it.

### 1.7 `getsaplingtree` ignores its height argument and always returns the chain tip

**Checked: reproduced live on VRSCTEST, plus source.**

**Re-check, 2026-12-12:** same result at height 1356859: all three calls returned
the tip entry (E002362 to E002364), and `getsaplingtree -1` gave "Invalid
block range for currency state" (E002365) ([transcript](transcripts/1.7-getsaplingtree.txt)).

At height 1356705:

| Call | Result |
|---|---|
| `getsaplingtree` | one entry, `"height": 1356705` (E001601) |
| `getsaplingtree 1000000` | the same entry, `"height": 1356705` (E001602) |
| `getsaplingtree "1000000,1000010,5"` | the same entry, `"height": 1356705` (E001603) |

The help says the argument is the "height or inclusive range with optional
step at which to get the Sapling tree state".

`src/rpc/pbaasrpc.cpp:13443-13446`: the argument is parsed only inside
`if (uni_get_int(params[0], -1) == -1 && params[0].isStr())`. `uni_get_int`
returns the leading number of any numeric string, so the test is false for
every height and every range, and the start and end stay at the tip
(`uni_get_int` is `atoi`, `src/pbaas/vdxf.cpp`). The only value that reaches
the range parser is a string beginning `-1`, which then fails with "Invalid
block range for currency state" (E001625). A light client asking for an older
tree state gets the current one with no error.

## 2. Defaults that can surprise or cost users

### 2.1 Identity commands pay from the whole wallet when `sourceoffunds` is left out

**Checked: reproduced live on VRSCTEST (one call, deliberately), plus source and help text.**

**Re-check, 2026-12-12:** the call without a source was not made a second time.
The transaction it produced was read back from the chain and matches the table
below: one input of 0.01125 from an address that was not named, both outputs
to the control address ([transcript](transcripts/2.1-sourceoffunds-default.txt)). The cited source
lines are unchanged.

- `registernamecommitment` (`src/rpc/pbaasrpc.cpp:15054`) and
  `registeridentity` (`:15530`) default the funding source to the wildcard
  `"*"`. `find_utxos` (`:7710-7718`) treats that as every transparent address
  and every identity the wallet can spend for.
- `updateidentity` has the same default (`:16489`); `revokeidentity`,
  `recoveridentity` and `setidentitytimelock` build their arguments and call
  it (`:16978`, `:17083`, `:17178`).
- The help for the first two says so ("if not specified, transparent wildcard
  "*" is used"). The help for the other four does not.

Why it matters: a wallet that holds funds for several identities (a service,
an agent, a shared node) pays fees from whichever coins are selected,
including coins held by other identities.

Suggestion: say it in every command's help; consider defaulting to the control
address or to the identity being changed.

Live result (evidence E001241, 23:36 UTC). The control address was a fresh
address in the same wallet with a balance of 0, and the name was unused:

```
verus -testnet registernamecommitment wikiauditnosrc <empty control address>
```

The call succeeded. The commitment transaction
`bcac35538b803ddc1e0334613b6d18c6183a53cab6477f55f39a69f8a7ee1df2` has:

| | Value | Address |
|---|---|---|
| Input | 0.01125 | an unrelated R-address elsewhere in the wallet |
| Output 0 (commitment) | 0 | the control address |
| Output 1 (change) | 0.01115 | the control address |

Two things follow:

1. The wildcard default is real: the fee came from an address that was never
   named in the command.
2. **The change did not go back where it came from. It went to the control
   address.** `src/rpc/pbaasrpc.cpp:15201-15221`: with no source given, the
   change is sent to the control address whenever the wallet holds its key (or
   can spend for it, if it is an identity). Whatever coin the wallet selects
   is moved there in full, less the fee. Here that was 0.011 test coins; with
   a large UTXO selected it would be that whole amount. The help mentions the
   wildcard and says nothing about where the change goes.

Not tested: a control address the wallet does not hold. The code sets no
change address in that case.

### 2.2 `makeoffer` silently ignores an `expiryheight` at or below the default

**Checked: reproduced live on VRSCTEST, plus source.**

**Re-check, 2026-12-12:** same result. At height 1356862 an offer with
`expiryheight` 1000 was accepted without a warning (E002433) and showed
`blockexpiry` 1356883; one with tip + 200 kept 1357062 (E002435)
([transcript](transcripts/2.2-makeoffer-expiryheight.txt)).

`src/rpc/pbaasrpc.cpp:8132-8136`: the value is used only if it is greater than
the transaction's default expiry (current height + 20). A lower or past height
is ignored without a message, and the offer expires after about 20 blocks.

| Height at call | `expiryheight` passed | Result | `blockexpiry` in `getoffers` |
|---|---|---|---|
| 1356683 | 1000 (far in the past) | accepted, no warning (E001264) | 1356704 |
| 1356686 | 1356886 (tip + 200) | accepted (E001311) | 1356886 |

### 2.3 An identity or i-address in `primaryaddresses` is silently dropped

**Checked: reproduced live on VRSCTEST (`returntx` true, nothing sent), plus source.**

**Re-check, 2026-12-12:** same result: with `minimumsignatures` 1 the i-address is
dropped (E002366); with 2 the call fails with "Invalid JSON ID parameter"
(E002368) ([transcript](transcripts/2.3-primaryaddresses.txt)).

`src/key_io.cpp:818-826` keeps only public-key and key-hash destinations.
Other entries vanish. Suggestion: refuse the request with a message that names
the entry.

| `primaryaddresses` passed | `minimumsignatures` | Result |
|---|---|---|
| one R-address and one i-address | 1 | Transaction built; decoded identity has the R-address only (E001235) |
| the same two | 2 | `error code: -8`, `Invalid JSON ID parameter` (E001237): one address is left, fewer than the signatures required, and the message does not say why |

### 2.4 `setgenerate` thread count and staking switch interact in ways the help does not describe

**Checked: source only.** Not run: it changes the mining state of a node other
people use.

**Re-check, 2026-12-12:** still source only; the cited lines were read again and are
as described.

`src/rpc/mining.cpp:348-382`, `src/init.cpp:2394-2398`,
`src/miner.cpp:4898-4971`:

- `setgenerate true N` (N > 0) sets mining threads and does not turn staking on.
- `setgenerate true 0` turns staking on and keeps any thread count stored
  earlier, so after `setgenerate true 4` it does not stop mining.
- `setgenerate true` with no count reuses the stored count: 0 on a default
  daemon (staking only), all cores if started with `-gen`.
- At start-up only `-mint` turns staking on; `gen=1` with `genproclimit=0`
  starts neither.

The help says "setgenerate true with 0 genproclimit turns on staking" and
nothing about the rest. Community guides had it wrong in several directions.

### 2.5 `makeoffer` with `returntx` true still broadcasts a transaction

**Checked: reproduced live on VRSCTEST, plus source.**

**Re-check, 2026-12-12:** same result. `makeoffer ... true` returned `signstatus`
and `hex` (E002482), and the transaction that hex spends,
`caef493dabb1c7407ab263ca51e33f4cf0794640f4ad7daf79b16445f9c1f021`, was in the
mempool straight afterwards and confirmed; it moves the offered 0.02 into its
own output. `takeoffer` with `returntx` true broadcast nothing (E002473)
([transcript](transcripts/2.5-makeoffer-returntx.txt)).

`src/rpc/pbaasrpc.cpp:8608-8626`: the preparatory transaction that commits the
offered funds is added to the mempool and relayed before the `returntx` branch
at `:8631`. The help says `returntx` "returns a transaction waiting for taker
completion instead of posting". A caller who uses it as a dry run has already
moved the offered funds.

Live result (E001260): `makeoffer <address> '{... "offer":{"currency":"VRSCTEST","amount":0.5}, "for":{identity} }' true`
returned `{"signstatus": "complete", "hex": "..."}`. A new transaction was in
the mempool straight afterwards,
`352f9c3a0bf24bd23edb9c50645a44183efcb0180b0293e7c774f26cd91c95be`, moving
0.5 from the funding address into a commitment output (plus change). It
confirmed and was still unspent eight blocks later; nothing returns it
automatically. How it is reclaimed was not tested here.

`takeoffer` behaves as the help says: with `returntx` true it returned the
transaction and nothing new appeared in the mempool (E001323).

### 2.6 A non-hex string inside a `contentmultimap` array is dropped without an error

**Checked: reproduced live on VRSCTEST (`returntx` true, decoded), plus source.**

**Re-check, 2026-12-12:** same three results (E002369, E002371, E002373)
([transcript](transcripts/2.6-contentmultimap-nonhex.txt)).

| `contentmultimap` value passed for one key | Result |
|---|---|
| `"abcd"` (lone hex string) | stored as `["abcd"]` (E001380) |
| `["Alice"]` (array, not hex) | call succeeds; the decoded identity has `"contentmultimap": {}` (E001383) |
| `"Alice"` (lone string, not hex) | `error code: -8`, `Invalid JSON ID parameter` (E001385) |

`src/key_io.cpp:1255-1256`: inside an array a string is used only
`if (oneValue.isStr() && IsHex(...))`; anything else that is not an object is
skipped. A user who passes plain text in the array form gets a transaction id
and an identity with no data. Suggestion: refuse it, as the lone-string form
already does, with a message that names the key.

### 2.7 `recoveridentity` without the authority fields resets revocation and recovery to the identity itself

**Checked: reproduced live on VRSCTEST.**

**Re-check, 2026-12-12:** same result. The test identity was revoked and recovered
with the minimal JSON (E002507): both authorities became the identity itself,
and a second revoke failed with the message below (E002512). After the
authorities were put back, a revoke and a recovery that names both kept them
(E002543) ([transcript](transcripts/2.7-recoveridentity-authorities.txt)).

A test identity had a separate revocation authority and a separate recovery
authority. It was revoked, then recovered with the minimal JSON that guides
show:

```
recoveridentity '{"name":"<id>","primaryaddresses":["<new R-address>"]}'
```

| | Revocation authority | Recovery authority |
|---|---|---|
| Before the revoke | another identity | a third identity |
| After the recovery (E001728) | the identity itself | the identity itself |

A second `revokeidentity` then fails with "Identity's recovery authority is
itself; revoking would make it irrecoverable" (E001776). `updateidentity`
behaves differently: fields left out keep their current values (E001250).
The same identity, revoked again later and recovered with both authorities
named in the JSON, kept them (E002040).

Why it matters: the reason for separate authorities is to survive a key
compromise. A recovery that follows the short form silently removes that
protection, and the owner only finds out at the next emergency. Suggestion:
keep the existing authorities when the recovery JSON does not name them, or say
so in the help text.

## 3. Help text that does not match the code

**Re-check, 2026-12-12:** every row marked "Reproduced live" was run again and
gave the same result ([transcript](transcripts/3-help-text-mismatches.txt);
rows 3.11 and 3.19 are in the transcripts for 2.2 and 2.5, row 3.12 in the two
for section 4). Rows 3.13 to 3.18 are still source only; their source lines and
help text were read again and are as described.

| # | Command | Help says | Actual | Checked |
|---|---|---|---|---|
| 3.1 | `getcurrencyconverters` | Example: `getcurrencyconverters '["currency1","currency2",...]'` | `getcurrencyconverters '["VRSCTEST","USD"]'` → error -32602 "Invalid first currency". Separate arguments work: `getcurrencyconverters "VRSCTEST" "USD"` | Reproduced live |
| 3.2 | `registernamecommitment` | A commitment for a name that exists "may succeed, but will never be able to be used" | Refused: error -8 "Identity already exists." (`src/rpc/pbaasrpc.cpp:15047-15050`) | Reproduced live |
| 3.3 | `decodescript` | Result has `asm` and `hex` | Neither is returned. A P2PKH script gives `type`, `spendableoutput`, `reqSigs`, `addresses`, `p2sh` | Reproduced live |
| 3.4 | `getmininginfo` | Result has `localsolps`, `networksolps` | A VerusHash chain returns `localhashps`, `networkhashps` (`src/rpc/mining.cpp:522-529`) | Reproduced live |
| 3.5 | `getimports`, `getpendingtransfers` | `chainname` is "optional … no parameter returns current chain in daemon" | A call with no argument returns error -1 and the usage text (`src/rpc/pbaasrpc.cpp:3710`, `:3265`) | Reproduced live (mainnet) |
| 3.6 | `getlaunchinfo` | Result fields `txid`, `voutnum`, `transactionproof` | `getlaunchinfo vARRR` returns `currencydefinition`, `notarizationtxid`, `notarizationvoutnum`, `notarizationproof`, `exporttxid`, `exportvoutnum`, `exportproof`, `launchnotarization`, `notarynotarization` (`src/rpc/pbaasrpc.cpp:5225-5241`) | Reproduced live (mainnet) |
| 3.7 | `getnewaddress` and the other account arguments | Any string other than `""` "will result in an error" | `getnewaddress mining` returns an address; the check in `AccountFromValue` is commented out (`src/wallet/rpcwallet.cpp:130-136`) | Reproduced live, twice (the second run is E001911, `getnewaddress "label"`) |
| 3.8 | `help walletpassphrase`, `walletlock`, `walletpassphrasechange` | "help: unknown command: walletpassphrase" on an unencrypted wallet | The commands are registered (`src/rpc/server.cpp:388-390`); `help` hides them until the wallet is encrypted, so the listing shows 200 commands | Reproduced live for the message; source for the rest |
| 3.9 | `getcurrencytrust` | The currency list is "optional" | Exactly one argument is required (`src/rpc/pbaasrpc.cpp:18537`); pass `'[]'` for all | Reproduced live: no argument gives error -1 and the usage text (E001228); `'[]'` returns `setratings` and `currencytrustmode` (E001229) |
| 3.10 | `signdata` | Usage block names the field `mmrhash` | The code reads `mmrhashtype` (`src/wallet/rpcwallet.cpp:1377`); the argument list lower in the same help has it right | Reproduced live: `"mmrhash":"keccak256"` is ignored and the result says `blake2b` (E001233); `"mmrhashtype":"keccak256"` is honoured (E001234) |
| 3.11 | `takeoffer` | Result key `hextx` | The code returns `tx` (with optional `errors`) or `txid`, plus `fee` (`src/rpc/pbaasrpc.cpp:9862`) | Reproduced live: `{"fee", "txid"}` when sent (E001287, E001325), `{"fee", "tx"}` with `returntx` true (E001323) |
| 3.12 | `updateidentity` | Nothing about content being replaced | `contentmultimap` is always cleared first (`src/rpc/pbaasrpc.cpp:16199-16206`); with `returntx` true and no `feeoffer`, no fee is calculated (`:16697-16698`) | Reproduced live: see section 4 for the content; with `returntx` true and `feeoffer` 0 the transaction has one input and one output, no fee input (E001244) |
| 3.13 | `getidentitieswithaddress` | `unspent` "default=false" | The code defaults it to true (`src/rpc/pbaasrpc.cpp:18075`); the recovery and revocation variants default to false | Source only (needs `-idindex=1`) |
| 3.14 | `sendcurrency` | `minconf` "default=1" | Starts at 0 (`src/rpc/pbaasrpc.cpp:11187`); raised to 1 only when the source is a z-address (`:12978`) | Source only |
| 3.15 | `definecurrency` | `notarizationprotocol`: "if 2, currency can be minted by whoever controls the ID" (the `proofprotocol` text repeated) | 1 = auto-notarization, 2 = notary confirmation, 3 = chain identity controls notarization (`src/pbaas/crosschainrpc.h:592-597`) | Source and help |
| 3.16 | `definecurrency` | `idregistrationfees`, `idreferrallevels` are "required" | Both have defaults (100 and 3) | Source only |
| 3.17 | `processupgradedata` | Field `activationtime` | The code reads `activationtargettime` (`src/pbaas/pbaas.cpp:7352`) | Source only |
| 3.18 | `getblockhashes` | `options` is "required" | Two or three arguments are accepted | Source only |
| 3.19 | `makeoffer` | Result is `txid`, or `hex` "if hex is requested" | Sent: `txid`, `postingfee`, `oprettxid`; also `closefee` in the one run that offered an identity. With `returntx` true: `signstatus`, `hex` | Reproduced live (E001264, E001311, E001260) |
| 3.20 | `getnotarizationproofs` | Result is an object `{"evidence": [...]}` | A plain array with one object per challenge request, for example `[{"error": "Challenge request must include valid JSON CNotaryEvidence object to start from"}]` (`src/rpc/pbaasrpc.cpp:6052-6057`) | Reproduced live (E001505) |
| 3.21 | `getidentitycontent` | `vdxfkey` and `keepdeleted` are separate optional arguments; `vdxfkey` reads as a filter on the key | `keepdeleted` (7th) cannot be used without a valid i-address as `vdxfkey` (6th): an empty string gives "vdxfkey parameter must be a valid i-address" (`src/rpc/pbaasrpc.cpp:17708-17716`), so there is no way to list everything including deleted values. `vdxfkey` selects the updates that carry that key and returns every key in those updates: asking for key B returned values of key A written in the same update | Reproduced live (E001477, E001478, E001531) |

## 4. Behaviour worth documenting upstream (not bugs)

**Re-check, 2026-12-12:** every item marked "Reproduced live" was run again
and gave the same result. Transcripts:
[short checks](transcripts/4-behaviour-notes.txt),
[content map and removal](transcripts/4-content-map-and-removal.txt),
[revoked identity](transcripts/4-revoked-identity.txt),
[unlock delay](transcripts/4-timelock-unlock-delay.txt),
[absolute lock](transcripts/4-timelock-absolute.txt),
[maximum supply](transcripts/4-maximum-supply.txt). The source-only notes
(`MIN_RESERVE_RATIO`, `notarizationreward`, `-enablefileencryption` not being
registered) were read again and are as described.

- **A default identity cannot be revoked.** *Reproduced live:*
  `revokeidentity "wikiaudit@" true false 0.0001 <address>` → error -8
  "Identity's recovery authority is itself; revoking would make it
  irrecoverable" (`src/rpc/pbaasrpc.cpp:17068-17071`). The help for
  `revokeidentity` does not mention it, and identities are their own revocation
  and recovery authority by default.
- **The `namereservation` from `registernamecommitment` now always carries
  `version`,** root identities included. Guides that build the object by hand
  without `version` fail with "Invalid commitment salt or referral ID", because
  the object is then parsed as the old form
  (`src/rpc/pbaasrpc.cpp:15304-15316`). *Reproduced live* for the output shape;
  source for the failure.
- **`updateidentity` always starts from an empty `contentmultimap`**
  (`src/rpc/pbaasrpc.cpp:16199-16206`): the new identity state holds only the
  content passed in that update. *Reproduced live* on a test identity: an
  update that wrote one value under a key (E001246), then an update of
  `{"name": ...}` alone (E001252). `getidentity` afterwards shows
  `"contentmultimap": {}`; `getidentitycontent` still returns the value
  (E001256), so the data stays in the history and leaves the current state. A public
  mainnet identity's history shows content keys appearing and disappearing
  between updates, which fits.
- **Content removal has no documented RPC form.** There is no
  `contentmultimapremove` field (0 matches in `src`); a removal is a
  `contentmultimap` entry under `vrsc::identity.multimapremove`
  (`src/key_io.cpp:1259-1283`). The `updateidentity` help does not describe
  it. Community guides describe a top-level field, which the daemon ignores
  without an error (*reproduced live*, E001386: the built identity equals one
  with no content), and because of the previous point the call still looks as
  if it cleared the map. The working form, *reproduced live* on a test
  identity:

  ```
  {"contentmultimap": {"i5Zkx5Z7tEfh42xtKfwbJ5LgEWE9rEgpFY": [
      {"i5Zkx5Z7tEfh42xtKfwbJ5LgEWE9rEgpFY":
          {"version": 1, "action": 3, "entrykey": "<key i-address>"}}]}}
  ```

  | Action | Observed in `getidentitycontent` | Evidence |
  |---|---|---|
  | 3, with `entrykey` | the key and its value disappear; `keepdeleted` true shows them again | E001489, E001530, E001534 |
  | 1, with `entrykey` and `valuehash` | of two equal values, the first is removed | E001549, E001573 |
  | 2, with `entrykey` and `valuehash` | both equal values are removed | E001579, E001592 |
  | 4 | every earlier value disappears; a value written after it is the only one shown; `keepdeleted` true shows all of them | E001594, E001687, E001695 |

  Two things a user cannot find out from the help: raw hex under the removal
  key is refused with "Invalid JSON ID parameter" (E001372), and `valuehash`
  is not a plain SHA-256 of the value. It is the `hash` that
  `signdata '{"address": "<id>", "messagehex": "<value hex>", "hashtype": "blake2b"}'`
  returns (`src/pbaas/identity.cpp:553-560`; that value was used in E001549
  and matched).
- **Referral payouts on a root identity.** *Reproduced live* (VRSCTEST,
  registration `e91a30e6289765d11be9468e99fa68d3e40a25ce748fe63483add2e191f2bd23`):
  the registrant pays 80; 20 goes to the referrer, 20 to the referrer's own
  referrer, 40 is the fee.
- **`-enablefileencryption` is undocumented.** `signdata` with `filename`
  (`src/wallet/rpcwallet.cpp:1220`) and the file commands in
  `src/rpc/misc.cpp:719`, `:728` refuse to read any file unless the daemon was
  started with it. The option is not registered in `src/init.cpp`, so `-help`
  does not list it, and the error ("Cannot read file: <path> for data output";
  *reproduced live*) does not name it.
- **`minerids`, `notaries` and `refundfailedlaunch` are gone.** *Reproduced
  live:* `help minerids` → "help: unknown command: minerids". If intended, a
  line in the release notes would help downstream documentation.
- **`README.md` in the repository is stale.** It names VerusHash 2.0 and old
  reward figures, and gives a maximum supply of 83,540,184 VRSC that the audit
  could not reproduce from the v1.3.0 emission code (a sum over the mainnet
  eras gives about 84.5 million). One of the two numbers needs a source.
- **Two different `MIN_RESERVE_RATIO` constants.**
  `src/pbaas/crosschainrpc.h:538` has 5%, `src/pbaas/reserves.h:1410` has 1%
  with the comment "we will not start a chain with less than 1% reserve
  ratio". *Source only.*
- **`definecurrency` field `notarizationreward`** appears in older examples;
  no source file reads it (0 matches in `src`).

- **An unlock request waits the delay plus the transaction expiry window.**
  *Reproduced live:* an identity locked with `setunlockdelay` 3 was sent
  `setidentitytimelock '{"unlockatblock": <current height>}'` at tip 1356733
  (E001965). The number passed is not used: the identity then showed
  `timelock: 1356757`, the unlock transaction's expiry height (next height
  + 20) plus the delay (`CIdentity::Unlock`, `src/pbaas/identity.h:662-682`).
  Sending was refused until that height had passed and worked after it
  (E001969, E002120). The help text says the unlock "will still require
  waiting for the specified unlock delay"; the extra 20 or so blocks are not
  mentioned. On an identity that is not delay-locked the same field sets an
  absolute lock and a height inside the expiry window is refused, with a clear
  message (E001827 accepted at tip + 25).
- **`updateidentity` with `returntx` true returns a transaction with no fee.**
  *Reproduced live* (E002135, decoded in E002136): with `feeoffer` 0 or
  absent, the returned hex has one signed input (the identity) and one
  output of value 0. The fee is only calculated when `returntx` is false
  (`src/rpc/pbaasrpc.cpp:16697-16741`), so a caller who wants a returned
  transaction that can be relayed has to pass a `feeoffer`. The help text
  does not say so. `revokeidentity`, `recoveridentity` and
  `setidentitytimelock` pass their arguments on to `updateidentity`, so the
  same should hold for them (read from the code, not checked live).
- **A revoked identity: misleading send error, and updates are accepted.**
  *Reproduced live.* `sendcurrency` from a revoked identity that holds coins
  returns an opid, and the operation fails with -6 "Could not find enough
  UTXOs without shielding requirements to spend." (E002324, E002326). A
  message that names the revocation would save users a support question; a
  locked identity already gets "Cannot send currency from a locked
  identity". Separately, a no-change `updateidentity` signed by the primary
  key of the revoked identity was mined and the identity stayed revoked
  (E002327, block 1356783). Probably intended, but the help text does not say
  what a revoked identity may still update.
- **Question: which maximum supply is right?** `README.md` says "Max Supply:
  83,540,184 VRSC". *Reproduced live* on mainnet with `getblocksubsidy` at 24
  heights (E002185 to E002208): a linear ramp from near 0 to 384 over blocks 1
  to 10,079; 384 from 10,080; 192 from 53,280; 96 from 96,480; 48 from
  139,680; 24 from 182,880; 12 from 1,278,000; then a halving every 1,051,920
  blocks. Adding that schedule up gives about 84,568,000 VRSC, roughly
  1,028,000 more than the README figure. The audit did not find where the
  difference comes from (burned coins, a different reading of the first era,
  or a figure that predates a parameter change). The wiki keeps 83,540,184 and
  calls it the published figure; a one-line confirmation of the right number
  and how it is derived would let it say more.
- **`-bootstrap` is not a one-time switch.** It removes the chain data and
  downloads the archive on every start that carries it
  (`src/init.cpp:1688-1710`). Left in a service definition with automatic
  restart, any daemon exit repeats the whole download. Observed on VRSCTEST on
  2026-12-11: the shutdown in 1.6 at 21:14:30 was followed by an automatic
  restart at 21:17:55 that deleted a chain synced three minutes earlier. The
  help text for the option could say that it must be removed after the first
  start.

## 5. What was checked, and when

- **First pass, 2026-12-11 and 12.** Items were found while the wiki's examples
  were run, and each was then checked on VRSCTEST against the reading of the
  source. The evidence ids (E...) in the text refer to the audit's call log,
  which holds the full command and output of every call and can be supplied
  on request.
- **Re-check, 2026-12-12, 02:36 to 03:20 UTC.** Every item was gone through
  again: live items were run again, source-only items were read again in the
  v1.3.0 checkout, and the three that could not sensibly be repeated (1.2,
  1.6, 2.1) were confirmed from the node's log and from the chain. Every
  result matched the first pass. The commands and output are in
  [`transcripts/`](transcripts/). Item 1.1 was run last and froze the node
  again; the node was restarted 75 minutes later.

Still source only, with the reason given in each item: 1.5, 2.4 and rows
3.13 to 3.18.
