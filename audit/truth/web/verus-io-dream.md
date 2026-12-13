# verus.io/dream (public web record)

Source: `https://verus.io/dream`, read 2026-12-13 (HTTP 200, 248,798 bytes). Page title: "DREAM: A New Application Model | Verus".
The points below are a summary in this wiki's words, except where quoted.

- Expansion of the name: "DREAM: The Decentralized, Rights-preserving, Encrypted Application Model."
- Page heading: "A new application model for user-owned identity, data, and money".
- What it gives applications: a structured way to request sign-in, payments, identity updates, encryption and
  data access through a compatible Verus wallet. The user chooses which VerusID to use and reviews the requested
  actions in the wallet; after approval the wallet returns a signed response, which the application verifies.
- Three steps under "How a DREAM request works": the app creates a request (it describes the actions and where the
  wallet should return its response); the user reviews the request in the wallet and approves or rejects; the app
  verifies the signed response before continuing.
- Applications still run their own interfaces, servers and business logic and decide how and where data is stored.
- Meaning of the letters, as given on the page:
  - D, Decentralized: identity and value are verified through Verus protocol rules; the application can request an
    action without becoming the user's identity provider, payment intermediary or data custodian.
  - R, Rights-preserving: the wallet shows what the application asks for; the user decides what to share, sign,
    pay, prove or unlock.
  - E, Encrypted: supported application data can be encrypted before it is stored or transferred; the server can
    hold the ciphertext without being able to read it.
  - A, Application: the same request and response pattern supports authentication, payments, identity actions and
    app encryption.
  - M, Model: the complete pattern of request, wallet review, verified signed response.
- Comparison table on the page (layer: typical custodial app / DREAM app model): identity (app creates the account
  and controls recovery / user brings a portable VerusID and chooses what to share); data (server stores readable
  records / encrypted data can stay with the user, on a server that cannot read it, or with their VerusID);
  payments (a payment processor sits between user and app / the wallet can approve payment in the same request);
  permissions (consent spread across settings, sessions and terms / the wallet shows the request before the user
  signs).
- Caveat stated on the page: "Content attached to a VerusID is recorded on-chain. Encryption can hide the contents,
  but not the identity update itself."
- Two example applications, both described as in development: VerusSky (a Verus-enabled layer on top of Bluesky,
  by Mike Toutonghi, adding VerusID sign-in, profile linking checked by a signed proof, and payments through
  VerusPay) and Verus Notes (a desktop notes app; notes are encrypted on the device, optional cloud sync stores
  only encrypted records, the wallet unlocks the vault through an encryption request).
- Developer section: "DREAM applications use two TypeScript libraries": `verusid-ts-client` for the request and
  response lifecycle (create, sign, validate and verify GenericRequests and GenericResponses) and
  `verus-typescript-primitives` for request envelopes, response URIs, wallet deeplinks and the individual request
  detail objects. Links go to `github.com/Veruscoin/verusid-ts-client` and
  `github.com/Veruscoin/verus-typescript-primitives`.

Related public record, read the same day: `https://github.com/BuildWithDreams/dream-info` (README, repository created
2026-04-22). It is a community resource list, not an official Verus page. It says DREAM "was introduced by Mike
Toutonghi at Paris Blockchain Week 2026" and links a recording of the talk at `https://youtu.be/8alMlLVcZuU`.
The wiki did not watch the recording.
