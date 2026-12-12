# Backlog: improvements that are not corrections

Ideas found during the v1.3 audit. Nothing here is done in the audit itself; the
owner picks what to build.

| Idea | Where it came from |
|---|---|
| A guide to registering and managing a VerusID in Verus Mobile v1.1.1 | Mobile release notes |
| Windows CLI quoting guide for JSON arguments | Community request, noted before the audit |
| A warning box wherever `registernamecommitment` / `registeridentity` are shown without `sourceoffunds`: the daemon then funds from any address or identity in the wallet | Source at v1.3.0, see `audit/truth/facts.md` |
| A page on the 2026 bridge exploit, cleanup windows and what changed in v1.3 | v1.3.0 release notes |
| Mining pages: what VerusHash 2.3 means for miners and pools | v1.3.0 release notes |
| Decide what to do with `minerids` and `notaries` in `command-reference/blockchain.md`: both are marked "not available in v1.3.0" but the old sections are still there. Remove them or move them to an "older releases" note | blockchain audit |
| `refundfailedlaunch` is documented but unknown to v1.3.0: same decision | truth pack |
| Document `generateadjustmentreport` and `zcsamplejoinsplit` (in `help`, not in the wiki) or state that they are intentionally left out | truth pack |
| A "CLI vs RPC argument types" note: some commands' first argument is parsed as JSON by the CLI (`getblockdeltas`, `getspentinfo`, `getaddress*`), so a bare hash fails, and `getchaintxstats 2016` fails from the CLI because no number conversion is registered for it | blockchain audit, `src/rpc/client.cpp` |
| Daemon start-up flag reference: `-spentindex`, `-timestampindex`, `-idindex`, `-insightexplorer` and which commands need each | blockchain, identity, addressindex audits |
| Re-test on a throwaway daemon started with those index flags: `getblockhashes`, `getblockdeltas`, `getidentitieswith*`, payment disclosure commands | several audits |
| A "staking and mining are separate switches" explainer with the `setgenerate` cases from the source (bare `true`, `true 0`, `true N`, `false`, and the `-gen` / `-mint` / `-genproclimit` start-up options) | generating and FAQ audits |
| OpenAPI spec: add the optional `limit` parameter the search endpoint already accepts (1 to 50, default 10) | machine-readable files audit, `form-api/server.js:316` |
| `llms.txt` and `agent-index.json`: list the three pages they omit (`developers/offline-verusid-signing`, `developers/verusid-loginconsent-api-flow`, `contribute/suggest-edit`) and carry the dated DeFi status line | machine-readable files audit |
| `ai-plugin.json` points at `/resources/logo.png`; no such file is in the repository | machine-readable files audit |
| Review "trustless" / "no admin keys" wording for the Ethereum bridge site-wide in light of the May 2026 exploit | several audits |
| Find the source of the maximum supply figure 83,540,184 VRSC. The audit could not reproduce it from the v1.3.0 source (an era sum gives about 84.5 million) | FAQ and facts-page audits |
| `createrawtransaction` and `fundrawtransaction` examples use placeholders; runnable examples and the UTXO-list form of `fundrawtransaction` would help | rawtransactions audit |
| `help` text bugs worth reporting upstream: `decodescript` lists `asm`/`hex` it never returns; `processupgradedata` help says `activationtime` but the code reads `activationtargettime`; `getblockhashes` help calls `options` required | rawtransactions and blockchain audits |
| When DeFi is re-enabled: re-run every example marked `defi-disabled` in `audit/ledger.md` (token and basket definitions, conversions, sub-identities under a token, bridge transfers) | fixtures: token definition rejected 2026-12-11 |
| Upstream bug to report: `-bootstrap` tries to clear wallet transactions by setting `-zappwallettxes` (two p's); the real option is `-zapwallettxes`, so the intended wallet clean-up never happens | tutorials audit review, `src/init.cpp:1699` vs `:449` |
| Upstream: `help` hides `walletpassphrase`, `walletlock`, `walletpassphrasechange` on an unencrypted wallet; the wiki's "200 commands" count is the `help` count on such a wallet | wallet audit, `src/rpc/server.cpp:388-390` |
| Paste a real commitment and registration transcript (from the sandbox registrations) into the first-VerusID tutorial; show `sourceoffunds` in every identity how-to | tutorials audit |
| Multisig guide: run the two-wallet signing sequence (`signrawtransaction` returning `complete: false`, then the second signer) on two separate wallets. The sandbox holds every key in one wallet, so only the one-call case was checked | pass B, multisig guide |
| File-storage page: four examples (`signdata` with `filename`, the `data` upload form) need a daemon started with `-enablefileencryption=1` | pass B, section 5 of `passb.md` |
| `for-agents/agent-economy.md`: examples 10 and 12 are the same `getoffers` call; drop one | pass B settlement |
| Build: the current Retype release rejects the `theme:` block in `retype.yml` ("Unrecoverable config structure error"). The site builds with `retypeapp@4.1.0`. Pin the version in the build command or update the config | build check, 2026-12-12 |
| Upstream list for the core developers is in `audit/upstream-issues.md`; the three "worth reporting upstream" rows above are included there | pass B |
| Version labels and "Tested On" notes were all rewritten for v1.3.0 (commit `15a2de9`). Notes that say "not run in the v1.3.0 audit" mark the commands to re-run when a wallet, DeFi or a start-up flag allows it | flag settlement |
| Open the macOS and Linux arm64 release archives and confirm they follow the two-step layout found for Linux x86_64 and Windows | flag settlement, `audit/truth/web/github-release-v1.3.0.md` |
| Mainnet "VRSC Token" and "Bridge.vETH" Ethereum addresses on the three bridge pages are not verified by the daemon; confirm them against the bridge website or the core developers once the bridge contracts are upgraded, and re-check the Delegator address | flag settlement |
| `docs/ai-plugin.json` points at `/resources/logo.png`, which does not exist: add the file or remove `logo_url` | flag settlement (owner's choice) |
| Pages still say "DefinedKey" (a wallet and library convention, not a daemon type): `concepts/vdxf-data-pipeline.md`, `data-descriptor.md`, `vdxf-uni-value.md`, `on-chain-file-storage.md`, `README.md`, `agent-index.json`. Each should say where the convention is defined, with a link to the library | flag settlement |
