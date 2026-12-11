# Sandbox fixtures

What to substitute for the page placeholders when running examples. Only values
created for this audit appear here. Rows marked *pending* do not exist yet:
examples that need them get verdict `pending-fixture`.

| Placeholder in pages | Substitute | Status |
|---|---|---|
| `<R-address>`, `<your-R-address>`, `YOUR_ADDRESS` | `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu` | ready. Funded at block 1356291 by tx `cbce7ddf24b24a0c28ae287fb6aaa7f37a54d95e83c66750f813acefe4213459`: 1000 VRSCTEST plus USD, EUR, GBP, CAD, AUD, YEN (1000 each), GOLD (100), SUPERNET (10), kneipe (1) |
| second / third R-address (multisig, counterparty) | `RY2rfsz8k2uBkcVGtESAH6Mwzgxb3Fp3yb`, `RTmL4eskC4oj4DTp5b7fE3XQdyHmTMURPy` | ready (empty) |
| z-address (`zs…`) | `zs1k4wkjn3qkpafm7y0ukjjl59sycm37gffga87eg5vqsk424njzly3gn4fvfrr0q8v5n3cxwn9dzl` | ready (empty) |
| `myid@`, `YOUR_NAME@`, your own identity | `wikiaudit@` | *pending* (name commitment sent, registration not yet mined) |
| `recovery@`, `revocation@` authority identities | — | *pending* |
| sub-identity (`name.myid@`) | — | *pending* |
| `YOUR_TOKEN_NAME`, a token you control | — | *pending* |
| an open marketplace offer of yours | — | *pending* |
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
