# Verus v1.3.0 facts sheet

Captured 2026-12-11. Every row cites its evidence. `E…` ids are wrapper call-log
ids; `src/…` paths are in VerusCoin at tag `v1.3.0` (commit `b77518fc`, checked
out at `audit/.cache/VerusCoin`); `help/…` and `release-notes/…` are in this
folder. A fact with no evidence is written as **unknown**.

## Versions

| Fact | Value | Evidence |
|---|---|---|
| Current daemon release | v1.3.0-1, published 2026-12-12 (v1.3.0 was published 2026-12-02). The wiki's command pages were checked on v1.3.0; what v1.3.0-1 changes is in `audit/verus-v1.3.0-findings/v1.3.0-1/README.md` | `release-notes/veruscoin-v1.3.0.md`; `release-notes/veruscoin-v1.3.0-1.md`; tag `v1.3.0-1` = commit `8c6b11a0` |
| `getinfo.VRSCversion` | `"1.3.0"` on v1.3.0; `"1.3.0-1"` on v1.3.0-1 (testnet and mainnet nodes, 2026-12-12). `version` (2000753), `protocolversion` and the subversion are the same in both | E000209, E000212, E002882; `src/version.h:39` |
| `getinfo.version` | `2000753` | E000209 |
| `getinfo.protocolversion` | `170010` | E000209 |
| Network subversion | `/MagicBean:2.0.7-3/` | E000218 (`getdeprecationinfo`) |
| Upgrade status | Mandatory. Nodes had to be on v1.3 by 2026-12-04 19:00 UTC to stay connected | `release-notes/veruscoin-v1.3.0.md` |
| Upgrade status, v1.3.0-1 | Mandatory per its release notes: "activation and beginning of restoration" on all chains 2026-12-17 19:00 UTC, nodes not upgraded by then are paused by the notification oracle. That date is from the notes, not from a constant in the source | `release-notes/veruscoin-v1.3.0-1.md` |
| When DeFi returns | **Community-reported by the wiki owner on 2026-12-13, not in the release notes or the source:** the balance adjustments ("rebalance") run on 2026-12-18 and DeFi is switched back on once the core developers have checked the result; expected 2026-12-18, possibly 2026-12-19. The source allows the cleanup window to stay open until 2026-12-23 19:00 UTC and lets the oracle close it earlier (`BridgeCleanupWindowClosedKey`). The restoration sequence is a comment in `src/txdb.cpp` (lines 722-744 at v1.3.0-1), which speaks of a "restitution currency"; no source names a new basket or token | owner, 2026-12-13; `src/coins.cpp:119-125`, `src/pbaas/crosschainrpc.h:1937-1938`, `src/txdb.cpp:722-760` at tag `v1.3.0-1` |
| Daemon memory on v1.3.0-1 | Release notes: about half or less. Seen on this host on 2026-12-13 (`docker stats`): testnet node 342 MiB, mainnet node 1.14 GiB. No measurement of v1.3.0 was taken to compare | `release-notes/veruscoin-v1.3.0-1.md`; `docker stats`, 2026-12-13 |
| Previous releases since the wiki's v1.2.14-2 | v1.2.17-6 (2026-08-23), v1.2.18 (2026-09-17), then v1.3.0 | GitHub releases list, retrieved 2026-12-11 |
| Verus Mobile current release | v1.1.1, published 2026-11-15 | `release-notes/verus-mobile-v1.1.1.md` |

## Hash algorithm

| Fact | Value | Evidence |
|---|---|---|
| Name of the new algorithm | **VerusHash 2.3**, block solution version 9 | `src/crypto/verus_clhash.h:76` (`SOLUTION_VERUSHHASH_V2_3 = 9`); `src/pbaas/crosschainrpc.h:1933` (comment: "VerusHash 2.3 (solution version 9)") |
| Activation | 2026-12-04 19:00:00 UTC (`1796410800`), same moment the second cleanup window opens | `src/pbaas/crosschainrpc.h:1930,1933` |
| Activation is by time, not height | yes | same lines |
| Why it changed | A fast path through VerusHash 2.2 was being exploited by staging PoW operations | `release-notes/veruscoin-v1.3.0.md`, "Block Hash Algorithm" |
| Live on testnet now | yes; block 1356286 has solution version 9 | E000216, E000217 |
| Miner support | "implemented in CC miner and other public miners", pool software, and the JavaScript libraries | release notes, same section |
| VerusHash 2.2 | solution version 4 (`ACTIVATE_VERUSHASH2_2 = SOLUTION_VERUSV5`); superseded | `src/primitives/solutiondata.h:30,42` |

The release notes do not use the name "2.3"; the source does.

## Fees and chain parameters (identical on VRSC and VRSCTEST)

| Fact | Value | Evidence |
|---|---|---|
| Root identity registration | 100 | E000210 (VRSCTEST), E000213 (VRSC) |
| Referral levels | 3 | same |
| Currency registration | 200 | same |
| PBaaS system registration | 10,000 | same |
| Currency import fee | 100 | same |
| Identity import fee | 0.02 | same |
| Transaction import / export fee | 0.01 / 0.01 | same |
| Block time | 60 seconds | same |
| Default `paytxfee` / `relayfee` | 0.0001 / 0.000001 | E000209 |
| VRSC chain id | `i5w5MuNik5NtLcYmNzcvaoixooEebB6MGV` | E000213 |
| VRSCTEST chain id | `iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq` | E000210 |

## DeFi, bridge and limits (time-sensitive: write as "as of v1.3.0, December 2026")

| Fact | Value | Evidence |
|---|---|---|
| Cause | Ethereum bridge exploit, 2026-05-17 | `src/pbaas/crosschainrpc.h:1924` (comment) |
| First cleanup window | 2026-07-07 17:00 UTC to 2026-07-09 18:00 UTC | `src/pbaas/crosschainrpc.h:1925-1927` |
| Second cleanup window | 2026-12-04 19:00 UTC to 2026-12-18 19:00 UTC in v1.3.0; the end is 2026-12-23 19:00 UTC (`1798052400`) in v1.3.0-1 | `src/pbaas/crosschainrpc.h:1930-1931` (v1.3.0), `:1938` (v1.3.0-1) |
| DeFi status at v1.3.0 | Not fully re-enabled. v1.3.0 secures the protocol "to enable the upgraded DeFi cleanup processes"; "there may be one more critical, non-mandatory release before DeFi is fully re-enabled" | release notes, "Security" |
| Bridge contract upgrade | Not yet voted. v1.3.0 "does not include the specific hash required to vote"; an announcement or minor release will follow | release notes, "Verus Ethereum Bridge Contract Update" |
| Conversion algorithm | New iterative conversion closes the gap between conversion price and via price; active after the cleanup window opens | release notes, "DeFi Advances" |
| Max reserve currencies per basket | 20 in v1.3.0 source (was 10). Release notes: allowed for "new currency definitions after the cleanup window closes" | `src/pbaas/reserves.h:1414`, `src/pbaas/crosschainrpc.h:537`; release notes, "DeFi Advances" |
| Does a currency definition succeed on testnet right now | **No.** `definecurrency` builds the transaction, but broadcasting it fails with `16: bad-txns-failed-precheck`; the daemon log says "All DeFi functions temporarily disabled for security alert by notification oracle. Import rejected." This applied to a plain centralized token (`options` 32, `proofprotocol` 2), not just baskets. Tested 2026-12-11 at VRSCTEST height ~1356302 | E000655 (definition built), E000660 (broadcast rejected); `src/pbaas/pbaas.cpp:505-513` (imports), `:1533-1536` (exports) |
| What the switch is | A notification-oracle upgrade key (`DisableDeFiKey`). While it is active, every transaction with a cross-chain import or export output is rejected, which includes currency launches and conversions | `src/pbaas/pbaas.cpp:505`, `:7475-7513` |
| What still works on testnet while DeFi is disabled | Identity registration, plain transfers (`sendcurrency` of VRSCTEST to addresses and identities) | E000314, E000334, E000425 |
| `definecurrency` return value | `{"tx": {…decoded…}, "hex": "…"}`. No top-level `txid`; the id is `tx.txid`. Nothing is broadcast until `sendrawtransaction` | E000655 |
| Cost of a token definition (from the built transaction) | Identity paid 200 of its 250: 100 as a reserve deposit output and 100 as fee; 50 returned to the identity | E000655 |

## Commands

| Fact | Value | Evidence |
|---|---|---|
| Commands listed by `help` | 200 | `commands.txt`, `help-categories.txt` |
| In daemon, no wiki entry (before the audit) | `generateadjustmentreport`, `getmemoryinfo`, `zcsamplejoinsplit`. (`getmemoryinfo` added to `control.md` in the audit.) | `commands.txt` vs `docs/command-reference/` headings |
| In wiki, unknown to daemon | `minerids`, `notaries`, `refundfailedlaunch` (`help <cmd>` → "unknown command") | checked 2026-12-11 |
| `minerids`, `notaries` | Only an argument-conversion entry remains in the client; no server command is registered | `src/rpc/client.cpp:1800-1801`; no match elsewhere in `src/rpc`, `src/wallet` |
| `refundfailedlaunch` | No occurrence in `src/rpc` or `src/wallet` | grep at `v1.3.0` |
| `registernamecommitment` with no `sourceoffunds` | Uses the transparent wildcard `*`: any R-address and any identity the wallet can spend for may fund it | `help/registernamecommitment.txt`; `src/rpc/pbaasrpc.cpp:15054`, `:7718` |
| `registeridentity` with no `sourceoffunds` | Same wildcard default | `help/registeridentity.txt`; `src/rpc/pbaasrpc.cpp` (`registeridentity`, "wildCardTransparentAddress = true") |
| Wildcards accepted by `sendcurrency` | `*`, `R*`, `i*` | `help/sendcurrency.txt` |
| `getidentitieswithaddress` / `…withrecovery` / `…withrevocation` | Need the daemon started with `-idindex=1`; otherwise error -32602 | live error 2026-12-11; this audit's daemon runs without the flag |
| Not verified live in this audit | Everything in the `never` class of `audit/policy.json`, and anything needing a wildcard | `audit/policy.json` |

## Verus Mobile v1.1.1 (from release notes only; the app is not tested here)

| Fact | Evidence |
|---|---|
| VerusIDs can be registered in the app: guided name commitment and registration, with sub-identities, referral discounts, automatic private address setup, saved progress | `release-notes/verus-mobile-v1.1.1.md` |
| In-app identity updates: controlling addresses, required signatures, recovery and revocation authorities, private address | same |
| Identity transfer, optionally with the funds it holds, including transfer to another VerusID | same |
| Link identities page discovers and links several identities at once | same |

## Open items

- Why `minerids`, `notaries`, `refundfailedlaunch` were documented at all (possibly from older help text) is **unknown**; the wiki should not list them as available in v1.3.0.
- Mainnet block subsidy, halving schedule and supply figures are not captured here; settle per page from `getblocksubsidy` and source.

## Mining, staking and rewards (established during the audit)

| Fact | Value | Evidence |
|---|---|---|
| Staking maturity | A UTXO needs 150 confirmations to stake | `src/komodo_globals.h:92`, `src/wallet/wallet.cpp:1946` |
| `setgenerate true` (no thread count) | Turns staking on and reuses the daemon's stored thread count. The stored count is 0 on a daemon started without `-gen` / `-genproclimit`, so the result is staking only. It is non-zero after `-gen` (all cores), `-genproclimit=N` or an earlier `setgenerate true N` | `src/init.cpp:2396`, `src/rpc/mining.cpp:348,360,379`, `src/miner.cpp:4935`; `getmininginfo` shows `"genproclimit": 0` on the audit daemon (E000211). Source only: not run |
| `setgenerate true 0` | Turns staking on; does not reset a stored thread count. `setgenerate false` resets it to 0 | `src/rpc/mining.cpp:350-375`. Source only |
| `setgenerate true N` (N > 0) | Sets N mining threads; does not itself turn staking on | same. Source only |
| `setgenerate` on regtest | Refused: "Use the generate method instead of setgenerate on this network" | `src/rpc/mining.cpp:342` |
| Block reward now | 3 per block on VRSC (since block 3,381,840) and on VRSCTEST (since block 1,051,924) | `getblocksubsidy` on both networks, re-run in review |
| Next VRSC halving | Block 4,433,760 (3 → 1.5). Mainnet tip was 4,360,307 on 2026-12-11 | `getblocksubsidy 4433759` / `4433760` on mainnet |
| Mainnet emission eras | 3 (`getinfo.eras`); "era 9" is not a thing | E000247 |
| `getblocktemplate.solution` | The Verus block solution template; first byte is the solution version (`09` = VerusHash 2.3). Not Equihash | `src/crypto/verus_clhash.h:76`; live output |

## Currencies and conversions (established during the audit)

| Fact | Value | Evidence |
|---|---|---|
| Conversion fee | 0.025%, a protocol constant (`SUCCESS_FEE = 25000` per 1e8), minimum 20000 satoshis. Not a per-currency setting | `src/pbaas/reserves.h:258-259` |
| `definecurrency` funding | Paid from funds held by the identity being turned into a currency, not from the wallet. With too little: "Insufficient funds held by <name> identity." | `src/rpc/pbaasrpc.cpp` (`definecurrency`: `CTxDestination fromID(CIdentityID(launchIdentity.GetID()))`); E000405 |
| `definecurrency` `options` | Defaults to 0 when omitted, which is not a fractional basket. A fractional currency needs a non-zero `initialsupply` | `src/pbaas/crosschainrpc.cpp:657`, `:868-883` |
| `sendcurrency` return value | An operation id (`opid-…`), not a txid. The txid comes from `z_getoperationstatus` | E000425 |
| `estimateconversion` on mainnet, 2026-12-11 | Returns estimates for `Bridge.vETH` with no error. That is an estimate, not proof conversions are being mined | auditor run on mainnet, `faq__defi` evidence |

## Identity registration, observed live on VRSCTEST (2026-12-11)

| Fact | Value | Evidence |
|---|---|---|
| `registernamecommitment` with all five arguments and `sourceoffunds` = one address | Spends only from that address; change returns to it; fee 0.0001 | E000239; commitment tx `e618d174…baba` inputs and outputs |
| Empty strings are accepted for the optional `referralidentity` and `parentnameorid` arguments | yes | E000239, E000240 |
| A name commitment does not reserve the name | Help: "creating a name commitment is not a registration, and if one is created for a name that exists, it may succeed, but will never be able to be used" | `help/registernamecommitment.txt` |
| Root identity with a referral | Registrant pays 80 in total: 20 to the referring identity, 60 as the registration fee. `feeoffer` given as 80 | E000314; registration tx `41f81eb2…81f5` (input 999.9998, referral output 20.0, change 919.9998) |
| `Verus Coin Foundation@` exists on VRSCTEST and works as a referral | i-address `iDN1ru9peD84ecoKravZWwPy97MqBFL95K` | E000239 (`"referral"` in the reservation), registration tx output 1 |
| Two registrations sent back to back from the same funding address | The second fails with `bad-txns-inputs-spent` until the first confirms | E000315 (failed), E000334 (same call succeeded after one block) |
| Commitment must be mined before `registeridentity` | Registration was sent one block after the commitment confirmed | E000239, E000314 |
| Root identity whose referrer was itself referred | Registrant still pays 80 in total. 20 goes to the referrer and 20 to the referrer's own referrer; 40 is the registration fee. Observed: `wikiaudit3@` referred by `wikiaudit@` (which was referred by `Verus Coin Foundation@`): input 509.9994, outputs 20.0 to each, change 429.9994 | E000728; registration tx `e91a30e6…bd23`; `src/rpc/pbaasrpc.cpp:15776-15796` |
| An identity can name other identities as its revocation and recovery authorities at registration | yes: `wikiaudit3@` has revocation `wikiaudit@`, recovery `wikiaudit2@` | E000728; `getidentity wikiaudit3@` |
| `revokeidentity` on an identity that is its own recovery authority (the default) | Refused: error -8 "Identity's recovery authority is itself; revoking would make it irrecoverable" (unless the identity has tokenized control). To be revocable, an identity needs a recovery authority other than itself | E001009 (`returntx` true, nothing broadcast); `src/rpc/pbaasrpc.cpp:17068-17071` |
| `registernamecommitment` for a name that is already registered | Refused: error -8 "Identity already exists." (the help text says it "may succeed") | E001010; `src/rpc/pbaasrpc.cpp:15047-15050` |
| Characters not allowed in a name | `\ / : * ? " < > | @`, and no leading or trailing spaces. A `.` is read as the parent separator | E001013; `src/rpc/pbaasrpc.cpp:14978` |
| The `namereservation` object | On v1.3.0 `registernamecommitment` returns the advanced form: `version`, `name`, `parent`, `salt`, `referral`, `nameid` (root identities included). Pass it to `registeridentity` unchanged. Dropping `version` makes the daemon parse it as the older plain form, the commitment hash no longer matches, and registration fails with "Invalid commitment salt or referral ID". Do not remove `version` from page examples | live commitment outputs E000239, E000672; `src/core_write.cpp:1591-1600`, `src/rpc/pbaasrpc.cpp:15304-15316`, `:15676-15681` |
| `getcurrencyconverters` arguments | Separate strings (`getcurrencyconverters "VRSCTEST" "USD"`). The JSON-array form shown in the help text fails with "Invalid first currency" | E001011 and the convert-currencies evidence |
| Conversion fee observed in estimates | 0.025% for reserve ↔ basket; 0.05% for reserve → reserve through a basket (two steps) | convert-currencies and bridge evidence (`estimateconversion` on testnet and mainnet) |
| Basket reserve weights | Relative (normalized); no reserve may fall below 5% | `src/rpc/pbaasrpc.cpp:13836-13840`, `src/pbaas/crosschainrpc.cpp:898+`. Source only (`retest: defi`) |
| VRSCTEST block interval during the audit | Irregular; several blocks took 10 minutes or more against a 60-second target | `getinfo` tip times during fixture setup |

## Private data found in the published wiki (2026-12-11)

| Fact | Value | Evidence |
|---|---|---|
| A generated RPC credential pair was printed in curl examples | 22 occurrences in `command-reference/identity.md`, `mining.md`, `generating.md`, published since 2026-02-10. Not in use by either running daemon. Replaced with `rpcuser:rpcpassword` | `python3 audit/leakcheck.py --all` before and after |
| A real peer IP and this node's own public address were printed in the `getpeerinfo` example | `command-reference/network.md`; replaced with documentation-range addresses | commit `02ea4d7` |
| Real addresses from the owner's testnet wallet appear in pages | `command-reference/wallet.md`, `concepts/on-chain-file-storage.md`, `command-reference/rawtransactions.md` (13 occurrences) | `python3 audit/leakcheck.py --all`; fixed in each page's audit |

## Daemon start-up and wallet behaviour (established during the audit)

| Fact | Value | Evidence |
|---|---|---|
| `-bootstrap` | Removes the chain data on disk (`blocks`, `chainstate`, `notarisations`, `peers.dat`, komodostate files) and downloads the bootstrap archive. It does **not** wipe wallet transactions: the code sets an option spelled `-zappwallettxes`, which nothing reads (the real option is `-zapwallettxes`). Do not write that it wipes the wallet | `src/init.cpp:337` (help), `:1697-1706` (removal), `:1699` (misspelled option), `:449` (real option). Source only |
| `-fastload` | v1.3.0: loads much faster and needs up to 4 GB more RAM. **Removed in v1.3.0-1**: not in `verusd -help`, no code reads it, and a daemon started with it runs normally (the testnet node does). New option `-blocksolutioncache=<n>`, default 4096 | `src/init.cpp:427` (v1.3.0 help text); `verusd -help` and `git grep fastload v1.3.0-1` (no match), 2026-12-12 |
| `getinfo` sync fields | `blocks` and `longestchain`. There is no `headers` field | live `getinfo` |
| Account arguments (`getnewaddress "x"`, `getbalance "x"`, …) | Any string is accepted; the "accounts are unsupported" check is commented out. `getbalance ""` is the default account only and can differ from `getbalance` with no argument | `src/wallet/rpcwallet.cpp:130-136`; wallet page evidence |
| `sendmany` `minconf` | Must be 0 or 1 | `src/wallet/rpcwallet.cpp:2743-2745` |
| `backupwallet`, `dumpwallet`, `z_exportwallet` | Refuse to run unless the daemon was started with `-exportdir` | `src/wallet/rpcwallet.cpp:4249-4250` |
| `walletpassphrase`, `walletlock`, `walletpassphrasechange` | Real commands, hidden from `help` while the wallet is unencrypted. So v1.3.0 has 203 registered wallet-facing commands by that count, 200 listed by `help` on an unencrypted wallet | `src/rpc/server.cpp:388-390` |
| Minting a centralized token after its `endblock` | Refused, even for the currency's own identity | `src/rpc/pbaasrpc.cpp:11716-11723`. Source only (`retest: defi`) |
| Staking at start-up | Only `-mint` (config `mint=1`) turns staking on at start-up. `gen=1` with `genproclimit=0` starts neither miner nor staker; `gen=1` alone mines on all cores | `src/init.cpp:2394-2398`, `src/miner.cpp:4958-4961`; every assignment of `VERUS_MINTBLOCKS` checked. Source only |
| Wallet transaction categories for rewards | `mint` = coinbase of a staked block, `generate` = coinbase of a mined block, `stake` = the stake transaction itself | `src/wallet/rpcwallet.cpp:3176`, `:3300` |
| `walletpassphrase` | Takes exactly two arguments (passphrase, timeout). There is no third "staking only" argument | `src/wallet/rpcwallet.cpp:4352-4376`. Source only |
| `dumpwallet` | Transparent keys only; shielded keys need `z_exportwallet` | `help/dumpwallet.txt` |
| Identity flags | Revoked = `0x8000`, locked = `0x2`, active currency = `0x1`, tokenized control = `0x4` | `src/pbaas/identity.h:384-389` |
| Primary addresses of an identity | Only R-addresses (public key or key hash). An identity or i-address listed there is silently dropped. Identities can be revocation and recovery authorities | `src/key_io.cpp:818-826`. Source only |
| Signing | `signmessage` accepts an R-address, an identity name or an i-address. `verifymessage` argument order is address-or-identity, signature, message, checklatest. Identity signatures are longer than plain R-address signatures and a plain signature does not verify against an identity. The data-signature prefix is "Verus signed data:\n" (19 bytes, `\x13`) | developers evidence (live sign/verify on sandbox identities); `help/verifymessage.txt`; `src/main.cpp:154` |
| WIF private keys | Start with `U` on both networks (secret-key prefix 188) | `src/chainparams.cpp:181`. Source and computation only |
| Default ports | VRSC: P2P 27485, RPC 27486. VRSCTEST: P2P 18842, RPC 18843 | developers evidence (seed lists and `src/pbaas/crosschainrpc.cpp:154`) |
| Total supply | Finite: the block reward halves to zero (`getblocksubsidy` on mainnet: 0.00009155 at height 20,000,000, 0 at 36,000,000). The exact maximum is not established (see backlog) | getting-started evidence |
| Zcash parameters at start-up | The daemon checks them and tries to download missing ones itself; "Cannot find the Zcash network parameters…" appears only if they are still missing afterwards | `src/init.cpp:1476-1480`, `:750`. Source only |
| `getinfo` vs `getblockchaininfo` | `headers` is in `getblockchaininfo` only | live |
| `rescanblockchain` | Not a command in v1.3.0; the command is `rescanfromheight` | troubleshooting evidence; `help/rescanfromheight.txt` |
| Default maximum peer connections | 384 | `src/net.h:77` |
| Name commitments and age | No expiry check was found in the v1.3.0 source (negative search; not proven live). Do not state an expiry | troubleshooting evidence |
| `updateidentity` and `contentmultimap` | The update starts from the old identity with its contentmultimap cleared, then overlays the fields given. So the new identity state holds only the contentmultimap passed in this update. Whether earlier content remains readable through `getidentitycontent` is to be shown in pass B | `src/rpc/pbaasrpc.cpp:16199-16206`. Source only |


## Live checks by the lead auditor on VRSCTEST (2026-12-11 and 12, pass B)

Full write-ups with source lines are in `audit/verus-v1.3.0-findings/findings.md` (section numbers in brackets).

| Fact | Value | Evidence |
|---|---|---|
| `registernamecommitment` with no funding source [2.1] | Pays from any address in the wallet (wildcard) and sends the **change to the control address**, not back to the source | E001241; `src/rpc/pbaasrpc.cpp:15201-15221` |
| `updateidentity` replaces the whole content map [4] | After an update that passes no `contentmultimap`, `getidentity` shows `{}`; `getidentitycontent` still returns the earlier values | E001246, E001252, E001256 |
| `updateidentity` with only `{"name": …}` | Keeps primary addresses, authorities, flags and timelock; only the content map is emptied | E001250 (decoded) |
| `updateidentity` with `returntx` true and `feeoffer` 0 | One input, one output: no fee input is added | E001244 |
| An i-address in `primaryaddresses` [2.3] | Silently dropped; if fewer addresses than `minimumsignatures` remain the error is only "Invalid JSON ID parameter" | E001235, E001237 |
| `contentmultimap` value forms | Lone hex string: stored as a one-element array. Array holding a non-hex string (`["Alice"]`): accepted, **nothing stored**. Lone non-hex string: "Invalid JSON ID parameter". `{"message": "hello"}`: stored as the hex of the text. A full DataDescriptor object under `vrsc::data.type.object.datadescriptor`: stored under `i4GC1YGEVD21afWudGoFJVdnfjJ5XWnCQv`, `flags` 0 becomes 96 when `label` and `mimetype` are present | E001380, E001383, E001385 and the decoded builds that follow them |
| A VDXF key given by name in `contentmultimap` (`"wikiaudit::audit.check1"`) | Accepted and stored under its i-address | decoded build after E001386 |
| Top-level `contentmultimapremove` field | Ignored without an error; the built identity is identical to one with no content | E001386 |
| Raw hex under the removal key `i5Zkx5Z7tEfh42xtKfwbJ5LgEWE9rEgpFY` | Refused: "Invalid JSON ID parameter" | E001372, E001377 |
| Content removal, nested form | `{"contentmultimap": {"i5Zkx5…gpFY": [{"i5Zkx5…gpFY": {"version": 1, "action": N, "entrykey": "<key i-address>", "valuehash": "<hash>"}}]}}` works. Action 3 removes the key; action 1 removes the first value whose hash matches; action 2 removes every matching value; action 4 (no other fields) clears everything written before it. The removal entry itself is what `getidentity` shows as the current map. Two updates of the same identity can confirm in one block | E001489/E001530 (action 3), E001549/E001573 (action 1), E001579/E001592 (action 2), E001594/E001687/E001695 (action 4) |
| `valuehash` for removal actions 1 and 2 | The `hash` that `signdata '{"address": "<id>", "messagehex": "<value hex>", "hashtype": "blake2b"}'` returns (BLAKE2b-256, personalisation `VerusDefaultHash`, printed byte-reversed) | E001549 used it and the value was removed; `src/pbaas/identity.cpp:553-560` |
| `getidentitycontent` with `keepdeleted` | Shows removed values again. It is the 7th argument and cannot be given without a valid `vdxfkey` as the 6th: an empty string is refused ("vdxfkey parameter must be a valid i-address") | E001534, E001535, E001477; `src/rpc/pbaasrpc.cpp:17708-17716` |
| `getidentitycontent` with `vdxfkey` | Selects the updates that contain that key and returns **every key in those updates**, not only the one asked for | E001478, E001531 |
| `revokeidentity` errors | Own recovery authority: "Identity's recovery authority is itself; revoking would make it irrecoverable". `tokenrevoke` true without a control token: "No spendable tokenized ID control currency for revoke in wallet" | E001359, E001363 |
| `setidentitytimelock` errors | Both fields: `Either "setunlockdelay" or "unlockatblock" must have a non-zero value and not both`. Delay 99999999: "Unlock delay must be from 0 to 11563200" | E001366, E001367 |
| `updateidentity` with `tokenupdate` true, no control token | "Can only use ID control token for ID that has tokenized ID control on this chain" | E001369 |
| `makeoffer` result [3.19] | Sent: `txid`, `postingfee`, `oprettxid` (plus `closefee` when an identity was offered). `returntx` true: `signstatus`, `hex` | E001264, E001311, E001260 |
| `makeoffer` with `returntx` true [2.5] | Still broadcasts the transaction that commits the offered funds. Not a dry run | E001260 and the mempool afterwards |
| `makeoffer` `expiryheight` [2.2] | A value at or below tip + 20 is ignored without a message; tip + 200 was honoured (`blockexpiry` in `getoffers`) | E001264, E001311 |
| `takeoffer` result [3.11] | Sent: `fee`, `txid`. `returntx` true: `fee`, `tx`, and nothing is broadcast | E001287, E001325, E001323 |
| Identity for coins swap, both directions | Worked between sandbox identities while DeFi is disabled; the taker's `accept` identity definition sets the new primary addresses and authorities | E001264/E001287 and E001311/E001325 |
| `getoffers` group names | `currency_<currencyid>_for_id_<identityid>` and `id_<identityid>_for_currency_<currencyid>`; each entry has `currencyid`, `price`, `offer` (`offer`, `accept`, `blockexpiry`, `txid`, and `tx` with `withtx`) | E001286, E001321 |
| `signdata` with `mmrdata` [3.10] | Default `mmrhashtype` is `blake2b`. A field named `mmrhash` is ignored; `mmrhashtype` is honoured | E001230, E001233, E001234 |
| `verifysignature` with `message` on a `signdata` signature | Verifies (`signaturestatus: "verified"`); a different message gives `"invalid"` | E001526, E001527 |
| `getcurrencytrust` [3.9] | No argument: error -1 and usage. `'[]'`: `setratings`, `currencytrustmode` | E001228, E001229 |
| `getsaplingtree` [1.7] | Ignores the height or range argument and returns one entry for the chain tip | E001601, E001602, E001603 |
| `getcurrencyconverters` with `amount` [1.1] | Returns normally when `slippage` is given, in the string and the array-of-objects form. Without `slippage` it froze the node, on 2026-12-11 and again in a deliberate re-run on 2026-12-12 (no return, no other RPC answered from the first minute, one RPC worker thread at 100% CPU, no block connected for 75 minutes while the network produced 61, SIGTERM ignored). The wrapper refuses that form | E001104, E001561, E001112; `audit/verus-v1.3.0-findings/transcripts/1.1-getcurrencyconverters-freeze.txt` |
| `getcurrencyconverters` with `amount`, v1.3.0-1 | **Fixed.** On the upgraded testnet node the call without `slippage` returned in 0.1 s with 8 converters; eight variations returned within 0.3 s; an amount no reserve can supply returns an empty list. The wrapper still refuses the form, because it does not know a node's version | `audit/verus-v1.3.0-findings/v1.3.0-1/transcripts/1.1-getcurrencyconverters-freeze.txt`; commit `8c6b11a0` |
| `getdeprecationinfo.deprecationheight` | 4868160 on v1.3.0, 4881160 on v1.3.0-1 | E000218, E002955 |
| `-bootstrap` [1.2, 1.6, 4] | Runs on every start that carries it; does not clear wallet transactions; a node bootstrapped with one side-chain peer shut down on the 99-block reorg limit | node `debug.log`, 2026-12-11 |
| `setidentitytimelock` with `setunlockdelay` 3 | Identity shows `flags: 2`, `timelock: 3`. A locked identity can still be updated (transaction builds); `sendcurrency` from it is refused: "Cannot send currency from a locked identity" | E001698, E001708, E001709 |
| `setidentitytimelock` with `unlockatblock` on an identity that is NOT delay-locked | Sets an absolute lock. A height at or below the transaction's expiry height (about tip + 20 on testnet) is refused: "Identity update would be refused by consensus: check the lock state and unlock height (an unlock height must be above the transaction's expiry height of <tip+21> …)". Tip + 25 was accepted: the identity then shows `flags: 0`, `timelock: <that height>`, and `sendcurrency` from it is refused ("Cannot send currency from a locked identity") until the height has passed | lifecycle step S3 (tip 1356712, asked 1356716, refused); E001827 (tip + 25 accepted), E001842 (send refused before the height) |
| `setidentitytimelock` with `unlockatblock` on a DELAY-LOCKED identity (the unlock request) | Passing the **current** block height is accepted. The daemon ignores the number and sets the unlock height to the unlock transaction's expiry height plus the delay: with delay 3, requested at tip 1356733, the identity showed `flags: 0`, `timelock: 1356757` (= 1356734 + 20 + 3). So the real wait is the delay plus about 20 blocks. Sending is refused until that height has passed and works after it; `getidentity` keeps showing `flags: 0` and the old `timelock` height afterwards (`src/pbaas/identity.h:662-682`) | E001910 (delay lock 3 on a funded 2-of-3 identity), E001965 (unlock request), E001969 (send refused at once), E002120 with status E002121 (send succeeded after the height passed) |
| `revokeidentity` on a delay-locked identity | Works. Afterwards `status: revoked`, `flags: 32768`, `timelock: 0`: the revoke removes the lock | E001711 |
| `recoveridentity` with only `name` and `primaryaddresses` | Works, and **resets both `revocationauthority` and `recoveryauthority` to the identity itself**. After that the identity cannot be revoked again ("recovery authority is itself"). State the authorities in the recovery JSON to keep them | E001728, E001776 |
| `recoveridentity` on an identity that is not revoked | "Identity must be revoked in order to recover : <name>" | E001779 |
| `updateidentity` on a revoked identity with `returntx` true | A transaction is built (not sent in this audit) | E001726 |
| Largest single `contentmultimap` value | For an identity with one primary address and no other content: a value of 5,573 bytes was accepted by the network; 5,581 was refused with `bad-txns-failed-precheck`; 5,717 still builds with `returntx` true but is refused when sent with `bad-txns-script-element-too-large`; 5,718 and above is refused at build time with "Invalid JSON ID parameter". 5,574 to 5,580 not determined. The limit is on the whole serialized identity (6,000 bytes less overhead, `src/pbaas/identity.cpp:2880`, `src/pbaas/identity.h:751`), so other fields reduce it | E001767 (5,573 sent), E001761 (5,581), E001754 (5,717), build series E001729 to E001738; E001915 (`getidentityhistory`: the 5,500 to 5,573 byte values are stored complete, not truncated) |
| `sendcurrency` from an R-address | Returns an opid; `z_getoperationstatus` gives `status`, `result.txid`, `execution_secs`, `method`, `params`; `z_getoperationresult` returns it once and then `[]` | E001701 (`sendcurrency`), E001702 (status), E001703 and E001704 (result, twice) |
| Memo rules | `sendcurrency` to an R-address with `memo`: "Memo is only an option for z-address destinations." `sendcurrency` to a z-address accepts a plain-text memo. `z_sendmany` wants hex: a text memo gives "Invalid parameter, expected memo data in hexadecimal format." `z_viewtransaction` shows the memo as `memo` (hex, zero padded) and `memoStr` | E001705 (`sendcurrency`, memo to R-address refused), E001786 (`sendcurrency` to a z-address with a text memo, accepted; status E001790), E001784 (`z_sendmany` text memo refused), E001785 (`z_sendmany` hex memo accepted), E001792 (`z_viewtransaction`) |
| `z_sendmany` from a transparent sandbox address to a z-address, and z to z | Both work; result is an opid | E001706 (transparent to z; status E001707), E001785 (z to z; status E001787) |
| `z_shieldcoinbase` with no coinbase funds | error -6 "Could not find any coinbase funds to shield." | E001692 |
| `createrawtransaction` → `signrawtransaction` → `sendrawtransaction` | Works with an explicit sandbox input; `signrawtransaction` returns `hex` and `complete`; sending the same signed transaction twice returns the same txid; sending the unsigned one after that gives `16: bad-txns-inputs-spent` | E001715 to E001719 |
| `registeridentity` with a `feeoffer` below the price | "Fee offer must be at least 100.00000000" (no referral) | E001688, E001689 |
| `getnewaddress`, `z_getnewaddress` | Return a bare address string (`R…`, `zs1…`) | E001690, E001691 |
| Registering a multisig identity | `registeridentity` with three `primaryaddresses`, `minimumsignatures` 2 and named revocation and recovery identities worked, using a commitment whose control address is not one of the three; fee 100 (no referral) from the stated source | E001846, E001852 (`getidentity`: 3 addresses, 2 signatures) |
| Sending to and from a multisig identity | `sendcurrency <R-address> '[{"address":"<id>@","amount":2}]'` funds it. `sendcurrency "<id>@" '[…]'` spends from it in one call when the wallet holds enough of the keys (here all three). Signing across separate wallets was not tested | E001854 (status E001857), E001868 (status E001871) |
| Sending a token between addresses while DeFi is disabled | Works (`"currency":"USD"` from the funding address to another sandbox address) | E001858 (status E001861) |
| Currency-for-currency offer | `makeoffer <addr> '{"changeaddress":…,"expiryheight":…,"offer":{"currency":"VRSCTEST","amount":1},"for":{"address":…,"currency":"USD","amount":1}}'` returns `txid`, `postingfee`, `oprettxid`. `takeoffer <addr> '{"txid":…,"changeaddress":…,"deliver":{"currency":"USD","amount":1},"accept":{"address":…,"currency":"VRSCTEST","amount":1}}'` returns `fee`, `txid`; balances moved as expected. Works while DeFi is disabled | E001873, E001891 |
| `getoffers "VRSCTEST" true` group names | `currency_<id>_for_ids`, `ids_for_currency_<id>`, `currency_<otherid>_offers_in_currency_<id>` | E001889 |
| `getnewaddress "label"` | Accepted without an error and a new address returned (what the daemon does with the string was not checked), although the help text says a non-empty account is an error | E001911 |
| `takeoffer` refusals (dry run, `returntx` true) | `accept.amount` 0: "One of identity or currency to accept must be valid". Sapling address as the funding source: "z-address for payment, not yet implemented" | E001925, E001927 |
| `updateidentity` with only `name`, `revocationauthority` and `recoveryauthority` | Works; primary addresses are kept and both authorities are set | E001782 |
| `revokeidentity` on an identity with an absolute lock that has passed | Works; `status: revoked`, `flags: 32768`, `timelock: 0` | E002005 |
| `recoveridentity` with `name`, `primaryaddresses`, `minimumsignatures`, `revocationauthority` and `recoveryauthority` | Works and both authorities are as stated afterwards (`status: active`, `flags: 0`, `timelock: 0`). Compare the row above where they were left out and reset to the identity itself | E002040 |
| `sendcurrency` from an identity that holds no coins | Returns an opid; the operation then fails with -6 "Could not find enough UTXOs without shielding requirements to spend." This is the plain not-enough-funds result for an identity source | E001745 with status E001791; E002001 with status E002003 |
| `updateidentity` with `returntx` true (fee source stated, `feeoffer` 0) | Nothing is broadcast. The returned hex decodes to one signed input (the identity output) and one output (the new identity) of value 0: no fee input and no change are added. The code computes the fee only when `returntx` is false and no `feeoffer` is given, and selects fee inputs only for a non-zero fee, so pass a `feeoffer` to get a returned transaction that pays one (that form was read from the code, not run). Whether the network accepts the zero-fee hex was not tried | E002135, E002136 (`decoderawtransaction`); `src/rpc/pbaasrpc.cpp:16697-16741` |
| `z_sendmany` from a z-address to an R-address | Works; operation status `success` with a txid | E002139 (status E002141) |
| Raw transaction spending a multisig identity's coins | `createrawtransaction '[{"txid":…,"vout":1}]' '{"<R-address>":0.4,"<identity i-address>":0.9997}'` (an i-address is accepted as an output key), then `signrawtransaction`: `complete: true` in one call because the wallet holds all three keys, then `sendrawtransaction` returned the txid. Signing across separate wallets (`complete: false` first) was NOT tested: every sandbox key is in one wallet | E002143, E002144, E002146 |
| `registeridentity` `feeoffer` 0 | Read from the code only: 0 means the minimum fee is used (`src/rpc/pbaasrpc.cpp:15464-15479`). Live runs used 80 (with referral) and 100 | source; E000314, E000334, E001846 |

## Checks made to settle flagged statements (2026-12-12)

| Statement | Result | Evidence |
|---|---|---|
| `getaddressbalance` with two addresses | Returns the sum of both balances (328.3965 + 47.9827 = 376.3792 at the time) | E002167, E002168, E002169 |
| RPC and P2P ports | Testnet: `rpcport` 18843, `p2pport` 18842. Mainnet: `rpcport` 27486, `p2pport` 27485 | E002170, E002171 (`getinfo`) |
| Do name commitments expire? | A commitment mined at block 1356679 was used for `registeridentity` at block 1356723, 44 blocks later, well past the 20-block transaction expiry window. No expiry check was found in the source. Pages must not say commitments expire; say that a commitment stays usable until the name is registered by someone | E001241, E001846 |
| Block reward schedule on mainnet (`getblocksubsidy`) | Blocks 1 to 10,079: linear ramp from near 0 to 384. 384 from block 10,080; 192 from 53,280; 96 from 96,480; 48 from 139,680; 24 from 182,880; 12 from 1,278,000; 6 from 2,329,920; 3 from 3,381,840; 1.5 from 4,433,760; 0.75 from 5,485,680 (halving every 1,051,920 blocks) | E002185 to E002208 |
| Maximum supply | **Open question, in the list the owner sent to the core developers (`audit/verus-v1.3.0-findings/`); the reply relayed on 2026-12-12 did not address it specifically.** The published figure is 83,540,184 VRSC. Adding up the schedule above gives about 84,568,000. The audit cannot say which is right (coins can also be burned). Pages keep 83,540,184 but call it "the figure published by the Verus project"; do not state the sum as a maximum | E002185 to E002208; `upstream-issues.md` section 4 |
| Release file names | See `web/github-release-v1.3.0.md`: `Verus-CLI-Linux-v1.3.0-x86_64.tgz`, `Verus-CLI-Linux-v1.3.0-arm64.tgz`, `Verus-CLI-MacOS-v1.3.0.tgz`, `Verus-CLI-Windows-v1.3.0.zip`; two-step extraction with a signature text file; no system requirements stated | web/github-release-v1.3.0.md |
| "Contract addresses" tables on the bridge pages | **Wrong labels.** The hex values listed for vETH, DAI.vETH and MKR.vETH (mainnet table) and for VRSCTEST, vETH, Bridge.vETH, DAI and MKR (Sepolia table) are the Verus currency ids written in hex (the i-address without its version byte and checksum), not Ethereum token contracts. Example: `i9nwxtKuVYX4MSbeULLiK2ttVi6rUEhh4X` (vETH) is `0x454CB83913D688795E237837d30258d11ea7c752`. The ERC-20 contract the mainnet daemon records in `nativecurrencyid` is: DAI.vETH `0x6b175474e89094c44da98b954eedeac495271d0f`, MKR.vETH `0x9f8f72aa9304c8b593d555f12ef6589cc3a579a2`; vETH records `0x71518580f36feceffe0721f06ba4703218cd7f63` (the bridge contract address the chain was launched with). On testnet: vETH `0xcaa98a4ec79dac8a06cb3bfdcf5351b6576d939f`, DAI.vETH `0x6ed1bac2b63bbd66eed738dd21cf970edc909813`, MKR.vETH `0x287e234fb9d080271467fa2bc7374c1d3cd50c46`. The mainnet rows "VRSC Token `0xBc27…C36a`" and "Bridge.vETH `0xE605…B9A2`" are not currency ids in hex and are not recorded by the daemon: not verified by this audit | E002254 to E002257 (mainnet `getcurrency`), E002259 to E002262 (testnet); hex form computed from the i-address |
| What a revoked identity shows | `getidentity`: `status: revoked`, `flags: 32768`, `canspendfor: false`, `cansignfor: false` (wallet that holds its primary key) | E002323 |
| Funds held by a revoked identity | Frozen, not lost. The identity held 0.2 VRSCTEST (`getaddressbalance` on its i-address still showed it). `sendcurrency` from it returns an opid, and the operation fails with -6 "Could not find enough UTXOs without shielding requirements to spend." (the message does not mention the revocation). After `recoveridentity` the same send succeeded | E002324 with status E002326, E002332 (balance), E002334 (recovery), E002338 with status E002340 |
| `updateidentity` on a revoked identity | Accepted by the network: a no-change update (`{"name":…}`) sent with the primary key was mined in the next block and the identity stayed revoked. So "a revoked identity cannot be updated" is not true as written. What such an update is allowed to change was not tested. Say: a revoked identity cannot send or sign, and only its recovery authority can make it active again | E002327, E002343 (mined at block 1356783), `getidentityhistory` |
| Revoke and recover take effect in the next block | Each was confirmed one block after it was sent, and `getidentity` showed the new state at once. Testnet blocks were irregular (seconds to more than 10 minutes), so do not promise a time | E002216, E002334 |
| When a new offer becomes visible | `getoffers` did not list an offer while its transaction was still in the mempool, and listed it after the next block | E002211 (`makeoffer`), E002214 (not listed), E002322 (listed) |
| Posting fee of an offer | `makeoffer` returned `postingfee` 0.0001 each time; an identity or address with 0.1 has far more than the fees need | E001264, E001873, E002211 |
| Layout of the release download | The `.tgz` holds an inner `.tar.gz` plus a signature file; the inner archive holds `verus-cli/` with `verusd`, `verus`, `fetch-params`, `fetch-bootstrap`, `README.txt`. Two extractions are needed; install snippets that run one `tar -xzf` (with or without `--strip-components=1`) on the download and then call `./verusd` or `./fetch-params` do not work. Only the Linux x86_64 archive was opened | web/github-release-v1.3.0.md |
| `getchaintxstats` with a number | A raw JSON-RPC request with `"params": [2016]` works: `window_block_count` 2016, `window_tx_count` 3759, `txrate` about 0.0299 on VRSCTEST. Sent with curl inside the testnet container on 2026-12-12 (not through the wrapper, which uses the CLI and can only send the string form that fails) | direct RPC call by the lead auditor; E000456 for the no-argument form; `src/rpc/blockchain.cpp:1142` |
| Windows release archive | The downloaded `.zip` holds an inner `.zip` plus a signature file; the inner one holds `verus-cli/` with `verusd.exe`, `verus.exe`, `fetch-params.bat`, `fetch-bootstrap.bat`, `README.txt` | web/github-release-v1.3.0.md |
