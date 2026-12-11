# Issues found in Verus v1.3.0, for the core developers

Found while auditing the community wiki against the v1.3.0 daemon (tag `v1.3.0`,
commit `b77518fc`), 2026-12-11. Source paths are relative to the VerusCoin
repository. "Live" means observed on a running v1.3.0 node (VRSCTEST unless
stated); "source" means read in the code and not run.

Each item says how sure we are. Items marked **source only** deserve a second
look before being acted on: three source-only readings in this audit turned
out wrong when checked live.

## 1. Bugs

### 1.1 `getcurrencyconverters` with `amount` and no `slippage` hangs the node (high)

- **What happened (live):** this read-only call never returned:
  `getcurrencyconverters '{"convertto":"USD","fromcurrency":[{"currency":"VRSCTEST"}],"amount":10}'`
  From that second the node answered no other RPC call and connected no more
  blocks. One `verus-httpworker` thread stayed at 100% CPU for over 20 minutes
  (still spinning when this was written). The same query with
  `"slippage":0.01` and `fromcurrency` as a string had returned normally one
  second earlier.
- **Where (source):** `GetNecessaryAmountForConversion`,
  `src/rpc/pbaasrpc.cpp:6775-6937`. The loop `do { … } while (nextError > 0);`
  (ends at line 6933) has no iteration limit. Its only other exits are the
  "Price too high" and "Slippage too high" checks, and both are skipped when
  `maxPriceTarget` and `maxSlippage` are 0 (lines 6881-6883, 6890-6892). If a converter
  cannot reach the requested `amount`, `nextError` stays positive and the input
  is nudged up by as little as one satoshi per pass (lines 6925-6930).
  The caller holds `cs_main` around it (`src/rpc/pbaasrpc.cpp:7266`), which is
  why the whole node stalls.
- **Why it matters:** any client with RPC access can freeze a node with one
  documented, read-only call (the help text lists `amount` and `slippage` as
  separate optional fields). There is no way to interrupt it short of killing
  the process.
- **Suggested fix:** cap the iterations, return an error when the error term
  stops shrinking, and do not hold `cs_main` for the search.
- **Confidence:** live for the hang and the trigger (wrapper call E001112 at
  17:32:49 UTC, 2026-12-11, was the first call that never returned; every later
  call timed out); source for the cause (not confirmed with a debugger).

### 1.2 `-bootstrap` sets a misspelled option, so its wallet clean-up never runs

- **Source:** `src/init.cpp:1699` does `OverrideSetArg("-zappwallettxes","2");`
  under the comment "wipe transactions from wallet to create a clean slate".
  The real option is `-zapwallettxes` (`src/init.cpp:449`, read at `:1020`,
  `:2071`, `:2210`). Nothing in the source reads the two-p spelling.
- **Effect:** `-bootstrap` removes the chain data but does not clear wallet
  transactions as intended.
- **Confidence:** source only (grep of the whole tree; not run).

### 1.3 The CLI cannot pass a number to `getchaintxstats`

- **Live:** `verus getchaintxstats 2016` fails with
  `JSON value is not an integer as expected`.
- **Source:** `src/rpc/client.cpp` has no parameter-conversion entry for
  `getchaintxstats`, so `nblocks` is sent as a string. The RPC form works per
  `src/rpc/blockchain.cpp:1142`.
- **Confidence:** live for the failure; source for the cause.

### 1.4 `definecurrency` succeeds while DeFi is disabled; the reason for the later rejection is only in `debug.log`

- **Live:** with the notification oracle's DeFi switch on, `definecurrency`
  for a plain token (`options` 32, `proofprotocol` 2) builds and returns a
  transaction. `sendrawtransaction` then fails with only
  `16: bad-txns-failed-precheck`. The actual reason ("All DeFi functions
  temporarily disabled for security alert by notification oracle. Import
  rejected.") appears only in `debug.log` (`src/pbaas/pbaas.cpp:505-513`).
- **Suggestion:** have `definecurrency` (and `sendcurrency` conversions)
  refuse up front with that message, or pass the precheck reason back through
  the RPC error.
- **Confidence:** live.

### 1.5 `clearrawmempool` reads only the first entry of its cache list

- **Source:** `src/rpc/blockchain.cpp:754`: the loop over the cache names runs
  `for (int i = 0; i < params.size(); i++)` and reads `params[0][i]`.
  `params.size()` is the number of RPC arguments (1), not the length of the
  array, so only the first name is honoured.
  `clearrawmempool '["evidence","offermap"]'` clears the evidence cache only.
- **Also:** `mempool.clear()` at `:783` runs in every case, so passing a list
  narrows which caches are cleared but always empties the mempool. The help
  text reads as if the list selects what is cleared.
- **Confidence:** source only (not run; the command is destructive).

## 2. Defaults that can surprise or cost users

### 2.1 Identity commands fund themselves from the whole wallet when `sourceoffunds` is omitted

- **Source:** `registernamecommitment` (`src/rpc/pbaasrpc.cpp:15054`) and
  `registeridentity` (`:15530`) default the source to the wildcard `"*"`;
  `find_utxos` (`:7710-7718`) treats that as "all transparent addresses and
  IDs". `updateidentity` has the same default (`:16489`), and
  `revokeidentity` / `recoveridentity` go through it. The help text for the
  first two does say so ("if not specified, transparent wildcard "*" is used");
  the help for `updateidentity`, `revokeidentity` and `recoveridentity` does not.
- **Why it matters:** a wallet that holds several identities' funds (a service,
  an agent, a shared node) pays registration fees from whichever coins are
  selected, including funds held by other identities.
- **Suggestion:** say it in every command's help, and consider defaulting to
  the control address / the identity being updated.
- **Confidence:** source and help text. Live confirmation: see 5.1.

### 2.2 `makeoffer` silently ignores an `expiryheight` at or below the default

- **Source:** `src/rpc/pbaasrpc.cpp:8132-8136`: the value is used only if it is
  greater than the transaction's default expiry (current height + 20). A lower
  or past height is ignored without a message.
- **Confidence:** source only.

### 2.3 An identity or i-address in `primaryaddresses` is silently dropped

- **Source:** `src/key_io.cpp:818-826` keeps only public-key and key-hash
  destinations. Other entries vanish, which can leave fewer addresses than
  `minimumsignatures`.
- **Suggestion:** reject the request with an error instead.
- **Confidence:** source only.

### 2.4 `setgenerate` thread count and staking switch interact in ways the help does not describe

- **Source:** `src/rpc/mining.cpp:348-382`, `src/init.cpp:2394-2398`,
  `src/miner.cpp:4898-4971`.
  - `setgenerate true N` (N > 0) sets mining threads and does not turn staking on.
  - `setgenerate true 0` turns staking on and keeps any thread count stored
    earlier, so after `setgenerate true 4` it does not stop mining.
  - `setgenerate true` with no count reuses the stored count: 0 on a default
    daemon (staking only), all cores if started with `-gen`.
  - At start-up only `-mint` turns staking on; `gen=1` with `genproclimit=0`
    starts neither.
- The help says "setgenerate true with 0 genproclimit turns on staking" and
  nothing about the rest. Several community guides had it wrong in different
  directions.
- **Confidence:** source only (the audit does not change mining on a shared node).

### 2.5 `makeoffer` with `returntx` true still broadcasts a transaction

- **Source:** `src/rpc/pbaasrpc.cpp:8608-8626`: the preparatory transaction
  that commits the offered funds is added to the mempool and relayed before
  the `returntx` branch at `:8631`. The help says `returntx` "returns a
  transaction waiting for taker completion instead of posting".
- **Effect:** a caller who uses `returntx` as a dry run has already moved the
  offered funds into the offer commitment.
- **Confidence:** source only; to be confirmed live on testnet.

## 3. Help text that does not match the code

| Command | Help says | Actual | Confidence |
|---|---|---|---|
| `getcurrencyconverters` | Example: `getcurrencyconverters '["currency1","currency2",...]'` | That form fails with "Invalid first currency". Separate arguments work: `getcurrencyconverters "VRSCTEST" "USD"` | live |
| `registernamecommitment` | A commitment for a name that exists "may succeed, but will never be able to be used" | Refused up front: error -8 "Identity already exists." (`src/rpc/pbaasrpc.cpp:15047-15050`) | live |
| `decodescript` | Result has `asm` and `hex` | Neither is returned (P2PKH, cryptocondition and empty scripts tried) | live |
| `getmininginfo` | Result has `localsolps`, `networksolps` | A VerusHash chain returns `localhashps`, `networkhashps` (`src/rpc/mining.cpp:522-529`) | live |
| `processupgradedata` | Field `activationtime` | The code reads `activationtargettime` (`src/pbaas/pbaas.cpp:7352`) | source only |
| `getblockhashes` | `options` is "required" | Two or three arguments are accepted | source only |
| `definecurrency` | `idregistrationfees`, `idreferrallevels` are "required" | Both have defaults | source only |
| `getnewaddress` and the other account arguments | Any string other than `""` "will result in an error" | Any string is accepted; the check in `AccountFromValue` is commented out (`src/wallet/rpcwallet.cpp:130-136`) | live |
| `getidentitieswithaddress` | `unspent` "default=false" | The code defaults it to true (`src/rpc/pbaasrpc.cpp:18075`); the recovery and revocation variants default to false | source only (needs `-idindex=1`) |
| `signdata` | Usage block names the field `mmrhash` | The code reads `mmrhashtype` (`src/wallet/rpcwallet.cpp:1377`); the argument list further down the same help text has it right | source and help text |
| `updateidentity` | Nothing about content being replaced | `contentmultimap` is always cleared first (`src/rpc/pbaasrpc.cpp:16199-16206`); with `returntx` true and no `feeoffer`, no fee is calculated (`:16697-16698`) | source only |
| `getlaunchinfo` | Result fields `txid`, `voutnum`, `transactionproof` | The code returns `notarizationtxid`, `notarizationvoutnum`, `notarizationproof`, `exporttxid`, `exportvoutnum`, `exportproof`, … (`src/rpc/pbaasrpc.cpp:5225-5241`) | source only |
| `definecurrency` | `notarizationprotocol`: "if 2, currency can be minted by whoever controls the ID" (the `proofprotocol` text repeated) | The values are 1 = auto-notarization, 2 = notary confirmation, 3 = chain identity controls notarization (`src/pbaas/crosschainrpc.h:592-597`) | source and help text |
| `getcurrencytrust` | The currency list is "optional" | Exactly one argument is required (`src/rpc/pbaasrpc.cpp:18537`); pass `'[]'` for all | source only |
| `getpendingtransfers`, `getimports` | `chainname` is "optional … no parameter returns current chain" | Both refuse a call with no argument (`src/rpc/pbaasrpc.cpp:3265`, `:3710`) | source only |
| `sendcurrency` | `minconf` "default=1" | Starts at 0 (`src/rpc/pbaasrpc.cpp:11187`); raised to 1 only when the source is a z-address (`:12978`) | source only |
| `takeoffer` | Result key `hextx` | The code returns `tx` (with optional `errors`) or `txid`, plus `fee` (`src/rpc/pbaasrpc.cpp:9862`) | source only |
| `help walletpassphrase`, `walletlock`, `walletpassphrasechange` | "unknown command" on an unencrypted wallet | The commands are registered (`src/rpc/server.cpp:388-390`); `help` hides them until the wallet is encrypted, so the `help` listing shows 200 commands | live for the message, source for the rest |

## 4. Behaviour worth documenting upstream (not bugs)

- **A default identity cannot be revoked.** `revokeidentity` refuses an
  identity whose recovery authority is itself: "Identity's recovery authority
  is itself; revoking would make it irrecoverable"
  (`src/rpc/pbaasrpc.cpp:17068-17071`; live, with `returntx` true). The help
  for `revokeidentity` does not mention it, and identities are their own
  revocation and recovery authority by default.
- **The `namereservation` returned by `registernamecommitment` now always
  carries `version`** (the advanced reservation, root identities included).
  Older guides that build the object by hand without `version` fail with
  "Invalid commitment salt or referral ID", because the object is then parsed
  as the old form (`src/rpc/pbaasrpc.cpp:15304-15316`). Live for the output
  shape; source for the failure.
- **`updateidentity` always starts from an empty `contentmultimap`**
  (`src/rpc/pbaasrpc.cpp:16199-16206`): the new identity state holds only the
  content passed in that update. Source only; to be shown live.
- **Referral payouts on a root identity:** registrant pays 80; 20 goes to the
  referrer and 20 to the referrer's own referrer; 40 is the fee (live,
  registration tx `e91a30e6…bd23` on VRSCTEST).
- **`README.md` in the repository is stale:** it names VerusHash 2.0 and old
  reward figures, and gives a maximum supply of 83,540,184 VRSC that the audit
  could not reproduce from the v1.3.0 emission code (a sum over the mainnet
  eras gives about 84.5 million). One of the two numbers needs a source.
- **`minerids`, `notaries` and `refundfailedlaunch`** are no longer commands in
  v1.3.0 (`help <cmd>` answers "unknown command"). If that is intended, a line
  in the release notes would help downstream documentation.

- **`-enablefileencryption` is undocumented.** `signdata` with `filename`
  (`src/wallet/rpcwallet.cpp:1220`) and the file commands in
  `src/rpc/misc.cpp:719`, `:728` refuse to read any file unless the daemon was
  started with `-enablefileencryption`. The option is not registered in
  `src/init.cpp`, so `-help` does not list it, and the error
  ("Cannot read file: <path> for data output"; live for a missing path) does
  not name it.
- **Two different `MIN_RESERVE_RATIO` constants.**
  `src/pbaas/crosschainrpc.h:538` has 5%, `src/pbaas/reserves.h:1410` has 1%
  with the comment "we will not start a chain with less than 1% reserve
  ratio". Source only.
- **`definecurrency` field `notarizationreward`** appears in older examples but
  no source file reads it (0 matches in `src`).
- **Content removal has no documented RPC form.** There is no
  `contentmultimapremove` field (0 matches in `src`); a removal is a
  `contentmultimap` entry under `vrsc::identity.multimapremove`
  (`src/key_io.cpp:1259-1283`). The `updateidentity` help does not describe
  it, and community guides describe a top-level field that the daemon ignores
  without an error.

## 5. Open checks

### 5.1 Live run of a name commitment with no funding source

Approved by the wiki owner; waiting for the testnet node to answer again
(see 1.1). Result will be recorded here.
