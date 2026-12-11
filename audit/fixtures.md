# Sandbox fixtures

What to substitute for the page placeholders when running examples. Only values
created for this audit appear here. Rows marked *pending* do not exist yet:
examples that need them get verdict `pending-fixture`.

| Placeholder in pages | Substitute | Status |
|---|---|---|
| `<R-address>`, `<your-R-address>`, `YOUR_ADDRESS` | `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu` | ready (balance 0 until funded) |
| second / third R-address (multisig, counterparty) | — | *pending* |
| z-address (`zs…`) | — | *pending* |
| `myid@`, `YOUR_NAME@`, your own identity | — | *pending* (needs funds) |
| `recovery@`, `revocation@` authority identities | — | *pending* |
| sub-identity (`name.myid@`) | — | *pending* |
| `YOUR_TOKEN_NAME`, a token you control | — | *pending* |
| an open marketplace offer of yours | — | *pending* |
| a transaction you sent (`<txid>` of your own) | — | *pending* |

## Public chain data (always available, read-only)

| Need | Use |
|---|---|
| Native currency | `VRSCTEST` (testnet), `VRSC` (mainnet) |
| A block | height from `getblockcount`, or any height below it |
| A transaction | a txid from `getblock <height>` (the coinbase is always there) |
| A well-known identity | look one up by name with `getidentity`; do not take names from wallet listings |
| Chain ids | see `audit/truth/facts.md` |

Funding source for every spend, once funded: `RGpUcXT4cWi3uzajP3iUfkNqPyXwSi1Ncu`.
