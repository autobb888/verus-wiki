---
label: Identity
icon: terminal
---

# Identity Commands

> **Placeholder convention:** Examples in this reference use `myid@` as your own identity, `recovery@` / `revocation@` as authority-role identities, `yourapp@` as an application namespace, `i...` to mark a placeholder i-address (substitute your own from `getidentity`), `<R-address>` / `<your-R-address>` for transparent R-addresses, and `<block-height>` for a placeholder block number. Commands shown were tested on VRSCTEST — only these project-specific values have been genericized.

---

## getidentitieswithaddress

> **Category:** Identity | **Version:** v1.3.0

Returns all identities that contain a specified address in their primary addresses. Requires the daemon to be started with `-idindex=1`.

**Syntax**
```bash
verus getidentitieswithaddress '{"address":"validprimaryaddress","fromheight":height,"toheight":height,"unspent":false}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | A valid primary address — returns all identities containing this address |
| fromheight | number | No | Default = 0. Search from this height forward only |
| toheight | number | No | Default = 0 (no limit). Search up to this height only |
| unspent | bool | No | Default = false. If true, only return active (unspent) ID UTXOs as of current block |

**Result**
```json
[
  {
    "identity": { ... },
    "txout": { "txhash": "...", "index": 0 }
  }
]
```

An array of matching identity objects, each with an additional `txout` field containing the transaction hash and output index.

**Examples**

**Basic Usage**
```bash
./verus -testnet getidentitieswithaddress '{"address":"<your-R-address>"}'

## Actual Output (tested on VRSCTEST)
## ERROR: requires -idindex=1 when starting the daemon
```

> **⚠️ This command requires the daemon to be started with `-idindex=1`.** Without this flag, the command returns an error. The identity index is not enabled by default because it increases disk usage and sync time.

**With Height Range and Unspent Filter**
```bash
./verus -testnet getidentitieswithaddress '{"address":"<your-R-address>","fromheight":920000,"toheight":930000,"unspent":true}'
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentitieswithaddress","params":[{"address":"<your-R-address>"}]}'
```

**Common Use Cases**
- **Reverse lookup**: Find which identities are controlled by a specific address
- **Audit**: Discover all identities a particular key controls
- **Multi-sig investigation**: Find identities that include a specific co-signer address

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `requires -idindex=1 when starting the daemon` | Daemon not started with identity index | Restart daemon with `-idindex=1` flag |
| `no valid PKH or PK address` | `address` is not a transparent R-address (an identity or i-address is refused) | Provide a valid transparent address |

**Related Commands**
- [getidentitieswithrecovery](identity.md#getidentitieswithrecovery) — Find identities by recovery authority
- [getidentitieswithrevocation](identity.md#getidentitieswithrevocation) — Find identities by revocation authority
- [getidentity](identity.md#getidentity) — Look up a specific identity by name or i-address

**Notes**
- **Requires `-idindex=1`** daemon flag. This builds an address-to-identity index on disk. Without it, the command cannot function.
- To enable: stop the daemon, restart with `verusd -testnet -idindex=1`. This may require a reindex on first run.
- The `unspent` parameter is useful for filtering out historical (spent) identity UTXOs and showing only the current active state.
- This is a "reverse lookup" — instead of looking up an identity by name, you find identities by one of their constituent addresses.

**Tested On**
- **VRSCTEST v1.3.0** — not run in the v1.3.0 audit (it needs a daemon started with `-idindex=1`); syntax checked against the v1.3.0 help text. Example output is from an earlier release.
- **Note:** Testing returned error because daemon was not started with `-idindex=1`

---

## getidentitieswithrecovery

> **Category:** Identity | **Version:** v1.3.0

Returns all identities where a specified identity is set as the recovery authority. Requires the daemon to be started with `-idindex=1`.

**Syntax**
```bash
verus getidentitieswithrecovery '{"identityid":"idori-address","fromheight":height,"toheight":height,"unspent":false}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| identityid | string | Yes | Name (e.g., `"recovery@"`) or i-address — returns all identities where this is the recovery authority |
| fromheight | number | No | Default = 0. Search from this height forward only |
| toheight | number | No | Default = 0 (no limit). Search up to this height only |
| unspent | bool | No | Default = false. If true, only return active (unspent) ID UTXOs |

**Result**
```json
[
  {
    "identity": { ... },
    "txout": { "txhash": "...", "index": 0 }
  }
]
```

An array of identity objects where the specified ID is the recovery authority.

**Examples**

**Basic Usage**
```bash
./verus -testnet getidentitieswithrecovery '{"identityid":"recovery@"}'

## Actual Output (tested on VRSCTEST)
## ERROR: requires -idindex=1 when starting the daemon
```

> **⚠️ Requires `-idindex=1` daemon flag.**

**Only Active Identities**
```bash
./verus -testnet getidentitieswithrecovery '{"identityid":"recovery@","unspent":true}'
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentitieswithrecovery","params":[{"identityid":"recovery@"}]}'
```

**Common Use Cases**
- **Recovery authority audit**: Find all identities you are responsible for recovering
- **Security review**: Check which identities depend on a specific recovery authority
- **Identity management**: Inventory all IDs under your recovery umbrella

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `requires -idindex=1 when starting the daemon` | Daemon not started with identity index | Restart daemon with `-idindex=1` |
| `no valid ID address` | `identityid` is not a name ending in `@` or an i-address | Verify the identity name or i-address |

**Related Commands**
- [getidentitieswithrevocation](identity.md#getidentitieswithrevocation) — Find identities by revocation authority
- [getidentitieswithaddress](identity.md#getidentitieswithaddress) — Find identities by primary address
- [getidentity](identity.md#getidentity) — Look up a specific identity

**Notes**
- **Requires `-idindex=1`** daemon flag. See [getidentitieswithaddress](identity.md#getidentitieswithaddress) for details.
- By default, an identity's recovery authority is set to itself. This means querying an identity like `"recovery@"` will return that identity itself, plus any others that have explicitly set it as their recovery authority.
- Recovery authority is the identity that can recover (regain control of) an identity if primary keys are compromised.

**Tested On**
- **VRSCTEST v1.3.0** — not run in the v1.3.0 audit (it needs a daemon started with `-idindex=1`); syntax checked against the v1.3.0 help text. Example output is from an earlier release.
- **Note:** Testing returned error because daemon was not started with `-idindex=1`

---

## getidentitieswithrevocation

> **Category:** Identity | **Version:** v1.3.0

Returns all identities where a specified identity is set as the revocation authority. Requires the daemon to be started with `-idindex=1`.

**Syntax**
```bash
verus getidentitieswithrevocation '{"identityid":"idori-address","fromheight":height,"toheight":height,"unspent":false}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| identityid | string | Yes | Name (e.g., `"revocation@"`) or i-address — returns all identities where this is the revocation authority |
| fromheight | number | No | Default = 0. Search from this height forward only |
| toheight | number | No | Default = 0 (no limit). Search up to this height only |
| unspent | bool | No | Default = false. If true, only return active (unspent) ID UTXOs |

**Result**
```json
[
  {
    "identity": { ... },
    "txout": { "txhash": "...", "index": 0 }
  }
]
```

An array of identity objects where the specified ID is the revocation authority.

**Examples**

**Basic Usage**
```bash
./verus -testnet getidentitieswithrevocation '{"identityid":"revocation@"}'

## Actual Output (tested on VRSCTEST)
## ERROR: requires -idindex=1 when starting the daemon
```

> **⚠️ Requires `-idindex=1` daemon flag.**

**Only Active Identities**
```bash
./verus -testnet getidentitieswithrevocation '{"identityid":"revocation@","unspent":true}'
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentitieswithrevocation","params":[{"identityid":"revocation@"}]}'
```

**Common Use Cases**
- **Revocation authority audit**: Find all identities you can revoke
- **Security review**: Understand the scope of a revocation authority's power
- **Key rotation planning**: Before changing a revocation authority, identify all affected identities

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `requires -idindex=1 when starting the daemon` | Daemon not started with identity index | Restart daemon with `-idindex=1` |
| `no valid ID address` | `identityid` is not a name ending in `@` or an i-address | Verify the identity name or i-address |

**Related Commands**
- [getidentitieswithrecovery](identity.md#getidentitieswithrecovery) — Find identities by recovery authority
- [getidentitieswithaddress](identity.md#getidentitieswithaddress) — Find identities by primary address
- [getidentity](identity.md#getidentity) — Look up a specific identity

**Notes**
- **Requires `-idindex=1`** daemon flag.
- Revocation authority is the identity that can *revoke* (disable) an identity. This is a critical security role.
- By default, an identity's revocation authority is set to itself. This means querying an identity like `"revocation@"` will return that identity itself, plus any others that have explicitly set it as their revocation authority.
- Revoking an identity prevents it from being used for signing or spending until it is recovered by the recovery authority.

**Tested On**
- **VRSCTEST v1.3.0** — not run in the v1.3.0 audit (it needs a daemon started with `-idindex=1`); syntax checked against the v1.3.0 help text. Example output is from an earlier release.
- **Note:** Testing returned error because daemon was not started with `-idindex=1`

---

## getidentity

> **Category:** Identity | **Version:** v1.3.0

Retrieves the full identity object for a given VerusID name or i-address, optionally at a specific block height and with transaction proof.

**Syntax**
```bash
verus getidentity "name@ || iid" (height) (txproof) (txproofheight)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| name@ \|\| iid | string | Yes | Name followed by "@" or i-address of an identity |
| height | number | No | Return identity as of this height. Default = current height. Use `-1` to include mempool. |
| txproof | bool | No | Default = false. If true, returns proof of the identity transaction. |
| txproofheight | number | No | Default = same as `height`. Height from which to generate a proof. |

**Result**
Returns a JSON object containing the full identity definition, status, and metadata.

```json
{
  "friendlyname": "myid.VRSCTEST@",
  "fullyqualifiedname": "myid.VRSCTEST@",
  "identity": {
    "version": 3,
    "flags": 0,
    "primaryaddresses": [
      "<R-address>"
    ],
    "minimumsignatures": 1,
    "name": "myid",
    "identityaddress": "i...",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "contentmap": {},
    "contentmultimap": { ... },
    "revocationauthority": "i...",
    "recoveryauthority": "i...",
    "timelock": 0
  },
  "status": "active",
  "canspendfor": true,
  "cansignfor": true,
  "blockheight": <block-height>,
  "txid": "51e1261ab8f5899dc7480b9b546f0b03a9c054fb160fd9f9dbdfec62d954379c",
  "vout": 0
}
```

**Key Fields**
| Field | Description |
|-------|-------------|
| `friendlyname` | Human-readable fully-qualified name |
| `identity.version` | Identity protocol version (3 = current) |
| `identity.flags` | Bitfield: `0` = normal, `0x1` = active currency (can issue subIDs), `0x2` = locked (timelock set), `0x4` = tokenized ID control, `0x8000` = revoked |
| `identity.primaryaddresses` | Addresses that control spending |
| `identity.minimumsignatures` | Required signatures for multi-sig |
| `identity.identityaddress` | The i-address of this identity |
| `identity.parent` | Parent namespace i-address |
| `identity.systemid` | i-address of the system (chain) the identity is homed on; on VRSCTEST for a root ID it equals `parent` |
| `identity.contentmap` | Key-value content stored on the identity |
| `identity.contentmultimap` | Multi-value content (hex-encoded VDXF data) |
| `identity.revocationauthority` | Identity that can revoke this ID |
| `identity.recoveryauthority` | Identity that can recover this ID |
| `identity.timelock` | `0` = no timelock. While the identity carries the locked flag (`flags` has `0x2`) this is the unlock delay in blocks set by `setunlockdelay`; once an unlock has been requested, or when `unlockatblock` was used, it is the block height the lock counts down to. See [setidentitytimelock](identity.md#setidentitytimelock) |
| `status` | `"active"` or `"revoked"` |
| `canspendfor` | Whether this wallet can spend for this identity |
| `cansignfor` | Whether this wallet can sign for this identity |
| `blockheight` | Block height of the latest identity transaction |
| `txid` | Transaction ID of the latest identity update |
| `vout` | Output index of the identity in that transaction |
| `proof` | Only present when `txproof` is true and the identity transaction is in a block |

**Examples**

**Basic Usage — Lookup by Name**
```bash
./verus -testnet getidentity "myid@"
```

**Lookup by i-Address**
```bash
./verus -testnet getidentity "i..."
```

**Lookup at a Specific Block Height**
```bash
## Get identity as it was at a specific block height (before any updates)
./verus -testnet getidentity "myid@" <block-height>

## Output shows empty contentmultimap (identity was freshly registered)
{
  "friendlyname": "myid.VRSCTEST@",
  "identity": {
    "version": 3,
    "primaryaddresses": ["<R-address>"],
    "name": "myid",
    "contentmultimap": {},
    ...
  },
  "blockheight": <block-height>,
  ...
}
```

**Include Mempool (Unconfirmed Updates)**
```bash
./verus -testnet getidentity "myid@" -1
```

**With Transaction Proof**
```bash
./verus -testnet getidentity "myid@" <block-height> true
```

**Lookup a SubID**
```bash
./verus -testnet getidentity "alice.yourapp@"
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentity","params":["myid@"]}'
```

**Common Use Cases**
- **Verify an identity exists** before sending funds
- **Check primary addresses** to confirm ownership
- **Inspect contentmultimap** for on-chain metadata (e.g., agent profiles, VDXF data)
- **Historical lookups** to see an identity's state at a past block height
- **Proof generation** for cross-chain or SPV verification

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Identity not found` | Name doesn't exist or is misspelled | Verify the name; remember to include `@` suffix |
| `Identity parameter must be valid friendly name or identity address: "..."` | The argument is not a name ending in `@` or an i-address | Check the name (include `@`) or the i-address format |

**Related Commands**
- [getidentityhistory](identity.md#getidentityhistory) — Get all historical versions of an identity
- [getidentitycontent](identity.md#getidentitycontent) — Get aggregated content across identity history
- [listidentities](identity.md#listidentities) — List identities in the local wallet
- [registernamecommitment](identity.md#registernamecommitment) — First step to registering a new identity

**Name Qualification**

Be careful with name qualification — it's the most common source of "Identity not found" errors:

- `"alice@"` → looks for a **top-level** identity called "alice"
- `"alice.yourapp@"` → looks for a **SubID** "alice" under the "yourapp" namespace
- `"alice.VRSCTEST@"` → fully qualified top-level name on testnet

These are different identities! If alice only exists as a SubID under yourapp, then `getidentity "alice@"` will return "Identity not found" while `getidentity "alice.yourapp@"` succeeds.

**Notes**
- The `@` suffix is required when looking up by name (e.g., `"myid@"` not `"myid"`).
- On VRSCTEST, names are displayed as `name.VRSCTEST@` in `fullyqualifiedname`.
- The `contentmultimap` stores hex-encoded data keyed by VDXF i-addresses. Decode the hex to see the actual content.
- When `flags` has bit `0x1`, the identity is an active currency and can issue subIDs. Bit `0x2` means the identity is locked, `0x4` tokenized ID control, `0x8000` revoked.
- `canspendfor` and `cansignfor` are wallet-relative — they indicate whether the *current wallet* has the keys.

**Tested On**
- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## getidentitycontent

> **Category:** Identity | **Version:** v1.3.0

Retrieves the aggregated content stored on an identity across all its historical updates, combining contentmap and contentmultimap values within a specified block range.

**Syntax**
```bash
verus getidentitycontent "name@ || iid" (heightstart) (heightend) (txproofs) (txproofheight) (vdxfkey) (keepdeleted)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| name@ \|\| iid | string | Yes | Name followed by "@" or i-address of an identity |
| heightstart | number | No | Default = 0. Only return content from this height forward (inclusive). |
| heightend | number | No | Default = 0 (max height). Only return content up to this height (inclusive). Use `-1` to include mempool. |
| txproofs | bool | No | Default = false. If true, returns proof of the identity transaction. |
| txproofheight | number | No | Default = "height". Height from which to generate a proof. |
| vdxfkey | string | No | Default = null. Filter for specific VDXF key content only. If the argument is given it must be a VDXF key i-address: any other value, including `"*"` or an empty string, is refused with `vdxfkey parameter must be a valid i-address`. |
| keepdeleted | bool | No | Default = false. If true, also returns deleted content items. It is the 7th argument, so a `vdxfkey` i-address must be passed before it. |

**Result**
Returns identity metadata plus a combined `contentmultimap` aggregated from all identity updates in the specified range. Unlike `getidentity` which shows only the latest state, this command collects *all* content values ever written across updates.

```json
{
  "fullyqualifiedname": "myid.VRSCTEST@",
  "status": "active",
  "canspendfor": true,
  "cansignfor": true,
  "blockheight": <block-height>,
  "fromheight": 0,
  "toheight": 926957,
  "txid": "51e1261ab8f5899dc7480b9b546f0b03a9c054fb160fd9f9dbdfec62d954379c",
  "vout": 0,
  "identity": {
    "version": 3,
    "name": "myid",
    "identityaddress": "i...",
    "contentmultimap": {
      "iKLo9XnNwzec2dj92kX9QQpng5EfU8XHxo": [
        "7b2276657273696f6e223a22312e30222c2274797065223a224149204167656e74227d",
        "7b2276657273696f6e223a22312e30222c2274797065223a224149204167656e74227d",
        "..."
      ]
    },
    "..."
  }
}
```

**Important:** The `contentmultimap` in this response aggregates values from *every* identity update in the height range. This means duplicate entries appear if the same key was included in multiple updates. The `fromheight` and `toheight` fields confirm the search range.

**Examples**

**Basic Usage**
```bash
./verus -testnet getidentitycontent "myid@"
```

**Content from a Specific Height Range**
```bash
## Only get content added between blocks 925000 and 926000
./verus -testnet getidentitycontent "myid@" 925000 926000
```

**Include Mempool Content**
```bash
./verus -testnet getidentitycontent "myid@" 0 -1
```

**Filter by VDXF Key**
```bash
## iKLo9XnNwzec2dj92kX9QQpng5EfU8XHxo is the i-address of `vrsc::system.agent.profile`, a built-in Verus system VDXF key — `getvdxfid` produces the same hash for everyone
./verus -testnet getidentitycontent "myid@" 0 0 false 0 "iKLo9XnNwzec2dj92kX9QQpng5EfU8XHxo"
```

**Include Deleted Content**
```bash
## keepdeleted is the 7th argument, after vdxfkey, which must be an i-address (not "*")
./verus -testnet getidentitycontent "myid@" 0 0 false 0 "iKLo9XnNwzec2dj92kX9QQpng5EfU8XHxo" true
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentitycontent","params":["myid@"]}'
```

**Common Use Cases**
- **Audit trail**: See all content ever written to an identity across all updates
- **Content aggregation**: Collect all service listings, profile data, or VDXF records
- **Selective queries**: Use `vdxfkey` to search for specific content types
- **Forensic analysis**: Use `keepdeleted` to recover removed content

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Identity not found` | Name doesn't exist | Verify the name with `@` suffix |
| Empty contentmultimap | Identity has no on-chain content | This is valid — the identity simply has no stored data |

**Related Commands**
- [getidentity](identity.md#getidentity) — Get current state of an identity (latest update only)
- [getidentityhistory](identity.md#getidentityhistory) — Get full identity objects at each update point

**Notes**
- Unlike `getidentity` which returns only the *current* content, `getidentitycontent` aggregates across all updates. This means you'll see duplicate entries for content that was present in multiple updates.
- Content values are hex-encoded. Decode with standard hex-to-string conversion.
- The `vdxfkey` parameter is useful for efficiently querying a specific data type without downloading all content.
- `keepdeleted` is valuable for auditing — content that was removed in a later update can still be retrieved.

**Tested On**
- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## getidentityhistory

> **Category:** Identity | **Version:** v1.3.0

Retrieves the complete history of an identity, returning the full identity object at each update point within a specified block range.

**Syntax**
```bash
verus getidentityhistory "name@ || iid" (heightstart) (heightend) (txproofs) (txproofheight)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| name@ \|\| iid | string | Yes | Name followed by "@" or i-address of an identity |
| heightstart | number | No | Default = 0. Only return history from this height forward (inclusive). |
| heightend | number | No | Default = 0 (max height). Only return history up to this height (inclusive). Use `-1` to include mempool. |
| txproofs | bool | No | Default = false. If true, returns proof of each identity transaction. |
| txproofheight | number | No | Default = "height". Height from which to generate proofs. |

**Result**
Returns identity metadata plus a `history` array containing the full identity object at each update, in chronological order.

```json
{
  "fullyqualifiedname": "myid.VRSCTEST@",
  "status": "active",
  "canspendfor": true,
  "cansignfor": true,
  "blockheight": <block-height>,
  "txid": "51e1261ab8f5899dc7480b9b546f0b03a9c054fb160fd9f9dbdfec62d954379c",
  "vout": 0,
  "history": [
    {
      "identity": {
        "version": 3,
        "name": "myid",
        "contentmultimap": {}
      },
      "blockhash": "208172af9b283a1f06e5775f532134d6858393b076808fe415ea960dcca74125",
      "height": <block-height>,
      "output": {
        "txid": "b4af174d4bee117a8f6bd4fa47e5f0195d1409302aca4aeba08acd391e5c9954",
        "voutnum": 0
      }
    },
    {
      "identity": {
        "version": 3,
        "name": "myid",
        "contentmultimap": {
          "iKLo9XnNwzec2dj92kX9QQpng5EfU8XHxo": ["..."]
        }
      },
      "blockhash": "00000000e60e18baa0daa50c6d55186face08c2f6d39ddc2557021cef7ef1130",
      "height": <block-height>,
      "output": { "txid": "edcfe0a06a...", "voutnum": 0 }
    }
  ]
}
```
*(Output truncated — example identity had multiple historical updates across a range of blocks)*

**History Entry Fields**
| Field | Description |
|-------|-------------|
| `identity` | Full identity object at that point in time |
| `blockhash` | Hash of the block containing this update |
| `height` | Block height of this update |
| `output.txid` | Transaction ID of the identity UTXO |
| `output.voutnum` | Output index in the transaction |

**Examples**

**Full History**
```bash
./verus -testnet getidentityhistory "myid@"
```

**History in a Block Range**
```bash
## Only show updates between blocks 925000 and 926000
./verus -testnet getidentityhistory "myid@" 925000 926000
```

**Include Mempool**
```bash
./verus -testnet getidentityhistory "myid@" 0 -1
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentityhistory","params":["myid@"]}'
```

**Common Use Cases**
- **Track identity changes** over time (address changes, content updates, authority changes)
- **Audit revocation/recovery authority changes** for security analysis
- **Reconstruct timeline** of content updates to an identity
- **Detect unauthorized modifications** by comparing expected vs. actual state at each point

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Identity not found` | Name doesn't exist | Verify name with `@` suffix |
| Empty history array | No updates in the specified range | Widen the block range |
| `Identity not found` (with a range) | The whole range lies before the identity was registered | Use a range that includes or follows the registration block |

**Related Commands**
- [getidentity](identity.md#getidentity) — Get current identity state only
- [getidentitycontent](identity.md#getidentitycontent) — Get aggregated content across updates

**Notes**
- Each entry in the `history` array represents a complete snapshot of the identity at that block height. You can see exactly what changed between updates by diffing consecutive entries.
- Without `heightstart`, the first entry is the identity registration (creation) transaction. With a `heightstart` the list begins at the first update at or after that height, so the registration is not included.
- Multiple updates can occur at the same block height — for example, if an identity has a key rotation and a content update in the same block.
- For identities with many updates, the response can be large. Use `heightstart`/`heightend` to limit scope.

**Tested On**
- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## getidentitytrust

> **Category:** Identity | **Version:** v1.3.0

Retrieves identity trust/rating settings for the local node. These settings control which identities the node will sync data for, acting as a local allowlist/blocklist system.

**Syntax**
```bash
verus getidentitytrust '["id",...]'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| ids | string array | Yes (may be empty) | Only returns rating values for the listed IDs. An empty array `[]` returns all ratings. The argument itself cannot be left out: the command takes exactly one argument. |

**Result**
```json
{
  "setratings": { "id": JSONRatingObject, ... },
  "identitytrustmode": 0
}
```

| Field | Description |
|-------|-------------|
| `setratings` | Key-value object mapping identity IDs to their rating objects |
| `identitytrustmode` | `0` = no restriction on sync, `1` = only sync IDs rated approved, `2` = sync all IDs except those on block list |

**Examples**

**Get All Trust Settings**
```bash
./verus -testnet getidentitytrust '[]'

## Returns an object with "setratings" (empty when no ratings are set) and "identitytrustmode"
```

**Query Specific Identity**
```bash
./verus -testnet getidentitytrust '["myid@"]'

## Same object; "setratings" lists only the IDs you asked about that have a rating
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"getidentitytrust","params":[["myid@"]]}'
```

**Common Use Cases**
- **Check trust configuration**: See which identities are allowed/blocked for sync
- **Audit node settings**: Verify trust mode before deploying
- **Content filtering**: Use in conjunction with `setidentitytrust` to control what data your node syncs

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Parse error | Malformed JSON array | Ensure proper JSON: `'["id1","id2"]'` |
| Empty `setratings` | No trust ratings configured | This is normal for a default node — trust mode 0 means no restrictions |
| `Invalid ID in filter: ...` | An entry in the array is not a name ending in `@` or an i-address | Fix the entry |

**Related Commands**
- [setidentitytrust](identity.md#setidentitytrust) — Set trust ratings for identities
- [getidentity](identity.md#getidentity) — Look up an identity

**Notes**
- When no trust ratings are configured and `identitytrustmode` is 0, the node syncs all identity data without restriction.
- Trust mode 1 (allowlist) is the most restrictive — only explicitly approved IDs sync.
- Trust mode 2 (blocklist) syncs everything except blocked IDs.
- This is a **local node setting** — it does not affect the blockchain or other nodes.
- When no ratings are set the command still returns the object: `setratings` is empty and `identitytrustmode` shows the current mode (it does not return empty output).

**Tested On**
- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## listidentities

> **Category:** Identity | **Version:** v1.3.0

Lists all identities in the local wallet, with options to filter by spending, signing, or watch-only capability.

**Syntax**
```bash
verus listidentities (includecanspend) (includecansign) (includewatchonly)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| includecanspend | bool | No | Default = true. Include identities the wallet can spend/authorize for. |
| includecansign | bool | No | Default = true. Include identities the wallet can only sign for (but not spend). |
| includewatchonly | bool | No | Default = false. Include identities the wallet can neither sign nor spend, but watches or co-signs for. |

**Result**
Returns an array of identity objects with wallet-specific status fields.

```json
[
  {
    "identity": {
      "version": 3,
      "flags": 0,
      "primaryaddresses": ["<R-address>"],
      "minimumsignatures": 1,
      "name": "myid",
      "identityaddress": "i...",
      "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
      "contentmap": {},
      "contentmultimap": { "..." },
      "revocationauthority": "i...",
      "recoveryauthority": "i...",
      "timelock": 0
    },
    "blockheight": <block-height>,
    "txid": "51e1261ab8f5899dc7480b9b546f0b03a9c054fb160fd9f9dbdfec62d954379c",
    "status": "active",
    "canspendfor": true,
    "cansignfor": true
  },
  {
    "identity": {
      "name": "yourapp",
      "flags": 1,
      "identityaddress": "i...",
      "..."
    },
    "blockheight": 926587,
    "status": "active",
    "canspendfor": true,
    "cansignfor": true
  },
  {
    "identity": {
      "name": "mymultisig",
      "primaryaddresses": [
        "<R-address-1>",
        "<R-address-2>"
      ],
      "minimumsignatures": 2,
      "..."
    },
    "status": "active",
    "canspendfor": false,
    "cansignfor": true
  }
]
```
*(Output truncated — test wallet contained 10 identities including myid@, yourapp@, alice.yourapp@, bob.yourapp@, and others)*

**Notable Observations from Testing**
- `canspendfor: true` — wallet has enough keys to meet `minimumsignatures`
- `canspendfor: false, cansignfor: true` — wallet has *some* keys but not enough (e.g., `mymultisig@` requires 2 of 2 sigs, wallet only has 1 key)
- SubIDs (like `alice.yourapp@`) appear alongside top-level IDs

**Examples**

**List All Spendable Identities (Default)**
```bash
./verus -testnet listidentities
```

**Only Signable (Not Spendable)**
```bash
./verus -testnet listidentities false true false
```

**Include Watch-Only**
```bash
./verus -testnet listidentities true true true
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"listidentities","params":[true]}'
```

**Common Use Cases**
- **Wallet inventory**: See all identities controlled by this wallet
- **Multi-sig audit**: Identify which identities the wallet can sign for but not fully spend
- **Application startup**: Enumerate available identities for a user interface

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Empty array `[]` | No identities in wallet | Register an identity or import keys |
| Wallet not loaded | Wallet is encrypted/locked | Unlock wallet with `walletpassphrase` |

**Related Commands**
- [getidentity](identity.md#getidentity) — Get details for a specific identity
- [registernamecommitment](identity.md#registernamecommitment) — Begin registering a new identity
- [registeridentity](identity.md#registeridentity) — Complete identity registration

**Notes**
- This command only shows identities for which the local wallet has relevant keys. It does **not** search the entire blockchain.
- The distinction between `canspendfor` and `cansignfor` matters for multi-sig identities. A wallet might hold 1 of 2 required keys — it can sign but not spend alone.
- SubIDs (e.g., `alice.yourapp@`) appear in the list if the wallet holds their keys, even if the parent identity is a different wallet.
- The `flags` field value of `1` indicates the identity has the `activecurrency` flag (can issue subIDs).

**Tested On**
- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## recoveridentity

> **Category:** Identity | **Version:** v1.3.0

⚠️ **SENSITIVE** — Recover a revoked VerusID by providing a new identity definition with updated keys.

> **⚠️ Always pass `sourceoffunds`.** If it is omitted, v1.3.0 uses the wildcard `"*"`: the transaction fee may be paid from **any transparent address and any identity this wallet can spend for**. `recoveridentity` hands the work to `updateidentity`, which applies this default (`src/rpc/pbaasrpc.cpp:17178`, `:16487-16490`). Pass `returntx`, `tokenrecover` and `feeoffer` before it to reach position 5.

> **⚠️ State the new authorities in the JSON, or you lose them.** `recoveridentity` builds the new identity from the JSON you give it, not from the old identity: a `revocationauthority` or `recoveryauthority` you leave out becomes the identity itself (`src/key_io.cpp:1383-1384`), and `primaryaddresses` must be present (`src/pbaas/identity.h:757`). Observed on VRSCTEST in v1.3.0: recovering an identity that had separate revocation and recovery authorities with only `name` and `primaryaddresses` reset **both** authorities to the identity itself, and the identity could not be revoked again afterwards (`Identity's recovery authority is itself; revoking would make it irrecoverable`). Name the revocation and recovery authorities again if you want to keep them. This is the opposite of `updateidentity`, which keeps fields you leave out.

**Syntax**
```bash
verus recoveridentity "jsonidentity" (returntx) (tokenrecover) (feeoffer) (sourceoffunds)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| jsonidentity | object | Yes | New identity definition with updated keys/addresses |
| returntx | bool | No | If true, return signed tx instead of broadcasting. Default: false |
| tokenrecover | bool | No | If true, use tokenized ID control token for recovery. Default: false |
| feeoffer | value | No | Non-standard fee amount |
| sourceoffunds | string | No | Transparent or private address to source fees from. **Default: transparent wildcard `"*"`** (any transparent address and any identity the wallet can spend for) |

**Result**
```
transactionid    (string) txid if returntx is false, or hex transaction if returntx is true
```

**Examples**

**Recovery is only possible on revoked identities**

**Basic Usage (keep the existing authorities by naming them)**
```bash
## Recover a revoked identity with new primary addresses. Name the revocation and
## recovery authorities again: leaving them out resets both to the identity itself.
## Arguments after the JSON: returntx, tokenrecover, feeoffer, sourceoffunds
./verus -testnet recoveridentity '{"name":"myname", "primaryaddresses":["<new-R-address>"], "minimumsignatures":1, "revocationauthority":"myrevoker@", "recoveryauthority":"myrecoverer@"}' false false 0 "<funding-R-address>"
```

**Full Recovery with New Authorities**
```bash
./verus -testnet recoveridentity '{
  "name": "myname",
  "primaryaddresses": ["<new-R-address>"],
  "minimumsignatures": 1,
  "revocationauthority": "newrevoker@",
  "recoveryauthority": "newrecoverer@"
}' false false 0 "<funding-R-address>"
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"recoveridentity","params":[{"name":"myname","primaryaddresses":["RNewAddr"],"minimumsignatures":1,"revocationauthority":"myrevoker@","recoveryauthority":"myrecoverer@"},false,false,0,"RFundingAddr"]}' -H 'content-type: text/plain;' http://127.0.0.1:27486/
```

**Common Use Cases**
- **Key compromise recovery** — revoke the identity, then recover with fresh keys
- **Key rotation** — revoke + recover as a way to completely rotate all identity keys
- **Regain access** — recover an identity that was revoked (intentionally or by revocation authority)

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Not authorized | Wallet doesn't hold recovery authority keys | Import the recovery authority's private key |
| `Identity must be revoked in order to recover : <name>` | Cannot recover an identity that isn't revoked | Revoke first with `revokeidentity` |
| Identity not found | Invalid name or i-address | Check the identity name/address |

**Related Commands**
- [`revokeidentity`](#revokeidentity) — Revoke an identity (required before recovery)
- [`updateidentity`](#updateidentity) — Update identity (for non-revoked IDs)
- [`getidentity`](#getidentity) — Check current identity status

**Notes**
- Recovery requires the **recovery authority** keys — not the primary keys or revocation authority
- The identity must be in a **revoked state** before it can be recovered
- Recovery lets you set **completely new** primary addresses, effectively rotating all keys
- You can also change the revocation and recovery authorities during recovery. Authorities you do not name are **reset to the identity itself**, not kept
- This is the last line of defense — if both primary keys AND recovery authority are compromised, the identity is lost
- Best practice: set recovery authority to a cold-storage identity or a trusted multisig
- For subIDs, include the `parent` field (same gotcha as `updateidentity`)

**Tested On**
- ⚠️ Not tested (requires a revoked identity)
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## registeridentity

> **Category:** Identity | **Version:** v1.3.0

Register a new VerusID identity on-chain using a prior name commitment.

> **⚠️ Always pass `sourceoffunds`.** If the fourth argument is omitted, v1.3.0 uses the wildcard `"*"`: the registration fee may be paid from **any transparent address and any identity this wallet can spend for** (`src/rpc/pbaasrpc.cpp:15528-15531`). Pass `false` (or `true` for `returntx`) and a fee offer (`0` means "standard price") before it to reach the fourth argument.

**Price:** a root identity costs **100** (VRSC on mainnet, VRSCTEST on testnet). With a referral identity the registrant pays **80**; 20 of that goes to each referrer level (up to 3 levels: the referrer, then the referrers above it) and the remainder is the registration fee. `feeoffer` is the total registration amount you offer: it must be at least the standard price (100, or 80 with a referral), otherwise the daemon refuses with `Fee offer must be at least ...`. If omitted or 0, the standard price is used.

**Syntax**
```bash
verus registeridentity "jsonidregistration" (returntx) (feeoffer) (sourceoffunds)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| jsonidregistration | object | Yes | JSON object containing txid, namereservation, and identity definition |
| returntx | bool | No | If true, return signed tx hex instead of broadcasting. Default: false |
| feeoffer | amount | No | Total registration amount to offer (including the referral share). Must be at least the standard price: 100, or 80 with a referral. If omitted or 0, the standard price is used |
| sourceoffunds | string | No | Address or identity to source funds from. **Default: transparent wildcard `"*"` (any transparent address and any identity the wallet can spend for).** Pass it explicitly |

**jsonidregistration Structure** (copy `namereservation` unchanged from the `registernamecommitment` output)
```json
{
  "txid": "hexid",
  "namereservation": {
    "name": "namestr",
    "salt": "hexstr",
    "referral": "identityID",
    "parent": "parent-i-address",
    "nameid": "iAddress",
    "version": 1
  },
  "identity": {
    "name": "namestr",
    "primaryaddresses": ["Raddress"],
    "minimumsignatures": 1,
    "revocationauthority": "nameorID",
    "recoveryauthority": "nameorID",
    "privateaddress": "zs-address"
  }
}
```

**Result**
```
transactionid    (string) The transaction ID of the registration
```

**Examples**

**⚠️ UNTESTED — Registration requires a prior `registernamecommitment` and costs VRSC**

**Two-Step Registration Process**
```bash
## Step 1: Create a name commitment (returns txid, salt, etc.)
## Arguments: name, controladdress, referralidentity, parentnameorid, sourceoffunds
./verus -testnet registernamecommitment "myname" "controladdress" "referralID@" "" "controladdress"

## Step 2: Register using the commitment output
./verus -testnet registeridentity '{
  "txid": "commitment_txid_hex",
  "namereservation": {
    "name": "myname",
    "salt": "salt_from_commitment",
    "referral": "referralID@",
    "parent": "parent_from_commitment",
    "nameid": "nameid_from_commitment",
    "version": 1
  },
  "identity": {
    "name": "myname",
    "primaryaddresses": ["<your-R-address>"],
    "minimumsignatures": 1,
    "version": 3
  }
}' false 0 "<your-R-address>"
## false = broadcast, 0 = standard fee offer, last argument = sourceoffunds
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"registeridentity","params":[{"txid":"hexid","namereservation":{"version":1,"name":"myname","parent":"parenti","salt":"hexsalt","referral":"","nameid":"nameidi"},"identity":{"name":"myname","primaryaddresses":["Raddr"],"minimumsignatures":1}},false,0,"Raddr"]}' -H 'content-type: text/plain;' http://127.0.0.1:27486/
```

**Common Use Cases**
- **Creating a new VerusID** — the standard way to register an identity after name commitment
- **Multisig identity** — specify multiple `primaryaddresses` and set `minimumsignatures` > 1
- **With referral** — include a referral identity for fee discount

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Name commitment not found | Invalid txid | Create a new `registernamecommitment` |
| Name already registered | Someone registered the name first | Choose a different name |
| Insufficient funds | Not enough VRSC for registration fee | Fund the wallet or specify `sourceoffunds` |
| Must wait for commitment to be mined | Commitment tx not yet confirmed | Wait for at least 1 confirmation |
| `Invalid commitment salt or referral ID` | `namereservation` was edited (for example `version` was removed) or does not match the commitment | Paste the `namereservation` object from `registernamecommitment` unchanged |
| `Fee offer must be at least ...` | `feeoffer` is below the standard price (100, or 80 with a referral) | Raise it, or omit it / pass `0` |
| `bad-txns-inputs-spent` | Two registrations were sent back to back from the same funding address | Wait for the first to confirm, then retry |

**Related Commands**
- [`registernamecommitment`](#registernamecommitment) — Step 1: create a name commitment (required before registeridentity)
- [`getidentity`](#getidentity) — Look up a registered identity
- [`updateidentity`](#updateidentity) — Modify an existing identity
- [`listidentities`](#listidentities) — List identities in wallet

**Notes**
- Registration is a **two-step process**: first `registernamecommitment`, then `registeridentity`
- The name commitment must be mined (1 confirmation) before registration
- A name commitment stays usable until the name is registered by someone; it does not expire after a number of blocks
- The registration price is 100 on both mainnet and testnet (80 with a referral); `feeoffer` cannot go below it
- Identity names are **case-insensitive** and unique per parent chain
- Once registered, an identity cannot be deleted, only revoked/recovered

**Tested On**
- Run on VRSCTEST sandbox identities during the v1.3.0 audit (registrations with and without a referral, and with a `feeoffer` below the price)
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## registernamecommitment

> **Category:** Identity | **Version:** v1.3.0

Registers a name commitment, which is the required first step for registering a new VerusID. The commitment hides the desired name in a hash to prevent front-running by miners, while ensuring fair name registration.

> **⚠️ Always pass `sourceoffunds`.** If the fifth argument is omitted, v1.3.0 uses the wildcard `"*"`: the commitment may be funded from **any transparent address and any identity this wallet can spend for**, not only from `controladdress` (`src/rpc/pbaasrpc.cpp:15053-15055`). When `sourceoffunds` is given, only that address is spent and the change returns to it. To reach the fifth argument, pass empty strings (`""`) for the optional `referralidentity` and `parentnameorid` you do not use.

**Syntax**
```bash
verus registernamecommitment "name" "controladdress" ("referralidentity") ("parentnameorid") ("sourceoffunds")
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| name | string | Yes | The unique name to commit to. If an identity with that name already exists the daemon refuses with `Identity already exists.` (the built-in help text says it "may succeed"; v1.3.0 does not). |
| controladdress | address | Yes | Address that controls this commitment. Must be in the current wallet. **Not necessarily the address that will control the final ID.** Change may go to this address. |
| referralidentity | identity | No | Friendly name or i-address used as referral — lowers network cost of the ID. |
| parentnameorid | currency | No | Parent namespace name or i-address (PBaaS only). Dictates issuance rules & pricing. |
| sourceoffunds | address/id | No | Address (or identity) to use as the source of funds. **Default: transparent wildcard `"*"` (any transparent address and any identity the wallet can spend for).** Pass it explicitly. |

**Result**
```json
{
  "txid": "hexid",
  "namereservation": {
    "version": 1,
    "name": "namestr",
    "parent": "parent-i-address",
    "salt": "hexstr",
    "referral": "identityaddress",
    "nameid": "address"
  }
}
```

| Field | Description |
|-------|-------------|
| `txid` | Transaction ID of the commitment transaction |
| `namereservation.version` | Reservation format version. Keep it: `registeridentity` needs the object exactly as returned |
| `namereservation.name` | The name being committed to |
| `namereservation.parent` | i-address of the parent namespace (for a root identity, the network's own i-address) |
| `namereservation.salt` | Random salt used to hide the commitment (keep this!) |
| `namereservation.referral` | Referral identity address (empty string if none was provided) |
| `namereservation.nameid` | The i-address the identity will have if registered |

Pass the `namereservation` object to `registeridentity` unchanged. If `version` is dropped, the daemon reads it as the older plain form, the commitment hash no longer matches, and registration fails with `Invalid commitment salt or referral ID`.

**Examples**

**Basic Name Commitment**
```bash
## No sourceoffunds: falls back to the "*" wildcard (see the warning above)
./verus -testnet registernamecommitment "mynewid" "<your-R-address>"
```

**Commitment Funded Only From One Address (recommended)**
```bash
## Two empty strings skip referralidentity and parentnameorid; the 5th argument is sourceoffunds
./verus -testnet registernamecommitment "mynewid" "<your-R-address>" "" "" "<your-R-address>"
```

**With Referral Identity**
```bash
./verus -testnet registernamecommitment "mynewid" "<your-R-address>" "myid@"
```

**SubID Under a Parent Namespace**
```bash
./verus -testnet registernamecommitment "newname" "<your-R-address>" "" "yourapp@"
```

**RPC (curl)**
```bash
curl -s -u rpcuser:rpcpassword \
  -X POST http://localhost:18843 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":"wiki","method":"registernamecommitment","params":["mynewid","<your-R-address>"]}'
```

**Common Use Cases**
- **Step 1 of identity registration**: Always required before `registeridentity`
- **Name squatting prevention**: The commitment-reveal scheme prevents miners from stealing names
- **SubID creation**: Use `parentnameorid` to create identities under a namespace you control

**Two-Step Registration Process**
1. **`registernamecommitment`** — Creates a hidden commitment (this command)
2. Wait for the commitment to be mined (at least 1 confirmation)
3. **`registeridentity`** — Reveals the name and completes registration using the commitment output

```bash
## Step 1: Commit (sourceoffunds given as the 5th argument)
./verus -testnet registernamecommitment "myname" "RMyAddress..." "" "" "RMyAddress..."

## Step 2: Wait for confirmation, then register. Paste the namereservation object
## from step 1 exactly as returned (version, name, parent, salt, referral, nameid).
./verus -testnet registeridentity '{"txid":"<txid>","namereservation":{"version":1,"name":"myname","parent":"<parent>","salt":"<salt>","referral":"","nameid":"<nameid>"},"identity":{"name":"myname","primaryaddresses":["RMyAddress..."],"minimumsignatures":1}}' false 0 "RMyAddress..."
```

**Name Rules**
Names must **not** have:
- Leading, trailing, or multiple consecutive spaces
- Any of these characters: `\ / : * ? " < > | @`

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Insufficient funds` | Not enough VRSC/VRSCTEST in wallet | Fund the control address |
| `Invalid name` | Name contains forbidden characters | Remove special characters (see Name Rules above) |
| `Invalid Verus address` | Control address not valid | Use a valid R-address from the current wallet |
| `Identity already exists.` | The name is already registered | Choose another name. (Check availability with `getidentity` first.) |

**Related Commands**
- [registeridentity](identity.md#registeridentity) — Step 2: Complete registration using the commitment
- [getidentity](identity.md#getidentity) — Check if a name is already taken
- [listidentities](identity.md#listidentities) — List identities in your wallet

**Notes**
- **Save the output!** The `namereservation` object (especially `salt`) is required for `registeridentity`. If lost, the commitment is wasted.
- The commitment must be mined before you can register. Wait for at least 1 block confirmation.
- Creating a commitment does **not** guarantee the name — someone else could register it first if they had an earlier commitment.
- The `controladdress` receives change from the commitment transaction. It does not need to be a primary address of the final identity.
- A commitment stays usable until the name is registered by someone. It does not expire after a number of blocks.
- The commitment itself costs only the network fee (0.0001). The registration price is paid later by `registeridentity`: **100 VRSC on mainnet and 100 VRSCTEST on testnet** for a root identity. With a referral identity the registrant pays 80; 20 of it goes to each referrer level (up to 3 levels, the referrer and the referrers above it), and the rest is the registration fee. See [registeridentity](identity.md#registeridentity).
- The command was run on VRSCTEST during the v1.3.0 audit with all five arguments and `sourceoffunds` set to a single address; only that address was spent.

**Tested On**
- **VRSCTEST v1.3.0** — run in the v1.3.0 audit (December 2026)

---

## revokeidentity

> **Category:** Identity | **Version:** v1.3.0

⚠️ **DESTRUCTIVE** — Revoke a VerusID, disabling it from signing, spending, or being used for authentication until recovered.

> **⚠️ Always pass `sourceoffunds`.** If it is omitted, v1.3.0 uses the wildcard `"*"`: the transaction fee may be paid from **any transparent address and any identity this wallet can spend for**. `revokeidentity` hands the work to `updateidentity`, which applies this default (`src/rpc/pbaasrpc.cpp:17073-17083`, `:16487-16490`). Pass the earlier optional arguments (`returntx`, the token argument and `feeoffer`) to reach position 5; with `returntx` false, `0` for `feeoffer` keeps the automatic fee (`src/rpc/pbaasrpc.cpp:16695-16715`).

> **An identity that is its own recovery authority cannot be revoked.** This is the default for new identities. The daemon refuses with `Identity's recovery authority is itself; revoking would make it irrecoverable` (error -8; `src/rpc/pbaasrpc.cpp:17068-17071`), unless the identity has tokenized ID control. Give the identity a recovery authority other than itself (with `updateidentity`) before you need to revoke it.

**Syntax**
```bash
verus revokeidentity "nameorID" (returntx) (tokenrevoke) (feeoffer) (sourceoffunds)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| nameorID | string | Yes | The identity name (e.g., `myid@`) or i-address to revoke |
| returntx | bool | No | If true, return signed tx instead of broadcasting. Default: false |
| tokenrevoke | bool | No | If true, use tokenized ID control token for revocation. Default: false |
| feeoffer | value | No | Non-standard fee amount |
| sourceoffunds | string | No | Transparent or private address to source fees from. **Default: transparent wildcard `"*"`** (any transparent address and any identity the wallet can spend for) |

**Result**
```
transactionid    (string) txid if returntx is false, or hex transaction if returntx is true
```

**Examples**

**⚠️ This is a destructive operation**

**Basic Usage**
```bash
## Revoke an identity (CAUTION: identity becomes unusable until recovered)
## Arguments after the name: returntx, tokenrevoke, feeoffer, sourceoffunds
./verus -testnet revokeidentity "myidentity@" false false 0 "<funding-R-address>"
```

**Dry Run (inspect before broadcasting)**
```bash
## Return transaction hex without broadcasting
./verus -testnet revokeidentity "myidentity@" true
```

**Token-Based Revocation**
```bash
## Use tokenized control token for revocation authority (errors if the wallet holds none)
./verus -testnet revokeidentity "myidentity@" false true
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"revokeidentity","params":["myidentity@"]}' -H 'content-type: text/plain;' http://127.0.0.1:27486/
```

**Common Use Cases**
- **Compromised identity** — immediately revoke if private keys are stolen
- **Security lockdown** — revoke to prevent any transactions while investigating a breach
- **Pre-recovery** — revoke before using `recoveridentity` to rotate keys

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Not authorized | Wallet doesn't hold revocation authority keys | Import the revocation authority's private key |
| Identity not found | Invalid name or i-address | Check the identity name/address |
| `Identity's recovery authority is itself; revoking would make it irrecoverable` | The identity's recovery authority is the identity itself (the default) | Set a different recovery authority with `updateidentity` first |
| Already revoked | Identity is already in revoked state | Use `recoveridentity` to restore |
| `No spendable tokenized ID control currency for revoke in wallet` | `tokenrevoke` is true but the wallet holds no control token for the identity | Use `false` for `tokenrevoke`, or hold the control token |

**Related Commands**
- [`recoveridentity`](#recoveridentity) — Recover a revoked identity with new keys
- [`updateidentity`](#updateidentity) — Update identity (a revoked identity cannot send or sign; recover it first)
- [`getidentity`](#getidentity) — Check identity status (flags will show revoked state)

**Notes**
- **This is a destructive operation** — a revoked identity cannot sign, spend funds, or authenticate
- Revocation requires the **revocation authority** keys, not the primary keys
- After revocation, only `recoveridentity` (using the **recovery authority**) can restore the identity
- It's good practice to set revocation and recovery authorities to **different** identities for security. The recovery authority must in any case be an identity other than the one being revoked
- Identity names must be given with `@` (or as an i-address); the command refuses anything that is not an identity (`Invalid JSON ID parameter`)
- Use `returntx true` to inspect the transaction before committing
- Revocation is an on-chain transaction — it takes effect once mined
- The revocation and recovery authority design means even if primary keys are compromised, you can revoke and recover

**Tested On**
- ⚠️ Not tested (destructive operation)
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## setidentitytimelock

> **Category:** Identity | **Version:** v1.3.0

Enable timelocking and unlocking of fund access for an on-chain VerusID. Provides time-delayed security against unauthorized spending.

> **⚠️ Always pass `sourceoffunds`.** If it is omitted, v1.3.0 uses the wildcard `"*"`: the transaction fee may be paid from **any transparent address and any identity this wallet can spend for**. `setidentitytimelock` hands the work to `updateidentity`, which applies this default (`src/rpc/pbaasrpc.cpp:16978`, `:16487-16490`). The arguments are `"id@"`, the JSON object, `returntx`, `feeoffer`, `sourceoffunds`: pass `returntx` and `feeoffer` to reach the fifth.

**Syntax**
```bash
verus setidentitytimelock "id@" '{"unlockatblock": height}' (returntx) (feeoffer) (sourceoffunds)
verus setidentitytimelock "id@" '{"setunlockdelay": blocks}' (returntx) (feeoffer) (sourceoffunds)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| id@ | string | Yes | The identity name or i-address to timelock |
| unlockatblock | number | No* | Absolute block height at which the ID unlocks. Countdown starts immediately when mined |
| setunlockdelay | number | No* | Number of blocks to delay after an unlock request before funds become spendable. From 0 to 11,563,200 (60 x 24 x 22 x 365, about 22 years of 1-minute blocks); `0` is treated as 1 |
| returntx | bool | No | If true, return signed tx instead of broadcasting. Default: false |
| feeoffer | value | No | Non-standard fee amount |
| sourceoffunds | string | No | Transparent or private address to source fees from. **Default: transparent wildcard `"*"`** (any transparent address and any identity the wallet can spend for) |

*One of `unlockatblock` or `setunlockdelay` must be specified, but not both.

**Result**
```
hexstring    (string) txid if returntx is false, or hex serialized transaction if returntx is true
```

**Examples**

**⚠️ Timelocking is a sensitive operation that restricts fund access**

**Set an Unlock Delay (Recommended for Security)**
```bash
## Require 100 blocks (~100 minutes) delay after unlock request before spending.
## Arguments after the JSON: returntx, feeoffer, sourceoffunds
./verus -testnet setidentitytimelock "myid@" '{"setunlockdelay": 100}' false 0 "<funding-R-address>"
```
Afterwards `getidentity` shows `flags: 2` and `timelock: 100`. A locked identity can still be updated, but it cannot send: `sendcurrency` from it is refused with `Cannot send currency from a locked identity`.

**Set Absolute Unlock Time**
```bash
## Lock until block 1000000 — countdown starts immediately
./verus -testnet setidentitytimelock "myid@" '{"unlockatblock": 1000000}' false 0 "<funding-R-address>"
```

**Unlock a Delayed Identity**
```bash
## Set unlockatblock to the current block height (getblockcount) to begin the unlock delay countdown
./verus -testnet setidentitytimelock "myid@" '{"unlockatblock": 926957}' false 0 "<funding-R-address>"
```
The daemon ignores the number you pass. The identity unlocks at the unlock transaction's expiry height (about 20 blocks ahead) plus the delay: with a delay of 3, `getidentity` showed `flags: 0` and `timelock` = request height + 1 + 20 + 3. Sending stays refused until that height has passed, then works.

**Dry Run**
```bash
## Without a fifth argument the fee may be paid from any address or identity in the wallet
./verus -testnet setidentitytimelock "myid@" '{"setunlockdelay": 100}' true
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"setidentitytimelock","params":["myid@",{"setunlockdelay":100}]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Cold storage security** — lock an identity so funds can't be spent instantly even if keys are compromised
- **Delayed withdrawal** — give yourself a window to revoke if unauthorized unlock is detected
- **Service integration** — services can check lock status and refuse transfers when locked

**Two Locking Modes**

**`setunlockdelay` (Relative Lock)**
- Sets a **delay period** (in blocks) that must pass after an unlock request
- Unlock request = calling `setidentitytimelock` with `unlockatblock` set to the current block height (accepted on a delay-locked identity; the number is ignored)
- The delay countdown **only starts** when you actively request unlock. The identity then unlocks at the unlock transaction's expiry height (about 20 blocks ahead) plus the delay, so the wait is the delay plus about 20 blocks; `getidentity` shows `flags: 0` and `timelock` = that height
- Best for: ongoing security (like a time-lock safe)

**`unlockatblock` (Absolute Lock)**
- Locks until a **specific block height**
- Countdown starts **immediately** when the transaction is mined
- On an identity that is **not** delay-locked, the height must be above the transaction's expiry height: less than about 21 blocks ahead is refused with `Identity update would be refused by consensus: check the lock state and unlock height ...`; use at least current tip + 25. Sending is refused until that height has passed
- On a delay-locked identity, `unlockatblock` is the unlock request (see above)
- Best for: scheduled unlocks or initiating the unlock process

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| `Either "setunlockdelay" or "unlockatblock" must have a non-zero value and not both` | Both, or neither, of `unlockatblock` and `setunlockdelay` was provided | Use exactly one |
| `Unlock delay must be from 0 to 11563200` | `setunlockdelay` is negative or above the maximum | Use a smaller delay |
| `Identity update would be refused by consensus: check the lock state and unlock height ...` | Setting an absolute lock with `unlockatblock` on an identity that is not delay-locked, with a height less than about 21 blocks above the current tip (it must be above the transaction's expiry height) | Use a height at least 25 blocks ahead |
| `Cannot send currency from a locked identity` | Sending from a delay-locked identity (`flags: 2`), or from one whose `timelock` height has not passed yet | Wait for the unlock, or revoke (which clears the lock) |
| Not authorized | Wallet doesn't hold identity's signing keys | Import the primary key |
| Identity not found | Invalid name or i-address | Verify the identity exists |

**Related Commands**
- [`getidentity`](#getidentity) — Check current timelock status in identity flags
- [`updateidentity`](#updateidentity) — General identity updates
- [`revokeidentity`](#revokeidentity) — Revoke/recover can bypass timelock

**Notes**
- Timelocking is **per-chain** — it does not affect the same identity exported to other chains
- A timelocked identity **cannot send** (`Cannot send currency from a locked identity`); it can still be updated (a transaction builds)
- **Locked funds can still stake** — timelocking does not prevent staking rewards
- A timelock ends when its unlock height has passed (for a delay lock, after an unlock request). The other way out is the identity's **revocation authority**: revoking a timelocked identity works and clears the lock at once (`getidentity` then shows `flags: 32768`, `timelock: 0`), and the recovery authority can then recover it with new primary addresses
- There is no other mechanism to cancel or shorten a timelock once set
- Services supporting VerusID authentication may also honor the lock status for non-spending operations
- Average block time on Verus is ~60 seconds, so ~1440 blocks ≈ 1 day
- Use `getidentity` to check the current lock state and timelock parameters

**Tested On**
- Delay lock run on a VRSCTEST sandbox identity during the v1.3.0 audit; absolute lock and unlock request also run
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## setidentitytrust

> **Category:** Identity | **Version:** v1.3.0

Set trust ratings for VerusIDs and configure identity trust mode for wallet sync filtering.

**Syntax**
```bash
verus setidentitytrust '{"clearall": bool, "setratings":{"id":JSONRatingObject,...}, "removeratings":["id",...], "identitytrustmode": n}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| clearall | bool | No | If true, clears all wallet trust lists before applying changes |
| setratings | object | No | Key-value pairs of identity names/addresses to rating objects |
| removeratings | array | No | Array of identity names/addresses to remove from trust list |
| identitytrustmode | number | No | 0 = no restriction, 1 = only sync approved IDs, 2 = sync all except blocked |

**Trust Modes**
| Mode | Behavior |
|------|----------|
| 0 | No restriction on identity sync (default) |
| 1 | Only sync identities rated as approved |
| 2 | Sync all identities except those on the block list |

**Result**
```
No return on success, error on failure.
```

**Examples**

**Set Trust Rating for an Identity**
```bash
## Set trust level for myid@
./verus -testnet setidentitytrust '{"setratings":{"myid@":{"trustlevel":2}}, "identitytrustmode":0}'

## Actual Output (tested on VRSCTEST)
## (no output — success returns nothing)
```

**Remove Trust Ratings**
```bash
./verus -testnet setidentitytrust '{"removeratings":["myid@"]}'
```

**Clear All and Set Fresh**
```bash
./verus -testnet setidentitytrust '{"clearall":true, "setratings":{"myid@":{"trustlevel":1}}, "identitytrustmode":1}'
```

**Read Trust Ratings**
```bash
## Use getidentitytrust to read (separate command)
./verus -testnet getidentitytrust '["myid@"]'
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"setidentitytrust","params":[{"setratings":{"myid@":{"trustlevel":2}},"identitytrustmode":0}]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Whitelist identities** — approve specific IDs for sync in restrictive mode
- **Block spam identities** — add untrusted IDs to block list with mode 2
- **Wallet sync optimization** — limit which identities your wallet tracks

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Invalid JSON | Malformed JSON input | Validate JSON syntax |
| Unknown identity | Identity name doesn't resolve | Use i-address instead |

**Related Commands**
- `getidentitytrust` — Read current trust ratings and mode
- [`getidentity`](#getidentity) — Look up identity details

**Notes**
- Trust ratings are **local to your wallet** — they don't affect the blockchain
- Trust mode controls which identities your wallet syncs/tracks
- Mode 1 (approved only) is the most restrictive — useful for resource-constrained nodes
- The `setratings` and `removeratings` operations can be combined in a single call
- `clearall` is processed first, then `setratings`, then `removeratings`
- Success returns no output (null) — check with `getidentitytrust` to confirm

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## signdata

> **Category:** Identity | **Version:** v1.3.0

Sign data with a VerusID or t-address using advanced options including VDXF keys, bound hashes, hash type selection, and MMR (Merkle Mountain Range) support.

**Syntax**
```bash
verus signdata '{"address":"id@", "message":"data", ...}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | VerusID (e.g., `myid@`) or t-address to sign with |
| message | string | No* | Plain text message to sign |
| filename | string | No* | File path to sign |
| messagehex | string | No* | Hex-encoded data to sign |
| messagebase64 | string | No* | Base64-encoded data to sign |
| datahash | string | No* | Pre-computed 256-bit hex hash to sign directly |
| vdxfdata | string | No* | VDXF-encoded data to sign |
| prefixstring | string | No | Extra string hashed during signature (must be supplied for verification) |
| vdxfkeys | array | No | Array of VDXF key i-addresses to bind to signature |
| vdxfkeynames | array | No | Array of VDXF key names or friendly IDs |
| boundhashes | array | No | Array of hex hashes to bind to signature |
| hashtype | string | No | `sha256` (default), `sha256D`, `blake2b`, or `keccak256` |
| encrypttoaddress | string | No | Sapling address to encrypt data to |
| createmmr | bool | No | If true, creates MMR from multiple data items |
| mmrdata | array | No | Array of data objects for MMR signing |
| mmrsalt | array | No | Salt values for MMR leaf privacy |
| mmrhashtype | string | No | Hash type for MMR (default: blake2b). The usage line of the built-in help spells it `mmrhash`, but the daemon reads `mmrhashtype` (`src/wallet/rpcwallet.cpp:1377`) |
| signature | string | No | Current partial signature for multisig IDs |
| priormmr | array | No | Prior MMR data (currently UNIMPLEMENTED in daemon) |

*One data parameter is required.

**Result**
```json
{
  "signaturedata": {
    "version": 1,
    "systemid": "iAddress",
    "hashtype": 5,
    "signaturehash": "hexhash",
    "identityid": "iAddress",
    "signaturetype": 1,
    "signature": "base64sig"
  },
  "system": "VRSCTEST",
  "systemid": "iAddress",
  "hashtype": "sha256",
  "hash": "hexhash",
  "identity": "name@",
  "canonicalname": "name@",
  "address": "iAddress",
  "signatureheight": 926957,
  "signatureversion": 2,
  "signature": "base64sig"
}
```

**Examples**

**Basic Usage — Sign a Message**
```bash
## Command
./verus -testnet signdata '{"address":"myid@", "message":"Hello from myid - testing signdata for wiki docs"}'

## Actual Output (tested on VRSCTEST)
{
  "signaturedata": {
    "version": 1,
    "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "hashtype": 5,
    "signaturehash": "6972221095db42a7c97bd325ab7b6c641d3372be2ae0b435f7696c90789260c6",
    "identityid": "i...",
    "signaturetype": 1,
    "signature": "AgXtJA4AAUEfK2i7aQevRK3PPJFttLTRk7bkXeKE8vMPd+KE3fobhnViIM496FCXFN4TN2Nh0iQ5fOlcc8VHJqCOTEDa03gvrQ=="
  },
  "system": "VRSCTEST",
  "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "hashtype": "sha256",
  "hash": "6972221095db42a7c97bd325ab7b6c641d3372be2ae0b435f7696c90789260c6",
  "identity": "myid.VRSCTEST@",
  "canonicalname": "myid.vrsctest@",
  "address": "i...",
  "signatureheight": 926957,
  "signatureversion": 2,
  "signature": "AgXtJA4AAUEfK2i7aQevRK3PPJFttLTRk7bkXeKE8vMPd+KE3fobhnViIM496FCXFN4TN2Nh0iQ5fOlcc8VHJqCOTEDa03gvrQ=="
}
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"signdata","params":[{"address":"myid@","message":"hello world"}]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Data attestation** — sign arbitrary data with a VerusID for provable authorship
- **VDXF-bound signatures** — bind signatures to specific VDXF data types
- **Multi-object MMR** — sign multiple pieces of data in a single Merkle Mountain Range
- **Encrypted data** — sign and encrypt data to a Sapling address

**signdata vs signmessage**
| Feature | signdata | signmessage |
|---------|----------|-------------|
| Output format | Full JSON with signaturedata | Simple hash + signature |
| Signature version | v2 (includes system context) | v1 (simple) |
| VDXF keys | ✅ | ❌ |
| Bound hashes | ✅ | ❌ |
| Hash type selection | ✅ | ❌ (SHA256 only) |
| MMR support | ✅ | ❌ |
| Verification | `verifysignature` (with `message` or `datahash`) | `verifymessage` |

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| No data to sign | Missing message/filename/datahash | Provide at least one data parameter |
| Not authorized | Wallet doesn't hold signing keys for identity | Import the private key |
| Identity not found | Invalid identity name or address | Verify the identity exists |

**Related Commands**
- [`verifysignature`](#verifysignature) — Verify a signdata signature (with `message` or the `datahash` from the output)
- [`signmessage`](#signmessage) — Simpler message signing (v1 signatures)
- [`signfile`](#signfile) — Simple file signing

**Notes**
- Returns **signature version 2** which includes system context in the hash — this means the hash differs from a simple SHA256 of the message
- To verify with `verifysignature`, pass either the original `message` or the `hash` field from the `signdata` output as `datahash`: both verify. `verifysignature` hashes `message` the same way `signdata` did, so the message must be given exactly as signed (and with the same `hashtype` and `prefixstring`, if you set them)
- The `signaturedata` field contains the raw serialized signature data
- `signatureheight` records the block height at signing time, used for identity state verification
- Supports multisig via the `signature` parameter — pass partial signatures for accumulation

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## signfile

> **Category:** Identity | **Version:** v1.3.0

Generate a SHA256D hash of a file and sign it with a VerusID or t-address.

**Syntax**
```bash
verus signfile "address or identity" "filepath/filename" ("currentsig")
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | t-address or VerusID (e.g., `myid@`) to sign with |
| filename | string | Yes | Path to local file to sign |
| cursig | string | No | Current partial signature (base64) for multisig IDs |

**Result**
```json
{
  "hash": "hexhash",
  "signature": "base64sig"
}
```

**Examples**

**Basic Usage**
```bash
## Command
./verus -testnet signfile "myid@" "/tmp/verus_test_sign.txt"

## Actual Output (tested on VRSCTEST)
{
  "hash": "720949abdd085252234efa73c02059fdc876f3c2295dd413e020d04292620c5d",
  "signature": "Ae0kDgABQR+9rcThasA9w0KYb/90a4QGRWUKgt3WZnRZOE+YDvKXKVhWMKMT15PT2MkO+Ru4i9cnt/XsGO2pMyDo42VmQ186"
}
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"signfile","params":["myid@","/tmp/verus_test_sign.txt"]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Document signing** — prove authorship or approval of a file
- **Software releases** — sign binaries or archives for verification
- **Audit trails** — create verifiable signatures for compliance documents

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| File not found | Invalid file path | Use absolute path accessible to the daemon |
| Not authorized | Wallet doesn't hold signing keys | Import the private key |
| Identity not found | Invalid identity name | Check spelling and chain suffix |

**Related Commands**
- [`verifyfile`](#verifyfile) — Verify a file signature
- [`signmessage`](#signmessage) — Sign a text message instead
- [`signdata`](#signdata) — Advanced signing with VDXF keys, bound hashes, etc.

**Notes**
- The hash returned is **SHA256** (not SHA256D, despite using SHA256D internally for signing)
- The file must be accessible to the **daemon process**, not just the CLI
- The daemon must be started with `-enablefileencryption=1`. Without it every call fails with `Cannot read file: <path> for data output`, before the file is looked at (`src/rpc/misc.cpp:726-734`)
- Use `verifyfile` with the same file path and signature to verify
- Supports multisig accumulation via the `cursig` parameter
- The signature encodes the block height at signing time for identity state verification

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## signmessage

> **Category:** Identity | **Version:** v1.3.0

Sign a message with the private key of a t-address or the authorities present in this wallet for a VerusID.

**Syntax**
```bash
verus signmessage "address or identity" "message" ("currentsig")
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | t-address or VerusID (e.g., `myid@`) to sign with |
| message | string | Yes | The message text to sign |
| cursig | string | No | Current partial signature (base64) for multisig IDs |

**Result**
```json
{
  "hash": "hexhash",
  "signature": "base64sig"
}
```

**Examples**

**Basic Usage**
```bash
## Command
./verus -testnet signmessage "myid@" "Hello from myid - testing signmessage for wiki docs"

## Actual Output (tested on VRSCTEST)
{
  "hash": "c7eb4997c9887fc59c2c02e397e44735f70a0173f547a1402170e120221bd48c",
  "signature": "Ae0kDgABQSDPV6z9gmeWVtGt6SaLiRk78JnsSf8LwCQjSeGj3Bja+WkFKg8jl0M1e+z/z6OzfQVjeW+rp26qg5mWxzrD1QAE"
}
```

**Verify the Signed Message**
```bash
./verus -testnet verifymessage "myid@" "Ae0kDgABQSDPV6z9gmeWVtGt6SaLiRk78JnsSf8LwCQjSeGj3Bja+WkFKg8jl0M1e+z/z6OzfQVjeW+rp26qg5mWxzrD1QAE" "Hello from myid - testing signmessage for wiki docs"
## Output: true
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"signmessage","params":["myid@","Hello from myid"]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Authentication** — prove you control a VerusID
- **Message attestation** — sign statements or agreements
- **Off-chain verification** — create portable proofs of identity

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Private key not available | Wallet doesn't hold signing keys | Import the private key or unlock wallet |
| Identity not found | Invalid identity name | Check spelling, include chain suffix if needed |
| Wallet locked | Wallet is encrypted and locked | Run `walletpassphrase` first |

**Related Commands**
- [`verifymessage`](#verifymessage) — Verify a signmessage signature
- [`verifyhash`](#verifyhash) — Verify using the hash directly
- [`signdata`](#signdata) — Advanced signing with VDXF keys, bound hashes, etc.
- [`signfile`](#signfile) — Sign a file instead of a message

**Notes**
- Returns a **v1 simple signature** — use `verifymessage` (not `verifysignature`) to verify
- The hash is SHA256 of the message
- For advanced features (VDXF keys, bound hashes, hash type selection), use `signdata` instead
- Supports multisig accumulation — pass partial signatures via `cursig`
- The signature embeds the block height at signing time

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## updateidentity

> **Category:** Identity | **Version:** v1.3.0

Update an existing VerusID's properties on-chain (primary addresses, authorities, content, flags, etc.).

> **⚠️ Always pass `sourceoffunds`.** If the fifth argument is omitted, v1.3.0 uses the wildcard `"*"`: the transaction fee may be paid from **any transparent address and any identity this wallet can spend for** (`src/rpc/pbaasrpc.cpp:16487-16490`). The same default applies to `revokeidentity`, `recoveridentity` and `setidentitytimelock`, which all run through this command. Pass `returntx`, `tokenupdate` and `feeoffer` before it; with `returntx` false, `0` for `feeoffer` keeps the automatic fee (`src/rpc/pbaasrpc.cpp:16695-16715`).

**Syntax**
```bash
verus updateidentity "jsonidentity" (returntx) (tokenupdate) (feeoffer) (sourceoffunds)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| jsonidentity | object | Yes | New definition of the identity (only changed fields needed alongside `name`) |
| returntx | bool | No | If true, return signed tx instead of broadcasting. Default: false. Without a `feeoffer` the returned transaction has only the identity input and output and pays no fee; pass a `feeoffer` if it should carry one |
| tokenupdate | bool | No | If true, use tokenized ID control token for authority. Default: false. Only valid for an identity that has tokenized ID control (`flags` bit `0x4`); otherwise the daemon refuses with `Can only use ID control token for ID that has tokenized ID control on this chain` |
| feeoffer | value | No | Non-standard fee amount |
| sourceoffunds | string | No | Transparent or private address to source fees from. **Default: transparent wildcard `"*"`** (any transparent address and any identity the wallet can spend for) |

**jsonidentity Fields**
```json
{
  "name": "identityname",
  "parent": "iAddress",
  "primaryaddresses": ["Raddress", ...],
  "minimumsignatures": 1,
  "revocationauthority": "nameorID",
  "recoveryauthority": "nameorID",
  "privateaddress": "zs-address",
  "contentmultimap": { ... },
  "flags": 0
}
```

**Result**
```
hexstring    (string) txid if returntx is false, or hex serialized transaction if returntx is true
```

**Examples**

**Basic Usage — Update a Root ID**
```bash
## Update myid@ identity (root-level ID on VRSCTEST)
## (replace i... with a VDXF key from your namespace, e.g. yourapp::data.v1.owner)
## Arguments after the JSON: returntx, tokenupdate, feeoffer, sourceoffunds
./verus -testnet updateidentity '{"name":"myid", "contentmultimap":{"i...":["226172694022"]}}' false false 0 "<funding-R-address>"
```

**⚠️ CRITICAL: SubID Updates Require `parent` Field**
```bash
## WRONG — This will fail silently or update the wrong identity:
./verus -testnet updateidentity '{"name":"alice.yourapp"}'

## CORRECT — SubIDs MUST include the parent field:
./verus -testnet updateidentity '{"name":"alice", "parent":"i..."}'
```

> **⚠️ SubID Gotcha:** When updating a sub-identity (e.g., `alice.yourapp@`), you **must** include the `"parent"` field with the parent identity's i-address. Without it, the daemon will look for a root identity named "alice" instead of the subID "alice.yourapp". This is the most common source of errors with `updateidentity`.

**Token-Based Update**
```bash
## Use tokenized control token instead of key-based authority.
## An identity without tokenized ID control is refused: "Can only use ID control token for ID that has tokenized ID control on this chain"
./verus -testnet updateidentity '{"name":"myid"}' false true 0 "<funding-R-address>"
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"updateidentity","params":[{"name":"myid","contentmultimap":{"i...":["226172694022"]}},false,false,0,"RFundingAddr"]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Rotate keys** — change `primaryaddresses` to new addresses for security
- **Add content** — store data in `contentmultimap` using VDXF keys
- **Change authorities** — update `revocationauthority` or `recoveryauthority`
- **Enable multisig** — add multiple addresses and increase `minimumsignatures`
- **Set private address** — add a shielded `privateaddress` for receiving private funds

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| Identity not found | Wrong name or missing `parent` for subIDs | Include `parent` i-address for sub-identities |
| Not authorized | Wallet doesn't hold signing keys for identity | Import the private key or use `tokenupdate` |
| Identity is revoked | A revoked identity cannot send or sign; only its recovery authority can make it active again | Use `recoveridentity` first |
| Insufficient funds | Not enough for transaction fee | Fund the wallet or specify `sourceoffunds` |

**Related Commands**
- [`getidentity`](#getidentity) — View current identity state before/after update
- [`registeridentity`](#registeridentity) — Initial identity registration
- [`revokeidentity`](#revokeidentity) — Revoke an identity
- [`recoveridentity`](#recoveridentity) — Recover a revoked identity

**Notes**
- The `name` field is always required to identify which ID to update
- **SubIDs require the `parent` field** — this is the #1 gotcha
- Fields you include replace the current values; omitted fields retain their current values, **except `contentmultimap`**. The daemon always starts from the current identity with its `contentmultimap` emptied (`src/rpc/pbaasrpc.cpp:16199-16203`), so each update transaction carries only the `contentmultimap` entries you pass in that call, and an update that leaves it out stores none. `getidentity` shows only what the latest identity transaction carries; `getidentitycontent` aggregates the content written across all updates (and `keepdeleted` includes removed items)
- There is no `contentmultimapremove` argument or field. To hide earlier content from `getidentitycontent`, write a removal entry inside `contentmultimap` under the key `vrsc::identity.multimapremove`; see [Removing Values](../concepts/vdxf-data-standard.md#removing-values)
- The `flags` field only takes the locked (`0x2`) and revoked (`0x8000`) bits from your JSON; active-currency (`0x1`) and tokenized-control (`0x4`) are carried over from the current identity (`src/rpc/pbaasrpc.cpp:16409-16410`)
- You must have signing authority (keys in wallet) or use `tokenupdate`
- `tokenupdate` allows holders of the tokenized ID control token to update without primary key authority, but cannot change revocation/recovery authorities
- Updates are on-chain transactions and require confirmation
- Use `returntx` to inspect the transaction before broadcasting in sensitive cases

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## verifyfile

> **Category:** Identity | **Version:** v1.3.0

Verify a signed file against a VerusID or t-address.

**Syntax**
```bash
verus verifyfile "address or identity" "signature" "filepath/filename" (checklatest)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | t-address or VerusID that signed the file |
| signature | string | Yes | Base64-encoded signature from `signfile` |
| filename | string | Yes | Path to the file that was signed |
| checklatest | bool | No | If true, verify against latest identity state. Default: false (uses signing height) |

**Result**
```
true|false    (boolean) Whether the signature is valid
```

**Examples**

**Basic Usage**
```bash
## Command
./verus -testnet verifyfile "myid@" "Ae0kDgABQR+9rcThasA9w0KYb/90a4QGRWUKgt3WZnRZOE+YDvKXKVhWMKMT15PT2MkO+Ru4i9cnt/XsGO2pMyDo42VmQ186" "/tmp/verus_test_sign.txt"

## Actual Output (tested on VRSCTEST)
true
```

**Check Against Latest Identity State**
```bash
## Verify using the current identity keys (not the keys at signing time)
./verus -testnet verifyfile "myid@" "signature_base64" "/tmp/verus_test_sign.txt" true
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"verifyfile","params":["myid@","Ae0kDgABQR+9rcThasA9w0KYb/90a4QGRWUKgt3WZnRZOE+YDvKXKVhWMKMT15PT2MkO+Ru4i9cnt/XsGO2pMyDo42VmQ186","/tmp/verus_test_sign.txt"]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Software verification** — verify signed binaries or archives
- **Document integrity** — confirm a document hasn't been tampered with since signing
- **Audit compliance** — verify signed audit artifacts

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| false (returns false) | File modified, wrong signature, or wrong identity | Ensure file is unmodified and matches the signing identity |
| File not found | Invalid file path | Use absolute path accessible to the daemon |
| Identity not found | Invalid identity name | Check the identity name/address |

**Related Commands**
- [`signfile`](#signfile) — Sign a file (produces the signature to verify)
- [`verifymessage`](#verifymessage) — Verify a message signature
- [`verifyhash`](#verifyhash) — Verify using a hash directly

**Notes**
- The file must be accessible to the **daemon process**
- Like `signfile`, it needs the daemon to be started with `-enablefileencryption=1`; otherwise it fails with `Cannot read file: <path> for data output` (`src/rpc/misc.cpp:726-734`)
- By default, verification checks against the identity state at the **signing height** (recorded in the signature)
- Use `checklatest: true` to verify against the **current** identity state — useful if keys have been rotated
- If the identity was updated (key rotation) after signing, default verification still succeeds (checks historical state)

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## verifyhash

> **Category:** Identity | **Version:** v1.3.0

Verify a signature against a pre-computed hash and a VerusID or t-address.

**Syntax**
```bash
verus verifyhash "address or identity" "signature" "hexhash" (checklatest)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | t-address or VerusID that signed the data |
| signature | string | Yes | Base64-encoded signature from `signmessage` or `signfile` |
| hexhash | string | Yes | Hex-encoded hash of the original message or file |
| checklatest | bool | No | If true, verify against latest identity state. Default: false |

**Result**
```
true|false    (boolean) Whether the signature is valid
```

**Examples**

**Basic Usage**
```bash
## Using the hash from signmessage output to verify
./verus -testnet verifyhash "myid@" "Ae0kDgABQSDPV6z9gmeWVtGt6SaLiRk78JnsSf8LwCQjSeGj3Bja+WkFKg8jl0M1e+z/z6OzfQVjeW+rp26qg5mWxzrD1QAE" "c7eb4997c9887fc59c2c02e397e44735f70a0173f547a1402170e120221bd48c"

## Actual Output (tested on VRSCTEST)
true
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"verifyhash","params":["myid@","Ae0kDgABQSDPV6z9gmeWVtGt6SaLiRk78JnsSf8LwCQjSeGj3Bja+WkFKg8jl0M1e+z/z6OzfQVjeW+rp26qg5mWxzrD1QAE","c7eb4997c9887fc59c2c02e397e44735f70a0173f547a1402170e120221bd48c"]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Hash-only verification** — when you have the hash but not the original data
- **Remote verification** — verify without transmitting the original file/message
- **Cross-system verification** — verify signatures when only the hash was stored

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| false | Wrong hash, wrong signature, or wrong identity | Ensure hash matches what was originally signed |
| Invalid hex | Hash is not valid hex | Provide a valid 64-character hex hash |

**Related Commands**
- [`signmessage`](#signmessage) — Sign a message (output includes hash)
- [`signfile`](#signfile) — Sign a file (output includes hash)
- [`verifymessage`](#verifymessage) — Verify with the original message text
- [`verifyfile`](#verifyfile) — Verify with the original file
- [`verifysignature`](#verifysignature) — Advanced verification for `signdata` signatures

**Notes**
- The hash must be the **SHA256** hash as returned by `signmessage` or `signfile`
- This is useful when you've stored the hash separately from the original data
- Works with signatures from both `signmessage` and `signfile`
- For `signdata` (v2) signatures, use `verifysignature` with `datahash` instead

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## verifymessage

> **Category:** Identity | **Version:** v1.3.0

Verify a signed message against a VerusID or t-address.

**Syntax**
```bash
verus verifymessage "address or identity" "signature" "message" (checklatest)
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | t-address or VerusID that signed the message |
| signature | string | Yes | Base64-encoded signature from `signmessage` |
| message | string | Yes | The original message that was signed |
| checklatest | bool | No | If true, verify against latest identity state. Default: false |

**Result**
```
true|false    (boolean) Whether the signature is valid
```

**Examples**

**Basic Usage**
```bash
## Command
./verus -testnet verifymessage "myid@" "Ae0kDgABQSDPV6z9gmeWVtGt6SaLiRk78JnsSf8LwCQjSeGj3Bja+WkFKg8jl0M1e+z/z6OzfQVjeW+rp26qg5mWxzrD1QAE" "Hello from myid - testing signmessage for wiki docs"

## Actual Output (tested on VRSCTEST)
true
```

**Verify with Latest Identity State**
```bash
## Check against current keys (useful after key rotation)
./verus -testnet verifymessage "myid@" "signature_base64" "message" true
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"verifymessage","params":["myid@","Ae0kDgABQSDPV6z9gmeWVtGt6SaLiRk78JnsSf8LwCQjSeGj3Bja+WkFKg8jl0M1e+z/z6OzfQVjeW+rp26qg5mWxzrD1QAE","Hello from myid - testing signmessage for wiki docs"]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Authentication proof** — verify someone controls a VerusID
- **Message integrity** — confirm a message hasn't been altered
- **Off-chain verification** — verify VerusID signatures in external systems

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| false | Message modified, wrong signature, or wrong identity | Ensure exact message text matches what was signed |
| Identity not found | Invalid identity name | Check spelling and format |

**Related Commands**
- [`signmessage`](#signmessage) — Sign a message (produces the signature to verify)
- [`verifyhash`](#verifyhash) — Verify using the hash instead of the message
- [`verifyfile`](#verifyfile) — Verify a file signature
- [`verifysignature`](#verifysignature) — Advanced verification for `signdata` signatures

**Notes**
- The message must match **exactly** — including whitespace and case
- Use this for signatures produced by `signmessage`. For `signdata` signatures, use `verifysignature`
- By default, checks against the identity state at the **signing height** (embedded in signature)
- `checklatest: true` verifies against current identity keys — will fail if keys were rotated after signing

**Tested On**
- VRSCTEST block height: 926957
- Verus version: 2000753

---

## verifysignature

> **Category:** Identity | **Version:** v1.3.0

Verify a signature produced by `signdata`, supporting advanced features like VDXF keys, bound hashes, and hash type selection.

**Syntax**
```bash
verus verifysignature '{"address":"id@", "signature":"base64sig", ...}'
```

**Parameters**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| address | string | Yes | VerusID or t-address that signed the data |
| signature | string | Yes | Base64-encoded signature to verify |
| message | string | No* | Original message text |
| filename | string | No* | File path that was signed |
| messagehex | string | No* | Hex-encoded data |
| messagebase64 | string | No* | Base64-encoded data |
| datahash | string | No* | Pre-computed hash (use hash from `signdata` output) |
| prefixstring | string | No | Extra string used during signing (must match) |
| vdxfkeys | array | No | VDXF key i-addresses bound during signing |
| vdxfkeynames | array | No | VDXF key names bound during signing |
| boundhashes | array | No | Hex hashes bound during signing |
| hashtype | string | No | Hash type used: `sha256`, `sha256D`, `blake2b`, `keccak256` |
| checklatest | bool | No | If true, verify against latest identity state. Default: false |

*One data parameter is required.

**Result**
```json
{
  "signaturestatus": "verified",
  "system": "VRSCTEST",
  "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "identity": "myid.VRSCTEST@",
  "canonicalname": "myid.vrsctest@",
  "address": "i...",
  "hashtype": "sha256",
  "hash": "hexhash",
  "height": 926958,
  "signatureheight": 926957,
  "signature": "base64sig"
}
```

**Examples**

**Verify Using datahash**
```bash
## Use the "hash" field from signdata output as "datahash"
./verus -testnet verifysignature '{"address":"myid@", "datahash":"ecd71870d1963316a97e3ac3408c9835ad8cf0f3c1bc703527c30265534f75ae", "signature":"AgXtJA4AAUEgXgBD28607ExvUtwYN788OyIboWOewNh5VS62b6iLhlM2fE1FFu3T793hVo4thSLPlDMLPjzyeZqQIgbafkrzGQ=="}'

## Actual Output (tested on VRSCTEST)
{
  "signaturestatus": "verified",
  "system": "VRSCTEST",
  "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "identity": "myid.VRSCTEST@",
  "canonicalname": "myid.vrsctest@",
  "address": "i...",
  "hashtype": "sha256",
  "hash": "ecd71870d1963316a97e3ac3408c9835ad8cf0f3c1bc703527c30265534f75ae",
  "height": 926958,
  "signatureheight": 926957,
  "signature": "AgXtJA4AAUEgXgBD28607ExvUtwYN788OyIboWOewNh5VS62b6iLhlM2fE1FFu3T793hVo4thSLPlDMLPjzyeZqQIgbafkrzGQ=="
}
```

**Verify Using the Original Message**
```bash
## Pass the exact message that was given to signdata (same hashtype and prefixstring, if any)
./verus -testnet verifysignature '{"address":"myid@", "message":"<message given to signdata>", "signature":"<signature from signdata>"}'
## Result: signaturestatus: "verified"; the "hash" field equals the one signdata returned

## A different message gives a different hash and the result is signaturestatus: "invalid"
```

**RPC (curl)**
```bash
curl --user user:pass --data-binary '{"jsonrpc":"1.0","id":"curltest","method":"verifysignature","params":[{"address":"myid@","datahash":"ecd71870d1963316a97e3ac3408c9835ad8cf0f3c1bc703527c30265534f75ae","signature":"AgXtJA4AAUEgXgBD28607ExvUtwYN788OyIboWOewNh5VS62b6iLhlM2fE1FFu3T793hVo4thSLPlDMLPjzyeZqQIgbafkrzGQ=="}]}' -H 'content-type: text/plain;' http://127.0.0.1:18843/
```

**Common Use Cases**
- **Verify signdata signatures** — the counterpart to `signdata`
- **VDXF-bound verification** — verify signatures bound to specific VDXF data types
- **Cross-system verification** — verify with just the hash when original data isn't available

**Common Errors**
| Error | Cause | Solution |
|-------|-------|---------|
| signaturestatus: "invalid" | Hash mismatch or wrong parameters | Give the exact message that was signed, or the `hash` from `signdata` output as `datahash`; check `hashtype` and `prefixstring` |
| Identity not found | Invalid identity | Check name/address |
| Missing signature | No signature provided | Include the `signature` field |

**Related Commands**
- [`signdata`](#signdata) — Sign data (produces signatures verified by this command)
- [`verifymessage`](#verifymessage) — Verify simple `signmessage` signatures
- [`verifyhash`](#verifyhash) — Simple hash verification for `signmessage`/`signfile`

**Notes**
- `signdata` produces v2 signatures whose hash includes system context, so it differs from a plain SHA256 of the message. `verifysignature` computes that same hash from `message`, so verifying by `message` and by `datahash` (the `hash` field from `signdata` output) both work.
- Returns rich JSON with `signaturestatus` (`"verified"`, `"partial"` for an incomplete multisig signature, `"empty"` for a signature with no data, or `"invalid"`) instead of simple true/false
- Includes `height` (current block) and `signatureheight` (block at signing time)
- For simple `signmessage`/`signfile` signatures, use `verifymessage`/`verifyfile`/`verifyhash` instead

**Tested On**
- VRSCTEST block height: 926958
- Verus version: 2000753