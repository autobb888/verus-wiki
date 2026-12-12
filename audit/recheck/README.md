# Re-check scripts for the core-developer findings

These scripts run every live check behind `audit/verus-v1.3.0-findings/` on the
VRSCTEST node and write one transcript per item. They were used for the
re-check on v1.3.0 (2026-12-12) and again on v1.3.0-1 the same day. Run them
again after each daemon release, and once DeFi is back.

## Run

```bash
audit/recheck/run_all.sh
```

About 45 minutes, most of it waiting for testnet blocks (the unlock-delay
flow waits about 25 blocks). Transcripts go to `audit/recheck/out/<UTC date>/`
(git-ignored), or to `$RECHECK_OUT` if that is set. `summary.log` in the same
folder has one PASS or FAIL line per check. To keep a run, copy the folder
next to the earlier ones, for example
`audit/verus-v1.3.0-findings/<version>/transcripts/`.

A PASS means the daemon still behaves as the finding describes. A FAIL means
the behaviour changed: read the transcript, it may be a fix.

| Script | Items | Changes on chain |
|---|---|---|
| `quick_a.py` | 1.3, 1.7, 2.3, 2.6 | Nothing (`returntx` true only) |
| `quick_b.py` | 1.4, rows 3.1 to 3.10, 3.20, 3.21, single-call notes of section 4 | One name commitment, one new wallet address |
| `flow_offers.py` | 2.2, 2.5, 3.11, 3.19 | Two offers; 0.02 VRSCTEST stays locked in a funding output |
| `flow_revoke_recover.py` | 2.7, revoked-identity notes, absolute time lock | Revokes and recovers `wikiaudit3@` twice, then locks it for 25 blocks |
| `flow_content_map.py` | Content map and removal notes | Nine updates of `wikiaudit@` |
| `flow_unlock_delay.py` | Unlock-delay note | Locks and unlocks `wikiauditnosrc@` |
| `converters.py` | 1.1 | Nothing. Always last |

## Rules these scripts keep

- They touch only the test identities and addresses in `audit/fixtures.md`,
  and every call goes through `audit/vrsc.py`, so the wrapper's rules apply.
- `converters.py` calls the daemon directly, because the wrapper refuses
  `getcurrencyconverters` with `amount` and no `slippage`. It stops at once on
  a node that reports v1.3.0, where that call freezes the daemon.
- Run the flows one after another, not in parallel: they share the funding
  address. `makeoffer` and `takeoffer` send straight to the mempool, and a
  second command sent within a few seconds can pick a coin that was just
  spent ("bad-txns-inputs-spent").

## Not covered

Items 1.2, 1.5, 1.6, 2.1, 2.4 and rows 3.13 to 3.18 are checked by reading the
source; the reasons are in `findings.md`. The maximum-supply question uses
mainnet `getblocksubsidy` samples and is not scripted here.

`quick_b.py` expects DeFi to be disabled (item 1.4). Once DeFi is live that one
check will report FAIL; that is the signal to start on `audit/defi-retest.md`.
