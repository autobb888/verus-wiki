---
label: "Wallet Requests (GenericRequest)"
icon: paper-airplane
order: 55
---

# Wallet Requests with GenericRequest

> The current way for an app to ask a Verus wallet for sign-in, payment, identity updates, encryption or data. It replaces the LoginConsent flow.

A `GenericRequest` is one signed envelope that carries a list of actions for the user's wallet to review. The wallet answers with a signed `GenericResponse`. This is the request format behind the [DREAM app model](../concepts/dream-app-model.md).

!!!warning Read from source, not run
Everything on this page comes from reading the source of `verusid-ts-client`, `verus-typescript-primitives` and Verus Mobile v1.1.1 on 2026-12-13. This wiki has **not** executed the code below or completed the flow against a wallet. Treat the example as a starting point and test it on VRSCTEST. The libraries are changing: the latest `verusid-ts-client` commit, on 2026-12-13, mentions breaking changes to app encryption.
!!!

---

## What Changed from LoginConsent

| | LoginConsent (legacy) | GenericRequest (current) |
|---|---|---|
| **Purpose** | Sign-in only | Sign-in, provisioning, payment, identity update, app encryption, data requests, wallet backup, in one envelope |
| **Library methods** | `createLoginConsentRequest`, `verifyLoginConsentResponse`, ... | `createGenericRequest`, `verifyGenericRequest`, `verifyGenericResponse` |
| **Status in `verusid-ts-client`** | Marked `@deprecated`: "Legacy VerusID login, use GenericRequest class with login objects in details array" | Current |
| **Link format** | `<wallet key>://x-callback-url/<request key>/?<request key>=<data>` | `verus://1/<base64url of the request>` |
| **Wallet answer** | A signed LoginConsent response sent to the webhook or redirect address in the request | A signed binary `GenericResponse` posted to an HTTPS address, or added to a redirect link |
| **Verus Mobile v1.1.1** | Still accepted | Accepted; some action types need the experimental setting |

The separate VerusPay invoice methods are deprecated the same way: an invoice is now one of the details inside a `GenericRequest`.

The legacy flow is documented in [VerusID Login Guide](verusid-login-guide.md) and [LoginConsent API Flow](verusid-loginconsent-api-flow.md). It still works with Verus Mobile v1.1.1, so there is no need to migrate a working integration in a hurry; build new ones on `GenericRequest`.

---

## The Flow

```
Your server                              Wallet (Verus Mobile)
    │                                            │
    │ 1. createGenericRequest(...)  (signed by your app's VerusID)
    │ 2. request.toWalletDeeplinkUri()           │
    │      verus://1/<base64url>  ── link or QR ─▶│
    │                                            │ 3. verifies your signature,
    │                                            │    shows the request, user approves
    │◀── 4. POST <binary GenericResponse> ───────│
    │       (or a redirect carrying it)          │
    │ 5. verifyGenericResponse(...)              │
    │ 6. check it answers YOUR request           │
```

---

## Install

Both libraries are installed from GitHub. `verusid-ts-client` declares its own dependency on the VerusCoin fork of `@bitgo/utxo-lib`, so you do not add that yourself.

```json
{
  "dependencies": {
    "verusid-ts-client": "github:VerusCoin/verusid-ts-client",
    "verus-typescript-primitives": "github:VerusCoin/verus-typescript-primitives"
  }
}
```

!!!info Pin the commits you tested
Verus Mobile v1.1.1 is built against `verusid-ts-client` commit `e18701f` and `verus-typescript-primitives` commit `d5e3068`. The libraries' `master` branches have moved on since. Whether a request built with today's `master` is accepted by the v1.1.1 wallet has not been checked here, so pin a commit (`github:VerusCoin/verusid-ts-client#<commit>`) and re-test when you move it.
!!!

---

## 1. Build and Sign a Sign-In Request

Your app needs its own VerusID. The wallet refuses an unsigned sign-in request ("This type of request requires a signature") and verifies the signature of a signed one before showing it.

```typescript
import { VerusIdInterface } from "verusid-ts-client";
import {
  AuthenticationRequestDetails,
  AuthenticationRequestOrdinalVDXFObject,
  CompactIAddressObject,
  GenericRequest,
  ResponseURI,
  VerifiableSignatureData,
} from "verus-typescript-primitives";
import { BN } from "bn.js";

const CHAIN = "VRSCTEST";
const CHAIN_IADDR = "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq"; // VRSCTEST
const APP_IADDR = process.env.APP_IADDRESS!;     // your app's VerusID (i-address)
const APP_WIF = process.env.APP_SIGNING_WIF!;    // key of that identity's primary address

// RPC endpoint of a node you trust; add auth in the third argument if needed
const verusId = new VerusIdInterface(CHAIN, process.env.VERUS_RPC_URL!);

export async function createSignInRequest(requestIAddr: string): Promise<GenericRequest> {
  const now = Math.floor(Date.now() / 1000);

  const details = new AuthenticationRequestDetails({
    requestID: CompactIAddressObject.fromAddress(requestIAddr), // your session id, as an i-address
    expiryTime: new BN(now + 300),                              // wallet refuses it after this
  });

  return verusId.createGenericRequest(
    {
      createdAt: new BN(now),                                   // required: verification fails without it
      details: [new AuthenticationRequestOrdinalVDXFObject({ data: details })],
      responseURIs: [
        ResponseURI.fromUriString("https://app.example.com/verus/response", ResponseURI.TYPE_POST),
      ],
      signature: new VerifiableSignatureData({
        systemID: CompactIAddressObject.fromAddress(CHAIN_IADDR),
        identityID: CompactIAddressObject.fromAddress(APP_IADDR),
      }),
    },
    APP_WIF
  );
}
```

Points that are easy to miss, each taken from the source:

| Field | Rule |
|-------|------|
| `signature` | Must be a `VerifiableSignatureData` naming the signing chain and identity, with no signature in it yet. Without it, signing throws "Require VerifiableSignatureData to be filled in..." |
| `createdAt` | UNIX seconds. A signed envelope without it does not verify. It must be within one hour (3,600 seconds) of the time of the block the signature refers to |
| `expiryTime` | UNIX seconds. Verus Mobile refuses the request once it has passed ("Authentication request has expired.") |
| `requestID` | An i-address-shaped identifier that you choose per session. The wallet's sign-in answer carries it back |
| `responseURIs` | `TYPE_POST` (1) or `TYPE_REDIRECT` (2). The wallet uses the first POST entry if there is one, otherwise the first redirect entry |
| `recipientConstraints` | Optional, on the details. Limits who may sign in: `REQUIRED_ID` (1), `REQUIRED_SYSTEM` (2) or `REQUIRED_PARENT` (3) with an identity |
| `encryptResponseToAddress` | Optional, on the request. A Sapling address the wallet encrypts its response to |

!!!danger Keep the signing key on the server
`APP_WIF` is a private key. Load it from a secret store, never ship it to a browser, and use an identity that holds no funds and has separate [revocation and recovery authorities](../concepts/identity-system.md).
!!!

---

## 2. Hand the Request to the Wallet

```typescript
const sessions = new Map<string, { requestHash: Buffer; expires: number }>();

const request = await createSignInRequest(sessionIAddr);
const link = request.toWalletDeeplinkUri();   // "verus://1/<base64url>"
// Mobile browser: open the link.  Desktop browser: show the link as a QR code.

// Keep what you need to check the answer later
sessions.set(sessionIAddr, {
  requestHash: request.getRawDataSha256(),    // Buffer
  expires: Date.now() + 300_000,
});
```

Put the full `verus://1/...` link in the QR code. Verus Mobile's scanner parses a scanned string as a wallet link.

---

## 3. Receive the Response

**POST address.** The wallet sends the serialized `GenericResponse` as the raw request body with `Content-Type: application/octet-stream`. The address must be HTTPS; Verus Mobile refuses plain HTTP ("Response POST URLs must use HTTPS.").

**Redirect address.** The wallet opens your address with one query parameter added. Its name is `i9JzVt59mAVHqjc8WAQJx7bEFAQ4ffuhrC` (the `vrsc::response.generic` key) and its value is the response in base64url.

```typescript
import express from "express";
import {
  AuthenticationResponseOrdinalVDXFObject,
  GenericResponse,
} from "verus-typescript-primitives";

const app = express();

app.post(
  "/verus/response",
  express.raw({ type: "application/octet-stream", limit: "64kb" }),
  async (req, res) => {
    try {
      const response = new GenericResponse();
      response.fromBuffer(req.body);

      // 1. Signature: is this signed by the VerusID it claims, at a recent block?
      const valid = await verusId.verifyGenericResponse(response, undefined, CHAIN_IADDR);
      if (!valid) return res.status(401).end();

      // 2. Find the sign-in answer and the session it belongs to
      const answer = response.details.find(
        (d) => d instanceof AuthenticationResponseOrdinalVDXFObject
      ) as AuthenticationResponseOrdinalVDXFObject | undefined;
      const sessionIAddr = answer?.data.requestID?.toIAddress();
      const session = sessionIAddr ? sessions.get(sessionIAddr) : undefined;
      if (!session || session.expires < Date.now()) return res.status(401).end();

      // 3. Does it answer the exact request we issued?
      if (!response.requestHash || !response.requestHash.equals(session.requestHash)) {
        return res.status(401).end();
      }

      // 4. Single use, then log the user in as the identity that signed
      sessions.delete(sessionIAddr!);
      const userIAddr = response.signature!.identityID.toIAddress();
      markSessionAuthenticated(sessionIAddr!, userIAddr);

      res.status(200).end();
    } catch {
      res.status(400).end();
    }
  }
);
```

The four checks matter for different reasons:

1. **Signature.** `verifyGenericResponse` returns false for an unsigned response, a response without `createdAt`, or one whose `createdAt` is more than an hour from its signing block.
2. **Session.** The request ID ties the answer to a session you started.
3. **Request hash.** The wallet sets `requestHash` to the SHA-256 of the request it answered (`request.getRawDataSha256()`). Comparing it stops an answer to a different request being replayed against this session.
4. **Single use.** Delete the session before you act on it.

Use the user's **i-address** as the account key and keep the friendly name for display. See [Identity Resolution](verusid-login-guide.md#identity-resolution-names-vs-i-addresses).

---

## Several Actions in One Request

`details` is a list. The library checks its order (`validateUnsignedGenericRequest`):

- At most one each of: authentication, provisioning, app encryption, wallet backup.
- A wallet backup detail, if present, comes first.
- The authentication detail comes first (second only after a wallet backup detail).
- A VerusPay invoice or an identity update comes last, and a request has one or the other, not both.
- Provisioning and app encryption details need an authentication detail before them.

So "sign in and pay" is `[authentication, invoice]`, and "sign in and unlock my vault" is `[authentication, app encryption]`.

---

## What Verus Mobile v1.1.1 Accepts

| Detail type | Accepted | Needs a signed request |
|-------------|----------|-----------------------|
| Authentication (sign-in) | Yes | Yes |
| Provision identity | Yes | Yes |
| VerusPay invoice | Yes | No |
| Create wallet backup | Yes | No |
| Identity update | Only with **Enable experimental deeplinks** on | Yes |
| App encryption | Only with **Enable experimental deeplinks** on | Yes |
| User data request | Only with **Enable experimental deeplinks** on | Yes |
| Data packet request | Only with **Enable experimental deeplinks** on | Yes |
| App authorization | No (not in v1.1.1) | n/a |

The setting is in the wallet's general settings and is off unless the user turns it on. The wallet never delivers an app encryption response unencrypted, and it refuses app encryption details that carry no `encryptResponseToAddress` ("App encryption requests must specify encryptResponseToAddress.").

---

## Common Problems

| Symptom | Likely cause |
|---------|-------------|
| Wallet: "This type of request requires a signature" | The request is unsigned and contains something other than an invoice or backup detail |
| Wallet: "This type of request is currently experimental and disabled in your general wallet settings." | The request holds an identity update, app encryption, user data or data packet detail and the user has not enabled experimental deeplinks |
| Wallet: "Authentication request has expired." | `expiryTime` has passed; create a fresh request per attempt |
| Wallet: "Response POST URLs must use HTTPS." | The POST response address is `http://` |
| `createGenericRequest` throws "Require VerifiableSignatureData to be filled in..." | `signature` was not set on the request parameters |
| `verifyGenericResponse` returns false for a real response | No `createdAt`, or your node is not synced, or you verified against the wrong chain |
| "Unrecognized or incompatible generic request protocol version" | The link is not `verus://1/...` |

---

## Sources

- [`verusid-ts-client`](https://github.com/VerusCoin/verusid-ts-client), `src/VerusIdInterface.ts` (`master`, 2026-12-13, and commit `e18701f` used by Verus Mobile v1.1.1). The upstream example is `src/__tests__/live/genericenvelope.test.ts`.
- [`verus-typescript-primitives`](https://github.com/VerusCoin/verus-typescript-primitives), `src/vdxf/classes/request/GenericRequest.ts` and `src/vdxf/classes/login/` (`master`, 2026-12-13).
- [Verus Mobile](https://github.com/VerusCoin/Verus-Mobile) source at tag `v1.1.1`, `src/utils/deeplink/` and `src/containers/DeepLink/`.
- [verus.io/dream](https://verus.io/dream).
