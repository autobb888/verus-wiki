---
label: Control
icon: terminal
---


# Control Commands


---

## getinfo

> **Category:** Control | **Version:** v1.2.14+

Returns an object containing various state info about the node and wallet.

**Syntax**

```
getinfo
```

**Parameters**

None.

**Result**

| Field           | Type    | Description |
|-----------------|---------|-------------|
| VRSCversion     | string  | The Verus-specific version string |
| version         | numeric | The server version number |
| protocolversion | numeric | The protocol version |
| chainid         | string  | Blockchain currency i-address |
| notarychainid   | string  | Notary chain i-address |
| name            | string  | Chain name (e.g., VRSCTEST) |
| notarizedroot   | object  | Latest confirmed notarized proof root: `version`, `type`, `systemid`, `height`, `stateroot`, `blockhash`, `power` |
| walletversion   | numeric | The wallet version |
| blocks          | numeric | Current number of blocks processed |
| longestchain    | numeric | Longest known chain height |
| timeoffset      | numeric | Time offset |
| proxy           | string  | Proxy used (empty if none) |
| connections     | numeric | Number of connections |
| tls_established | numeric | Number of TLS connections established |
| tls_verified    | numeric | Number of TLS connections with validated certificates |
| difficulty      | numeric | Current mining difficulty |
| testnet         | boolean | Whether the server is on testnet |
| keypoololdest   | numeric | Timestamp of oldest pre-generated key |
| keypoolsize     | numeric | Number of pre-generated keys |
| paytxfee        | numeric | Transaction fee in VRSC/kB |
| relayfee        | numeric | Minimum relay fee in VRSC/kB |
| unlocked_until  | numeric | Wallet unlock expiry timestamp (0 = locked, absent if unencrypted) |
| errors          | string  | Any error messages |
| tiptime         | numeric | Timestamp of current chain tip |
| nextblocktime   | numeric | Expected timestamp for next block |
| CCid            | numeric | Currency/chain ID number (1 for VRSC) |
| p2pport         | numeric | Peer-to-peer network port |
| rpcport         | numeric | RPC server port |
| magic           | numeric | Network magic number |
| premine         | numeric | Premine amount (0 for VRSC) |
| eras            | numeric | Number of emission eras. Present only when the chain has more than one era (VRSC: `3`); absent on VRSCTEST |
| reward          | string  | Comma-separated reward per era (satoshis) |
| halving         | string  | Comma-separated halving interval per era (blocks) |
| decay           | string  | Comma-separated decay rate per era |
| endsubsidy      | string  | Comma-separated era end blocks |
| veruspos        | numeric | Percentage of blocks that are proof-of-stake |

**Examples**

```bash
verus -testnet getinfo
```

**Testnet output:**
```json
{
  "VRSCversion": "1.3.0",
  "version": 2000753,
  "protocolversion": 170010,
  "chainid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
  "notarychainid": "iCtawpxUiCc2sEupt7Z4u8SDAncGZpgSKm",
  "name": "VRSCTEST",
  "notarizedroot": {
    "version": 1,
    "type": 1,
    "systemid": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "height": 1205932,
    "stateroot": "0eaad4d8a98067e5eaf9d35890d632020d9c372668b39dee454f775c364cac01",
    "blockhash": "000000009217605c197f611315123f7524cd706719831f755e3697e57e0c99a0",
    "power": "000000000000009dff3f12e322fff5850000000000000000000b6f3636e10eac"
  },
  "walletversion": 60000,
  "blocks": 1356292,
  "longestchain": 1356292,
  "timeoffset": -26,
  "tiptime": 1797007540,
  "nextblocktime": 1797007726,
  "connections": 2,
  "proxy": "",
  "difficulty": 22209070.40210752,
  "testnet": true,
  "keypoololdest": 1772822402,
  "keypoolsize": 101,
  "paytxfee": 0.00010000,
  "tls_established": 1,
  "tls_verified": 0,
  "relayfee": 0.00000100,
  "errors": "",
  "CCid": 1,
  "p2pport": 18842,
  "rpcport": 18843,
  "magic": -596868954,
  "premine": 5000000000000000,
  "reward": "600000000",
  "halving": "1051924",
  "decay": "0",
  "endsubsidy": "0",
  "veruspos": 50
}
```

**Common Errors**

None typical.

**Related Commands**

- [`getnetworkinfo`](network.md#getnetworkinfo) — Detailed network info
- [`getdeprecationinfo`](network.md#getdeprecationinfo) — Version/deprecation info
- [`help`](#help) — List available commands

**Notes**

- This is one of the most useful commands for a quick status check.
- `blocks` vs `longestchain` — if they differ, the node is still syncing.
- `chainid` and `name` identify the chain (VRSCTEST for testnet).
- Includes PBaaS-specific fields like `notarizedroot` with cross-chain state info.

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0

---

## getmemoryinfo

> **Category:** Control | **Version:** verified on v1.3.0

Returns an object containing information about memory usage.

**Syntax**

```
getmemoryinfo
```

**Parameters**

None.

**Result**

| Field              | Type    | Description |
|--------------------|---------|-------------|
| locked             | object  | Information about the locked memory manager |
| locked.used        | numeric | Number of bytes used |
| locked.free        | numeric | Number of bytes available in current arenas |
| locked.total       | numeric | Total number of bytes managed |
| locked.locked      | numeric | Amount of bytes that succeeded locking. If this is smaller than `total`, locking pages failed at some point and key data could be swapped to disk |
| locked.chunks_used | numeric | Number of allocated chunks |
| locked.chunks_free | numeric | Number of unused chunks |

**Examples**

```bash
verus -testnet getmemoryinfo
```

**Testnet output:**
```json
{
  "locked": {
    "used": 18880,
    "free": 243264,
    "total": 262144,
    "locked": 262144,
    "chunks_used": 590,
    "chunks_free": 3
  }
}
```

**Common Errors**

None typical.

**Related Commands**

- [`getinfo`](#getinfo) — General node info

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0

---

## help

> **Category:** Control | **Version:** v1.2.14+

List all commands, or get help for a specified command.

**Syntax**

```
help ("command")
```

**Parameters**

| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| command   | string | No       | The command to get help on |

**Result**

| Type   | Description |
|--------|-------------|
| string | The help text |

**Examples**

```bash
## List all available commands
verus -testnet help

## Get help for a specific command
verus -testnet help getinfo
```

**Common Errors**

None typical. An unknown command name does not raise an RPC error: the call succeeds and returns the text `help: unknown command: <name>`.

**Related Commands**

- [`getinfo`](#getinfo) — General node info
- [`stop`](#stop) — Stop the server

**Notes**

- Without arguments, lists all available RPC commands grouped by category.
- With a command name, returns detailed usage information including syntax, parameters, and examples.

**Tested On**

- **VRSCTEST** — Block height: 1356292 | Version: v1.3.0

---

## stop

> **Category:** Control | **Version:** v1.2.14+

Stop the Verus daemon server.

**Syntax**

```
stop
```

**Parameters**

None.

**Result**

The server begins shutting down. Returns the string `<chain name> server stopping` (for example `VRSCTEST server stopping`).

**Examples**

```bash
verus -testnet stop
```

**Common Errors**

None typical.

**Related Commands**

- [`getinfo`](#getinfo) — Check server status before stopping
- [`help`](#help) — List available commands

**Notes**

- ⚠️ **This will shut down the daemon**. The node will stop processing blocks and all RPC calls will fail.
- Ensure all pending operations are complete before stopping.
- The daemon performs a graceful shutdown, saving state to disk.
- Restart with `verusd` or the appropriate startup command.

**Tested On**

- **VRSCTEST** — Version: v1.3.0 (documented from help text and source only; **not executed**)