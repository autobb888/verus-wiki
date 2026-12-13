# Verus Mobile v1.1.1 source: wallet requests (public source record)

Source: `https://github.com/VerusCoin/Verus-Mobile`, tag `v1.1.1` (commit `d82d0e8`, 2026-11-15), read 2026-12-13.
The code was read, not run. The release notes for the same version are in `../release-notes/verus-mobile-v1.1.1.md`.

- `package.json`: version `1.1.1`; depends on `verus-typescript-primitives` at commit
  `d5e3068021cfa83e3aae489403f4d63aad0c1a6c` and `verusid-ts-client` at commit
  `e18701f69153c9eb81927a5c9dfff794bc974a26`.
- `src/sagas/deeplink.js` (line 65): incoming links are parsed with `GenericRequest.fromWalletDeeplinkUri`. The same
  file still handles the older formats: `LoginConsentRequest` (line 134) and `VerusPayInvoice.fromWalletDeeplinkUri`
  (line 151).
- `src/containers/VerusPay/VerusPay.js` (line 119): the in-app QR scanner also parses a scanned string with
  `GenericRequest.fromWalletDeeplinkUri`.
- `src/utils/deeplink/validator/envelopeValidator.js`: detail types the wallet has a validator for:
  authentication request, identity update request, provision identity details, VerusPay invoice details, app
  encryption request, create wallet backup details, spendable key details, user data request, data packet request.
  A detail type without a validator is rejected ("No validator function found for key ...").
- Same file, `validateGenericRequest`: an unsigned request is refused with "This type of request requires a
  signature" unless every detail is a VerusPay invoice, a spendable key detail or a wallet backup detail. A request
  with an app or delegator identity must also be signed.
- `src/utils/deeplink/experimentalDeeplinks.js`: four detail types are experimental: identity update request, app
  encryption request, user data request, data packet request. A request containing any of them is refused with
  "This type of request is currently experimental and disabled in your general wallet settings." unless the
  setting is on.
- `src/containers/Settings/WalletSettings/GeneralWalletSettings/GeneralWalletSettings.js` (lines 392-393): the
  setting is titled "Enable experimental deeplinks", described as "Allow deeplinks that include experimental
  features (identity update, app encryption, credentials, data packets, etc.)". It is off unless the user turns it
  on.
- `src/utils/deeplink/validator/authenticationRequestValidator.js`: an authentication request whose `expiryTime`
  has passed is refused with "Authentication request has expired."
- `src/utils/deeplink/genericResponse/prepareGenericResponseForSigning.js` (lines 14-15): the response's
  `requestHash` is `request.getRawDataSha256()`, hash type SHA-256.
- `src/containers/DeepLink/GenericRequestComplete/GenericRequestComplete.js` (lines 133-180): the wallet picks the
  first response URI of type POST, otherwise the first of type REDIRECT. For POST it sends the serialized response
  as the body with `Content-Type: application/octet-stream`. For REDIRECT it opens the URI with one added query
  parameter whose name is the generic-response key (`i9JzVt59mAVHqjc8WAQJx7bEFAQ4ffuhrC`) and whose value is the
  base64url response.
- `src/utils/deeplink/genericResponse/responseDeliverySecurity.js`: POST response URLs must use HTTPS ("Response
  POST URLs must use HTTPS."); an app encryption response is never delivered unencrypted.
- No file under `src/` mentions app authorization requests (`AppAuthorization`), which exist in the libraries'
  current `master`.
