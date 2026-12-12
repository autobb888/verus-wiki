# Sandbox fixtures

What to substitute for the page placeholders when running examples. Only values
created for this audit appear here. Rows marked *pending* do not exist yet:
examples that need them get verdict `pending-fixture`.

| Placeholder in pages | Substitute | Status |
|---|---|---|
| `<R-address>`, `<your-R-address>`, `YOUR_ADDRESS` | `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu` | ready. Funded at block 1356291 by tx `cbce7ddf24b24a0c28ae287fb6aaa7f37a54d95e83c66750f813acefe4213459`: 1000 VRSCTEST plus USD, EUR, GBP, CAD, AUD, YEN (1000 each), GOLD (100), SUPERNET (10), kneipe (1) |
| second / third R-address (multisig, counterparty) | `RY2rfsz8k2uBkcVGtESAH6Mwzgxb3Fp3yb`, `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy` | ready (each holds a few VRSCTEST) |
| z-address (`zs…`) | `zs1k4wkjn3qkpafm7y0ukjjl59sycm37gffga87eg5vqsk424njzly3gn4fvfrr0q8v5n3cxwn9dzl` | ready (empty) |
| `myid@`, `YOUR_NAME@`, your own identity | `wikiaudit@` (`wikiaudit.VRSCTEST@`, i-address `iFLRqx76KiQZvToRcneN36CmZkHHTGXJvJ`), primary address `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu`, its own revocation and recovery authority. Registered at block 1356294 | ready for read-only lookups (`getidentity`, `getidentityhistory`, `getidentitycontent`, `verify*`). Changes to it are pass B |
| a second identity (counterparty) | `wikiaudit2@` (i-address `i6dSwHKEaoQPo8oX2pmKKanetUu5hrR8bn`), primary address `RY2rfsz8k2uBkcVGtESAH6Mwzgxb3Fp3yb`, registered at block 1356297 | ready for read-only lookups |
| an identity with separate revocation and recovery authorities | `wikiaudit3@` (i-address `i89W2w2MPMKyiqHtPGDFSN7GKERxcHQkz9`), primary address `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy`, revocation authority `wikiaudit@`, recovery authority `wikiaudit2@`, registered at block 1356308 (tx `e91a30e6289765d11be9468e99fa68d3e40a25ce748fe63483add2e191f2bd23`) | ready for read-only lookups; revoke and recover are run by the lead in pass B |
| sub-identity (`name.myid@`) | none | **not available** (needs a token; see above). `norun` / `defi-disabled` |
| `YOUR_TOKEN_NAME`, a token you control | none | **not available**: DeFi is disabled on the chain, token definitions are rejected. Use verdict `norun` / `defi-disabled` |
| an open marketplace offer of yours | offer `dd2774a05d00aa8c4ede6e02717173204700fb216bf5e52c636ccb980a0cd79a`: 1 VRSCTEST offered from the funding address for the identity `wikiaudit3@`, expires at block 1358191. Look it up with `getoffers "wikiaudit3@" false` (or `true` as the last argument for the transaction) | ready (read-only; do not take or close it) |
| the name commitment and registration transactions of `wikiaudit@` | commitment `e618d174cda84db7f04af89168fa2acd920fb81e11e74d8735e95e02d4cebaba`, registration `41f81eb254c992deab0dd5e9fa09f6d036e1ce267ac1c38d8d04f84c663281f5` | ready |
| a transaction involving your address | `cbce7ddf24b24a0c28ae287fb6aaa7f37a54d95e83c66750f813acefe4213459` (the funding tx, block 1356291) | ready |

## Public chain data (always available, read-only)

| Need | Use |
|---|---|
| Native currency | `VRSCTEST` (testnet), `VRSC` (mainnet) |
| A block | height from `getblockcount`, or any height below it |
| A transaction | a txid from `getblock <height>` (the coinbase is always there) |
| A well-known identity | look one up by name with `getidentity`; do not take names from wallet listings |
| Chain ids | see `audit/truth/facts.md` |

Auditors do not spend in pass A. Funding source for every spend in pass B: `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu`.

## State after the lead auditor's live checks (2026-12-11, about 23:50 UTC)

- `wikiaudit@` has two extra updates in its history (blocks 1356680 and 1356682). The first wrote hex `66697273742076616c7565` under key `iDy1hqQUpNoQUCesinzADwqKnCM3hfVc8f`; the second passed no content. `getidentity` now shows `"contentmultimap": {}`; `getidentitycontent "wikiaudit@"` still returns the value.
- `wikiaudit3@` was swapped to the funding address and back through two offers (blocks 1356686 and 1356688). Its primary address, revocation and recovery authorities are as in the table above.
- Address `RCoJ5ucKmVA8TEj41aNwbnxjtRt8mRasQt` (sandbox) holds 0.01115 VRSCTEST and an unused name commitment for `wikiauditnosrc` (tx `bcac35538b803ddc1e0334613b6d18c6183a53cab6477f55f39a69f8a7ee1df2`).
- 0.5 VRSCTEST of the funding address is locked in an offer commitment output (tx `352f9c3a0bf24bd23edb9c50645a44183efcb0180b0293e7c774f26cd91c95be`). `closeoffers` is on the never-run list.

## State at the end of pass B (2026-12-12, about 00:50 UTC, block 1356758)

- `wikiaudit@`: active, own revocation and recovery authority. Many content updates in its history (blocks 1356680 to 1356715) under keys `iDy1hqQUpNoQUCesinzADwqKnCM3hfVc8f` and `iNuBtcnafmqvP7F3QxxuZ8QmdrwJGXFFRR`, including removal entries (actions 1 to 4) and values of 5,500 to 5,573 bytes. Its current map holds one key with a 5,573-byte hex value.
- `wikiaudit2@`: unchanged.
- `wikiaudit3@`: active, primary address `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy`, revocation `wikiaudit@`, recovery `wikiaudit2@`, no lock, balance 0. Its history holds a delay lock, two revokes, one recovery that reset the authorities to itself, an update that restored them, an absolute lock, and a recovery with the authorities stated.
- `wikiauditnosrc@` (`iPiVpd42L8USkzhvXNttuQCgioesR3Xf9x`): new, registered from the name commitment of the no-source test, paid from the funding address (100 VRSCTEST). 2-of-3, registered over the funding address, R2 and R3; at block 1356763 R2 was replaced by `RNu5rcWYpdqymbM75kQHLPSfLCjibf4Mni`. Revocation `wikiaudit@`, recovery `wikiaudit2@`. Balance about 1.0 VRSCTEST after a raw-transaction spend of 0.4 to R2. `getidentity` shows `flags: 0`, `timelock: 1356757` (an unlock height that has passed; it can send).
- Balances: funding address about 328.4 VRSCTEST plus test currencies (999 USD), R2 about 47.6, R3 about 11.0 plus 1 USD, `RNu5rcWYpdqymbM75kQHLPSfLCjibf4Mni` 1.0, `RNX5482RkXouw3YoxTUgJd3Rxv2RJ7idq5` 0 (made by the `getnewaddress "label"` check), control address `RCoJ5ucKmVA8TEj41aNwbnxjtRt8mRasQt` 0.01115 (the owner's change from the no-source test; the commitment there is now used).
- Open offer left standing: `dd2774a0…d79a` (1 VRSCTEST for `wikiaudit3@`), expires at block 1358191. Do not take it. The currency-for-currency offer `d2b47719…b65a` was taken.
- 0.5 VRSCTEST of the funding address stays locked in the commitment output of the `makeoffer` `returntx` test (tx `352f9c3a…95be`); reclaiming it was not tried because `closeoffers` is on the never-run list.

## State after the flag-settlement tests (2026-12-12, about 01:50 UTC, block 1356784)

- `wikiaudit3@`: active, primary address `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy`, revocation `wikiaudit@`, recovery `wikiaudit2@`, no lock. It was revoked at block 1356782, updated while revoked at 1356783 (no change) and recovered at 1356784. It now holds about 0.15 VRSCTEST.
- The currency-for-currency offer of this test (`16adcfc2…cfaa`, 1 VRSCTEST for 1 USD) was taken from R3. R3 holds about 12.0 VRSCTEST and no USD; the funding address holds about 325.7 VRSCTEST and 1000 USD.
- The standing offer `dd2774a0…d79a` and the locked 0.5 VRSCTEST are unchanged.
