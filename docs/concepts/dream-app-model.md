---
label: "DREAM App Model"
icon: device-mobile
order: 55
---

# DREAM: The Verus Application Model

> An app asks, the wallet shows the request, the user approves, the app verifies the signed answer.

DREAM stands for **Decentralized, Rights-preserving, Encrypted Application Model**. It is the Verus project's name for a way to build applications in which the user's wallet, not the application's server, holds the identity, the keys and the right to approve payments. The official description is at [verus.io/dream](https://verus.io/dream).

!!!warning Status (December 2026): partly released, partly experimental
Sign-in, VerusID provisioning and payment requests are handled by Verus Mobile v1.1.1 as shipped. Identity update, app encryption and data requests are refused by that version unless the user switches on **Enable experimental deeplinks** in the wallet's general settings. The two developer libraries are still changing: the latest commit to `verusid-ts-client`, on 2026-12-13, mentions breaking changes to app encryption. The official page describes its two example applications as "in development".

This wiki has read the libraries and the wallet source but has not run the flow end to end. Where a statement below comes from source code that was read and not executed, it says so.
!!!

---

## The Idea in One Picture

```
   Application                     Wallet                        User
       │                              │                            │
       │ 1. creates a request ───────▶│                            │
       │    (link or QR code)         │ 2. shows what is asked ───▶│
       │                              │◀── approves or rejects ────│
       │◀── 3. signed response ───────│                            │
       │                              │                            │
       │ 4. verifies the signature against the VerusID on chain    │
```

1. **The app creates a request.** It lists the actions it wants (sign in, pay, update an identity, unlock encryption, share data) and says where the wallet should send its answer.
2. **The user reviews it in the wallet.** The wallet shows the requested actions; the user picks which VerusID to use and approves or rejects.
3. **The wallet returns a signed response.**
4. **The app verifies the response** before it continues.

The same pattern covers sign-in, payment, identity changes and encryption, so one request can carry several of them.

---

## What the Letters Mean

| Letter | Stands for | In practice |
|--------|-----------|-------------|
| **D** | Decentralized | Identity and value are checked against Verus protocol rules. The app does not have to become the user's identity provider, payment intermediary or data custodian |
| **R** | Rights-preserving | The wallet shows what the app asks for. The user decides what to share, sign, pay, prove or unlock |
| **E** | Encrypted | App data can be encrypted before it is stored or sent, so a server can hold it without being able to read it |
| **A** | Application | One request and response pattern for authentication, payments, identity actions and app encryption |
| **M** | Model | The whole pattern: request, review in the wallet, verified signed response |

Source: [verus.io/dream](https://verus.io/dream), read 2026-12-13.

---

## What Changes for an Application

| Layer | Typical custodial app | DREAM app |
|-------|----------------------|-----------|
| **Identity** | The app creates the account and controls recovery | The user brings a VerusID and chooses what to share. Recovery belongs to the identity's own [revocation and recovery authorities](identity-system.md) |
| **Data** | The server stores records it can read | Encrypted data can stay on the user's device, on a server that cannot read it, or with the user's VerusID |
| **Payments** | A payment processor sits between the user and the app | The wallet can approve a payment as part of the same request; the app never holds the user's funds |
| **Permissions** | Consent is spread over settings, sessions and terms | The wallet shows the request before the user signs |

An application still runs its own interface, servers and business logic, and still decides where its data lives. What it gives up is the need to control user accounts, hold user funds or keep readable private data.

!!!info On-chain data is visible as an update
Data attached to a VerusID is recorded on chain. Encryption hides the contents, but the fact that the identity was updated stays public. See [On-Chain File Storage](on-chain-file-storage.md) and [DataDescriptor](data-descriptor.md).
!!!

---

## What a Request Can Ask For

A request is one envelope, a `GenericRequest`, holding a list of "details". Each detail is one action. The table lists the detail types in the developer library and how Verus Mobile v1.1.1 treats them (from the wallet's source at tag `v1.1.1`, read and not run).

| The app asks to... | Detail type in the library | Verus Mobile v1.1.1 |
|--------------------|---------------------------|---------------------|
| Sign in with a VerusID | `AuthenticationRequestDetails` | Handled. The request must be signed by the app's VerusID |
| Give the user a new VerusID during sign-in | `ProvisionIdentityDetails` | Handled |
| Pay an invoice | `VerusPayInvoiceDetails` | Handled. May be unsigned |
| Update the user's VerusID (for example, add data to it) | `IdentityUpdateRequestDetails` | Experimental setting required |
| Derive encryption keys for this app | `AppEncryptionRequestDetails` | Experimental setting required |
| Share personal data held in the wallet | `UserDataRequestDetails` | Experimental setting required |
| Sign or receive a data packet | `DataPacketRequestDetails` | Experimental setting required |
| Create a wallet backup | `CreateWalletBackupDetails` | Handled. May be unsigned |
| Authorize an app to act for an identity | `AppAuthorizationRequestDetails` | Not in v1.1.1; present only in the libraries' current development branch |

The experimental setting is in Verus Mobile under general wallet settings, titled **Enable experimental deeplinks**. With it off, the wallet answers those requests with "This type of request is currently experimental and disabled in your general wallet settings."

The older single-purpose formats still work in v1.1.1: a LoginConsent sign-in request and a VerusPay invoice link are both still parsed. In the developer library the methods that create them are marked deprecated in favour of `GenericRequest`.

---

## Applications Shown as Examples

The official page presents two applications, both described there as in development:

| Application | What it is | What the wallet does |
|-------------|-----------|----------------------|
| **VerusSky** | A Verus-enabled layer on top of Bluesky, by Verus lead developer Mike Toutonghi. People keep their existing Bluesky account | Approves sign-in, links a VerusID to the profile with a signed proof, and approves donations and subscriptions through VerusPay |
| **Verus Notes** | A desktop notes app with folders, search and a Markdown editor | Unlocks the user's vault through an encryption request. Notes are encrypted on the device; optional cloud sync stores only encrypted records |

A community-maintained resource list, [BuildWithDreams/dream-info](https://github.com/BuildWithDreams/dream-info), says the model was introduced by Mike Toutonghi at Paris Blockchain Week 2026 and links a recording of the talk. This wiki has not reviewed the recording.

---

## How It Relates to the Rest of Verus

DREAM is a pattern built from parts that already exist on chain:

| Building block | Role in a DREAM app | Wiki page |
|----------------|--------------------|-----------|
| VerusID | The portable identity the user signs with; revocable and recoverable | [VerusID](identity-system.md) |
| Signatures | The app's request and the wallet's response are both signed by VerusIDs and checked against the chain | [VerusID Login Guide](../developers/verusid-login-guide.md) |
| VDXF and DataDescriptor | The format of request details and of data stored with an identity | [VDXF Data Standard](vdxf-data-standard.md), [DataDescriptor](data-descriptor.md) |
| Shielded (Sapling) addresses | Encrypting a response to the app, and encrypting stored data | [Privacy & Shielded Transactions](privacy-shielded-tx.md) |
| VerusPay invoices | The payment part of a request | [Wallet Requests with GenericRequest](../developers/wallet-requests-genericrequest.md) |

---

## For Developers

DREAM applications use two TypeScript libraries:

- [`verusid-ts-client`](https://github.com/VerusCoin/verusid-ts-client): create, sign, validate and verify requests and responses.
- [`verus-typescript-primitives`](https://github.com/VerusCoin/verus-typescript-primitives): the request envelope, response addresses, wallet links and the individual detail types.

The step-by-step guide is [Wallet Requests with GenericRequest](../developers/wallet-requests-genericrequest.md).

---

## Sources

- [verus.io/dream](https://verus.io/dream), read 2026-12-13.
- [Verus Mobile v1.1.1 release notes](https://github.com/VerusCoin/Verus-Mobile/releases/tag/v1.1.1) and the wallet's source at tag `v1.1.1`.
- `verusid-ts-client` and `verus-typescript-primitives` source, `master` branches as of 2026-12-13.
