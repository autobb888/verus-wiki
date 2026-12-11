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
