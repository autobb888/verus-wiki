# GenericRequest in the Verus TypeScript libraries (public source record)

Read 2026-12-13 from public GitHub repositories. The code was read, not run: this record states what the source
says, not behaviour the wiki observed.

| Repository | Commit read | Commit date |
|---|---|---|
| `VerusCoin/verusid-ts-client` (branch `master`) | `249b42d` | 2026-12-13 |
| `VerusCoin/verusid-ts-client` (the commit Verus Mobile v1.1.1 depends on) | `e18701f69153c9eb81927a5c9dfff794bc974a26` | 2026-11-09 |
| `VerusCoin/verus-typescript-primitives` (branch `master`) | `a89f59a21f4735a9014a7a3a6c64b5d509b0d096` | 2026-12-13 |

Latest `verusid-ts-client` commit message on `master`: "Update verus libs and account for breaking changes to app
en..." (2026-12-13). `package.json` there: version `0.1.0`; depends on `@bitgo/utxo-lib` from
`github.com/VerusCoin/BitGoJS` and on `verus-typescript-primitives` at commit `a89f59a`.

## verus-typescript-primitives (`a89f59a`)

- `src/constants/deeplink.ts`: `DEEPLINK_PROTOCOL_URL_STRING = "verus"`, `DEEPLINK_PROTOCOL_URL_CURRENT_VERSION = 1`,
  `VERUS_MOBILE_GENERIC_REQUEST_HANDLER_ID = 0`, `VALU_MOBILE_GENERIC_REQUEST_HANDLER_ID = 1`.
- `src/vdxf/classes/request/GenericRequest.ts`: class `GenericRequest extends GenericEnvelope`. Extra fields:
  `responseURIs`, `encryptResponseToAddress` (a Sapling address), `preferredHandler`. Methods
  `toWalletDeeplinkUri()` returns `verus://1/<base64url of the serialized request>`; `toQrString()` returns the
  base64url string alone; `fromWalletDeeplinkUri(uri)` and `fromQrString(str)` parse them.
- `src/vdxf/classes/envelope/GenericEnvelope.ts`: envelope fields `version`, `flags`, `signature`
  (`VerifiableSignatureData`), `requestID`, `createdAt`, `salt`, `appOrDelegatorID`, `delegatorSystemID`, `details`
  (an array of ordinal objects). `getRawDataSha256()` hashes the envelope; `getDetailsIdentitySignatureHash(height)`
  is what gets signed.
- `src/vdxf/classes/response/GenericResponse.ts`: class `GenericResponse extends GenericEnvelope` with `requestHash`,
  `requestHashType`, `handledBy`.
- `src/vdxf/classes/ResponseURI.ts`: `TYPE_POST = 1`, `TYPE_REDIRECT = 2`; `ResponseURI.fromUriString(str, type)`
  (default type is redirect).
- `src/vdxf/classes/login/AuthenticationRequestDetails.ts`: fields `requestID`, `recipientConstraints`, `expiryTime`
  (UNIX timestamp), `flags`. `RecipientConstraint` types: `REQUIRED_ID = 1`, `REQUIRED_SYSTEM = 2`,
  `REQUIRED_PARENT = 3`.
- `src/vdxf/classes/login/AuthenticationResponseDetails.ts`: fields `requestID`, optional `storageIdentities`.
- `src/vdxf/classes/ordinals/`: one wrapper class per detail type: `AuthenticationRequest`, `AuthenticationResponse`,
  `ProvisionIdentityDetails`, `VerusPayInvoiceDetails`, `IdentityUpdateRequest`, `IdentityUpdateResponse`,
  `AppEncryptionRequest`, `AppEncryptionResponse`, `AppAuthorizationRequest`, `AppAuthorizationResponse`,
  `UserDataRequest`, `DataPacketRequest`, `DataResponse`, `DataDescriptor`, `CreateWalletBackupDetails`,
  `WalletBackup`, `SpendableKeyDetails` (each named `<Type>OrdinalVDXFObject`).
- `src/vdxf/keys.ts`: `GENERIC_REQUEST_DEEPLINK_VDXF_KEY` (`vrsc::request.generic`, `iLWiYHVjoTyoeKwji1B5vRT9Xr1aA9yyvX`)
  and `GENERIC_RESPONSE_DEEPLINK_VDXF_KEY` (`vrsc::response.generic`, `i9JzVt59mAVHqjc8WAQJx7bEFAQ4ffuhrC`).
- All of the classes named above are exported from the package index (`src/index.ts` re-exports
  `src/vdxf/classes/index.ts`).

## verusid-ts-client (`249b42d`, file `src/VerusIdInterface.ts`)

- Constructor (line 314): `new VerusIdInterface(chain, baseURL, config?, rpcRequestOverride?, APIAuth?)`.
- Line 3144: `createGenericRequest(params, primaryAddrWif?, getIdentityResult?, currentHeight?)`. Without a WIF it
  returns the unsigned request; with one it signs it. Line 3151: `createGenericResponse(...)`, same shape.
- Line 3017 (`signGenericEnvelope`): signing needs `params.signature` to be a `VerifiableSignatureData` holding the
  signer's `systemID` and `identityID`; it throws "Require VerifiableSignatureData to be filled in, without
  signatureAsVch to sign." otherwise.
- Line 3229: `verifyGenericRequest(envelope, getIdentityResult?, chainIAddr?, sigBlockTime?, acceptUnsigned = false,
  resolveSystem?, options?)`. Line 3588: `verifyGenericResponse(envelope, getIdentityResult?, chainIAddr?,
  sigBlockTime?)`.
- Line 3053 (`verifyGenericEnvelope`) with line 3084 (`verifySignatureCreationTime`): an envelope that is not signed
  fails; an envelope without an integer `createdAt` fails; `createdAt` must be within one hour
  (`IDENTITY_SIGNATURE_TIME_TOLERANCE_SECONDS = SECONDS_PER_HOUR`, line 169) of the time of the block the signature
  was made at.
- Line 3161 (`validateUnsignedGenericRequest`): ordering rules for `details`. At most one of each of
  authentication, provisioning, app encryption and wallet backup; a wallet backup detail must be first; the
  authentication detail must be first (or second after a wallet backup detail); a VerusPay invoice or identity
  update detail must be last, and only one of the two may appear; provisioning and app encryption details need an
  authentication detail before them.
- Lines 643-936: the LoginConsent methods (`createLoginConsentRequest`, `signLoginConsentRequest`,
  `verifyLoginConsentRequest`, `createLoginConsentResponse`, `signLoginConsentResponse`,
  `verifyLoginConsentResponse` and the related login-response methods) carry
  `@deprecated Legacy VerusID login, use GenericRequest class with login objects in details array`.
  Lines 947-1019: the VerusPay invoice methods carry `@deprecated Legacy VerusPay implementation, use GenericRequest
  class with invoice objects in details array`.
- `src/__tests__/live/genericenvelope.test.ts`: the upstream example. It calls `createGenericRequest` with
  `createdAt`, `salt`, `encryptResponseToAddress`, `details` and `signature`, then `verifyGenericRequest` on the
  result and on `GenericRequest.fromWalletDeeplinkUri(req.toWalletDeeplinkUri())`.

## verusid-ts-client at `e18701f` (what Verus Mobile v1.1.1 ships with)

- `createGenericRequest` (line 2714), `createGenericResponse` (2722), `signGenericRequest` (2730),
  `validateUnsignedGenericRequest` (2733) and `verifyGenericRequest` (2782) are present.
- The LoginConsent methods already carry the same `@deprecated` note (lines 564-875).
- `verifyGenericEnvelope` there also returns false for an envelope without `createdAt`.
- Its `package.json` depends on `verus-typescript-primitives` at commit `d5e3068021cfa83e3aae489403f4d63aad0c1a6c`.

## Not established by this record

- Nothing here was executed. The wiki has not sent a GenericRequest to a wallet or verified a wallet's response.
- Whether a request built with `master` of either library is accepted by Verus Mobile v1.1.1 (which pins older
  commits) is not known.
