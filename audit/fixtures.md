# Sandbox fixtures

What to substitute for the page placeholders when running examples. Only values
created for this audit appear here. Rows marked *pending* do not exist yet:
examples that need them get verdict `pending-fixture`.

| Placeholder in pages | Substitute | Status |
|---|---|---|
| `<R-address>`, `<your-R-address>`, `YOUR_ADDRESS` | `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu` | ready. Funded at block 1356291 by tx `cbce7ddf24b24a0c28ae287fb6aaa7f37a54d95e83c66750f813acefe4213459`: 1000 VRSCTEST plus USD, EUR, GBP, CAD, AUD, YEN (1000 each), GOLD (100), SUPERNET (10), kneipe (1) |
| second / third R-address (multisig, counterparty) | `RY2rfsz8k2uBkcVGtESAH6Mwzgxb3Fp3yb`, `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy` | ready (empty) |
| z-address (`zs…`) | `zs1k4wkjn3qkpafm7y0ukjjl59sycm37gffga87eg5vqsk424njzly3gn4fvfrr0q8v5n3cxwn9dzl` | ready (empty) |
| `myid@`, `YOUR_NAME@`, your own identity | `wikiaudit@` (`wikiaudit.VRSCTEST@`, i-address `iFLRqx76KiQZvToRcneN36CmZkHHTGXJvJ`), primary address `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu`, its own revocation and recovery authority. Registered at block 1356294 | ready for read-only lookups (`getidentity`, `getidentityhistory`, `getidentitycontent`, `verify*`). Changes to it are pass B |
| a second identity (counterparty) | `wikiaudit2@` (i-address `i6dSwHKEaoQPo8oX2pmKKanetUu5hrR8bn`), primary address `RY2rfsz8k2uBkcVGtESAH6Mwzgxb3Fp3yb`, registered at block 1356297 | ready for read-only lookups |
| an identity with separate revocation and recovery authorities | `wikiaudit3@` (i-address `i89W2w2MPMKyiqHtPGDFSN7GKERxcHQkz9`), primary address `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy`, revocation authority `wikiaudit@`, recovery authority `wikiaudit2@`, registered at block 1356308 (tx `e91a30e6289765d11be9468e99fa68d3e40a25ce748fe63483add2e191f2bd23`) | ready for read-only lookups; revoke and recover are run by the lead in pass B |
| sub-identity (`name.myid@`) | none | **not available** (needs a token; see above). `norun` / `defi-disabled` |
| `YOUR_TOKEN_NAME`, a token you control | none | **not available**: DeFi is disabled on the chain, token definitions are rejected. Use verdict `norun` / `defi-disabled` |
| an open marketplace offer of yours | — | *pending* |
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
