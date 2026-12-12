# How to Set Up Multisig with VerusID

Verus implements multisig natively through VerusID — no special scripts or contracts needed. This guide shows how to create a 2-of-3 multisig identity.

> **Prerequisites**: Daemon synced, enough VRSC for VerusID registration (~100 VRSC for a root ID, 80 with referral; or use cheaper alternatives like subIDs or PBaaS chain IDs). See [Create a VerusID](create-verusid.md).

## What Is Multisig?

Multisig (multi-signature) requires **multiple parties to approve** a transaction before it executes. A 2-of-3 setup means any 2 out of 3 keyholders must sign.

### Use Cases

- **Shared treasury** — Team funds require multiple approvals
- **Security** — No single compromised key can drain funds
- **Business accounts** — Corporate spending controls
- **Escrow** — Third-party dispute resolution

## Step 1: Gather the Primary Addresses

You need one transparent R-address from each signer. Each signer generates an address:

```bash
# Signer 1
./verus getnewaddress
# → R1aaaa...

# Signer 2
./verus getnewaddress
# → R2bbbb...

# Signer 3
./verus getnewaddress
# → R3cccc...
```

Only R-addresses can be primary addresses. A VerusID (`alice@` or its i-address) listed in `primaryaddresses` is silently dropped from the list, which can leave fewer addresses than `minimumsignatures` and so an invalid identity. VerusIDs can be used as the revocation and recovery authorities instead. An identity can have at most 25 primary addresses, and `minimumsignatures` can be at most 13.

## Step 2: Register a Multisig VerusID

Register the identity with multiple primary addresses and set `minimumsignatures` to 2:

```bash
./verus registernamecommitment "TeamWallet" "RControllerAddress" "" "" "RFundingAddress"

# Wait for confirmation, then:
./verus registeridentity '{
  "txid": "commitment-txid",
  "namereservation": {
    "version": 1,
    "name": "TeamWallet",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "salt": "salt-from-commitment",
    "referral": "",
    "nameid": "iXXXXX..."
  },
  "identity": {
    "name": "TeamWallet",
    "primaryaddresses": [
      "R1aaaa...",
      "R2bbbb...",
      "R3cccc..."
    ],
    "minimumsignatures": 2,
    "revocationauthority": "TeamWallet@",
    "recoveryauthority": "RecoveryID@"
  }
}' false 0 "RFundingAddress"
```

The last argument of both commands is `sourceoffunds`. If you leave it out, the daemon may pay the fee from any address or identity in the wallet. The two `""` skip the optional referral and parent; `false 0` means broadcast, with the default registration fee. The control address of the commitment does not have to be one of the signer addresses.

Key fields:
- `primaryaddresses` — All 3 signer addresses
- `minimumsignatures` — How many must sign (2 in this case)

## Step 3: Fund the Multisig Identity

Send VRSC to the identity:

```bash
./verus sendtoaddress "TeamWallet@" 100
```

## Step 4: Spending from Multisig

When spending from a multisig VerusID, the transaction needs signatures from the required number of keyholders.

### Create the Transaction (Signer 1)

```bash
./verus sendcurrency "TeamWallet@" '[{"address":"RecipientAddress","amount":25}]'
```

What happens next depends on how many of the keys are in the local wallet:

- **If enough of the required keys are in the same wallet**: The transaction is signed and sent in one step, like any other `sendcurrency` (checked on testnet with a 2-of-3 identity)
- **If keys are on separate machines**: Build a raw transaction and collect signatures with `signrawtransaction`, as below

### Multi-Machine Signing

```bash
# Signer 1: Create raw transaction (inputs are unspent outputs of the identity,
# from getaddressutxos; outputs are address: amount, with the change sent back
# to the identity's i-address and the difference left as the fee)
./verus createrawtransaction '[{"txid":"utxo-txid","vout":1}]' '{"RecipientAddress":25,"iTeamWalletAddress":74.9999}'

# Signer 1: Sign (partial)
./verus signrawtransaction "raw-tx-hex"
# Returns partially signed hex with complete: false

# Signer 2: Sign the partially signed tx
./verus signrawtransaction "partially-signed-hex"
# Returns fully signed hex with complete: true

# Either signer: Broadcast
./verus sendrawtransaction "fully-signed-hex"
```

`signrawtransaction` returns `hex` and `complete`. In a wallet that holds enough of the keys it returns `complete: true` after one call. The two-machine sequence above (`complete: false` after the first signer) follows the standard `signrawtransaction` behaviour and has not been run across separate wallets for this guide.

## Changing Multisig Configuration

You can update the signers or threshold by updating the identity:

```bash
./verus updateidentity '{
  "name": "TeamWallet",
  "primaryaddresses": [
    "R1aaaa...",
    "R4dddd...",
    "R3cccc..."
  ],
  "minimumsignatures": 2
}' false false 0 "RFundingAddress"
```

Authorities you leave out are kept; any `contentmultimap` on the identity is replaced (emptied, if you pass none).

> ⚠️ If `TeamWallet` is a **subID** (e.g., `TeamWallet.MyPlatform@`), you **must** include the `"parent"` field in the update. See [Manage SubIDs](manage-subids.md).

This requires the current minimum signatures to approve.

## Tips

- **Start with 2-of-3** — good balance of security and convenience
- **Use VerusIDs as the revocation and recovery authorities** — primary addresses must be plain R-addresses, but the identity can be recovered if keys are lost
- **Set recovery/revocation** to a separate identity you control
- **Test with small amounts** before committing significant funds
- **Document the setup** — make sure all signers know the configuration

## Related

- [Create a VerusID](create-verusid.md) — VerusID basics
- [VerusID Concepts](../concepts/identity-system.md) — How identities work
