# Tutorial: Your First VerusID

> A beginner-friendly walkthrough to registering your own self-sovereign identity on the Verus blockchain.

**Estimated time:** 15–20 minutes  
**Difficulty:** Beginner  
**What you'll learn:** What a VerusID is, why you'd want one, and exactly how to create one step by step.

## What Is a VerusID?

A **VerusID** is a self-sovereign blockchain identity. Think of it like a username that:

- **You own** — not a company, not a platform. It's on the blockchain and only you control it.
- **Is human-readable** — instead of `RXyz123ABCdefGHI456...`, you're just `alice@`
- **Can receive funds** — people send coins to `alice@` instead of a long address
- **Stores data** — attach metadata, keys, and content to your identity
- **Is revocable/recoverable** — if your keys are compromised, you can revoke and recover (unlike regular crypto addresses)
- **Can launch currencies** — your VerusID is the foundation for creating tokens

## What You Need

- Verus CLI installed and synced to testnet (setup guide)
- A wallet with some VRSCTEST (~100 VRSCTEST for a root ID on testnet — same cost as mainnet but with free test coins)
- A name you want to register (letters, numbers, spaces — no special characters)

## Step 1: Make Sure Your Daemon Is Running

```bash
./verus -testnet getinfo
```

**What you should see:**
```json
{
  "version": 2000753,
  "blocks": 1356306,
  "longestchain": 1356306,
  "connections": 3,
  ...
}
```

✅ `blocks` should equal `longestchain` (fully synced).  
✅ `connections` should be > 0 (connected to network).

**If you get an error:** Start the daemon first:
```bash
./verusd -testnet
```

> Only add `-bootstrap` on a brand-new install that has no chain data worth keeping. The flag removes the chain data already on disk (the `blocks` and `chainstate` directories) and downloads the bootstrap archive again.

## Step 2: Get a Wallet Address

You need an R-address. This will be the primary address that controls your VerusID.

```bash
./verus -testnet getnewaddress "verusid-primary"
```

**What you should see:**
```
RXyz123ABCdefGHI456...
```

📝 **Copy this address.** You'll use it multiple times. We'll call it `YOUR_ADDRESS` from here on.

## Step 3: Fund Your Address

Check your balance:

```bash
./verus -testnet getbalance
```

**What you should see:**
```
0.00000000
```

or some number. You need ~100 VRSCTEST for a root VerusID (same cost as mainnet). Get free VRSCTEST from the Discord faucet.

**How to get testnet coins:**
- Ask in the Verus Discord `#testnet` channel (community-reported, as of December 2026)
- Mine briefly: `./verus -testnet setgenerate true 1` (then stop with `setgenerate false` after getting some coins)

## Step 4: Pick a Name

Before committing, check if your desired name is available:

```bash
./verus -testnet getidentity "alice@"
```

**If available (what you want to see):**
```
error code: -5
error message:
Identity not found
```

**If taken (pick a different name):**
```json
{
  "friendlyname": "alice.VRSCTEST@",
  "fullyqualifiedname": "alice.VRSCTEST@",
  "identity": {
    "name": "alice",
    ...
  },
  "status": "active",
  ...
}
```

> ⚠️ **Note:** Checking availability does **not** hold or reserve the name — only your commitment (Step 5) does. Once you commit, your reservation is secured: the commitment only publishes a hash of your name, so no one on the network can see which name you chose. There is no bot army racing you, because nobody knows.

### Name Rules

Your name:
- ✅ Can have: letters, numbers, hyphens, spaces
- ❌ Cannot have: `\ / : * ? " < > | @ .`
- ❌ Cannot start or end with spaces
- ❌ Cannot have multiple consecutive spaces
- Is **case-insensitive** (`Alice` = `alice` = `ALICE`)

## Step 5: Create the Name Commitment

This is a security step. It hides your chosen name in a hash so miners can't see it and steal it before you register.

```bash
./verus -testnet registernamecommitment "YOUR_NAME" "YOUR_ADDRESS" "REFERRAL_IDENTITY"
```

The arguments are, in order: `name`, `controladdress`, `referralidentity` (optional), `parentnameorid` (optional, leave out for a normal ID) and `sourceoffunds` (optional).

The referral identity is optional but recommended. If you don't have a referrer, use `"Verus Coin Foundation@"` as the default — it supports the project and can reduce your registration cost:

```bash
./verus -testnet registernamecommitment "YOUR_NAME" "YOUR_ADDRESS" "Verus Coin Foundation@"
```

**Example with actual values:**
```bash
./verus -testnet registernamecommitment "alice" "<R-address>" "Verus Coin Foundation@"
```

**What you should see:**
```json
{
  "txid": "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2",
  "namereservation": {
    "version": 1,
    "name": "alice",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "salt": "7f8a9b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a",
    "referral": "iDN1ru9peD84ecoKravZWwPy97MqBFL95K",
    "nameid": "iJKLmnoPQRstUVwxYZ123..."
  }
}
```

`referral` holds the i-address of the referral identity you passed (here `Verus Coin Foundation@` on testnet), or `""` if you passed none.

**Which coins pay for it?** If you leave out `sourceoffunds`, v1.3.0 may spend from any transparent address and any identity in your wallet that it can spend for (the default is the wildcard `"*"`). To pay from one address only, pass it as the 5th argument, with `""` for the unused `parentnameorid`:

```bash
./verus -testnet registernamecommitment "YOUR_NAME" "YOUR_ADDRESS" "Verus Coin Foundation@" "" "YOUR_ADDRESS"
```

The commitment costs only the network fee (0.0001); the registration fee is paid in Step 7.

> ⚠️ **CRITICAL: Copy and save this ENTIRE output somewhere safe!**  
> You need the `txid`, `salt`, and `nameid` for the next step. If you lose the `salt`, your commitment is wasted and you'll need to start over.

### Why Two Steps?

Why not just register in one command? Security!

1. **Commit** (this step) — publishes a hash of your name. No one can see what name you chose.
2. **Register** (next step) — reveals your name. A miner who sees your registration cannot take the name from you unless they have also made their own commitment for the same name.

This prevents miners from seeing "alice" in the mempool and quickly registering it themselves.

> **A commitment does not reserve the name.** If someone else commits to and registers the same name before you register, they get it, and your commitment can never be used. Register as soon as the commitment has confirmed.

## Step 6: Wait for the Commitment to Confirm

The commitment must be mined into a block before you can register. Wait ~1 minute (1 block):

```bash
./verus -testnet gettransaction "YOUR_COMMITMENT_TXID"
```

**What you're looking for:**
```json
{
  "confirmations": 1,
  ...
}
```

✅ `confirmations` must be at least 1. If it says 0, wait and try again.

## Step 7: Register Your VerusID

Now use the commitment output to register. **Replace the values below with YOUR actual values from Step 5:**

```bash
./verus -testnet registeridentity '{
  "txid": "YOUR_COMMITMENT_TXID",
  "namereservation": {
    "version": 1,
    "name": "YOUR_NAME",
    "parent": "YOUR_PARENT_FROM_STEP5",
    "salt": "YOUR_SALT",
    "referral": "YOUR_REFERRAL_FROM_STEP5",
    "nameid": "YOUR_NAMEID"
  },
  "identity": {
    "name": "YOUR_NAME",
    "primaryaddresses": ["YOUR_ADDRESS"],
    "minimumsignatures": 1,
    "version": 3
  }
}'
```

> ⚠️ **CRITICAL:** The `namereservation` must include ALL fields exactly as returned in Step 5 — `version`, `name`, `parent`, `salt`, `referral`, and `nameid`. Leaving out `version` or `parent` makes the daemon treat it as a basic reservation, and a wrong or missing `salt` or `referral` fails with `Invalid commitment salt or referral ID` (a hash mismatch). The daemon does not read `nameid`, but keep it. **The safest approach: copy your entire `namereservation` output from Step 5 exactly as-is.**
>
> **Note:** The `parent` field will be `"iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq"` on testnet (VRSCTEST) or `"i5w5MuNik5NtLcYmNzcvaoixooEebB6MGV"` on mainnet (VRSC). Always use the exact value from your Step 5 output.

**Full example with actual values:**
```bash
./verus -testnet registeridentity '{
  "txid": "a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4e5f6a1b2",
  "namereservation": {
    "version": 1,
    "name": "alice",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "salt": "7f8a9b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a",
    "referral": "iDN1ru9peD84ecoKravZWwPy97MqBFL95K",
    "nameid": "iJKLmnoPQRstUVwxYZ123..."
  },
  "identity": {
    "name": "alice",
    "primaryaddresses": ["<R-address>"],
    "minimumsignatures": 1,
    "version": 3
  }
}'
```

**What you should see:**
```
f6e5d4c3b2a1f6e5d4c3b2a1f6e5d4c3b2a1f6e5d4c3b2a1f6e5d4c3b2a1f6e5
```

That's the registration transaction ID. 🎉

**Cost and funding.** The registration fee is 100 VRSCTEST (VRSC on mainnet), or 80 if the commitment named a valid referral. With a referral, 20 of the 80 goes to the referring identity. Without a funding source, v1.3.0 may spend from any transparent address and any identity in your wallet (default wildcard `"*"`). To pay from one address, pass the optional arguments `returntx`, `feeoffer` and `sourceoffunds` after the JSON (`feeoffer` is the fee you offer: 100, or 80 with a referral):

```bash
./verus -testnet registeridentity '{ ...same JSON as above... }' false 80 "YOUR_ADDRESS"
```

Do not send a second registration from the same address until the first has confirmed: it fails with `bad-txns-inputs-spent`.

## Step 8: Verify Your New Identity

Wait for 1 confirmation, then:

```bash
./verus -testnet getidentity "alice@"
```

**What you should see:**
```json
{
  "friendlyname": "alice.VRSCTEST@",
  "fullyqualifiedname": "alice.VRSCTEST@",
  "identity": {
    "version": 3,
    "name": "alice",
    "primaryaddresses": [
      "<R-address>"
    ],
    "minimumsignatures": 1,
    "revocationauthority": "iJKLmnoPQRstUVwxYZ123...",
    "recoveryauthority": "iJKLmnoPQRstUVwxYZ123...",
    ...
  },
  "status": "active",
  ...
}
```

**Congratulations! You now own `alice@` on the Verus blockchain!** 🎉

Notice that `revocationauthority` and `recoveryauthority` default to yourself (they show your own i-address, which is also the `identityaddress` field). This means:
- **You cannot revoke your own ID yet.** An identity that is its own recovery authority is refused by the daemon (`Identity's recovery authority is itself; revoking would make it irrecoverable`). Set a recovery authority other than the identity itself with `updateidentity` before you need to revoke it.
- Once a different recovery authority is in place, the revocation authority can revoke the ID if it is compromised, and the recovery authority can recover it.

(In production, you'd set these to trusted friends or backup identities for extra security. See [Revoke and Recover](../how-to/revoke-recover-identity.md).)

## Step 9: Try Receiving Coins to Your VerusID

Now anyone can send coins to your ID instead of a long address:

```bash
# Someone else runs this:
./verus -testnet sendcurrency "*" '[{"address":"alice@","amount":1}]'
```

Check the identity's balance (the coins sent to `alice@`):
```bash
./verus -testnet getcurrencybalance "alice@"
```

The result lists each currency the identity holds, as `{"VRSCTEST": <amount>}`.

## Using a Referral (Save on Mainnet)

On mainnet, a root VerusID costs ~100 VRSC (80 VRSC with a referral: 20 of it goes to your referrer, and up to two more referrers further back in the chain also receive 20 each). Other options (community-reported, as of December 2026): free IDs from the Valu community program, cheap IDs on PBaaS chains (pennies), or subIDs under an existing namespace (fractions of a cent). Example with referral:

```bash
./verus registernamecommitment "alice" "YOUR_ADDRESS" "existingfriend@"
```

The referral identity must already exist. Both you and the referrer benefit.

## What Could Go Wrong

| Problem | What You See | Solution |
|---------|-------------|---------|
| Name taken | `getidentity` returns data | Choose a different name |
| Commitment not confirmed | `Invalid or unconfirmed commitment transaction id` | Wait ~1 minute for a block |
| Lost the salt | Can't complete registration | Create a new commitment (old one is wasted) |
| Insufficient funds | `Insufficient funds for identity commitment registration` or `Insufficient funds for identity registration` | Fund your wallet with more VRSCTEST |
| Invalid name | `Invalid name for commitment` | Remove special characters from your name |
| Typo in JSON | Parse error | Check JSON syntax carefully — quotes, commas, brackets |
| Wrong salt or referral in `namereservation` | `Invalid commitment salt or referral ID` | Copy `namereservation` exactly from Step 5, including `referral` |
| Two registrations from one address in a row | `bad-txns-inputs-spent` | Wait for the first to confirm |

## What You've Learned

✅ What a VerusID is and why it matters  
✅ The two-step commitment/registration process  
✅ How to check name availability  
✅ How to register and verify your identity  
✅ How to receive coins to your VerusID

## Next Steps

- [Update your VerusID](../how-to/create-verusid.md#advanced-options) — add multisig, change authorities
- [Launch a token](../how-to/launch-token.md) — your VerusID can become a currency
- [Send and receive](beginner-send-receive.md) — practice moving coins around

---

*Last updated: 2026-02-07*
