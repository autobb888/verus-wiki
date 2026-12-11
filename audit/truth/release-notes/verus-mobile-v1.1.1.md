<!-- Verbatim release notes. Source: https://github.com/VerusCoin/Verus-Mobile/releases/tag/v1.1.1  Published: 2026-11-15T08:43:48Z  Retrieved: 2026-12-11 -->

## What's new:



- Guided VerusID name commitment and registration: For the first time, you can now register VerusIDs directly in Verus Mobile! If you access the "Identity registrations" page within the identity screen, you can access the new step-by-step identity registration flow, including support for sub-identities, referral discounts, automatic private receiving-address setup, and saved registration progress

- In-App VerusID management and updates: By pressing on an identity in your list of linked identities, and then pressing "modify identity", you can edit your controlling addresses, required signatures, recovery & revocation authorities, and private address

- Easily transfer VerusID ownership with convenience features: In addition to manually modifying your VerusID, you can also transfer it through the linked identities menu, with the option to return any funds held by it to your wallet, or transfer those as well. Additionally, you can transfer your identity to another VerusID, in which case the identity transferred will inherit the primary address structure, minimum signers, and private address of the destination identity.

- Automatically discover VerusIDs to link and link multiple at the same time: As suggested by a number of you, linking multiple identities has been a bit tedious with the one-at-a-time interface Verus Mobile has had until now. Well no longer! The link identities interface is now a page that searches up all identities available to you. You can search through them, tap on those you'd like to link to your wallet, and then press "Link identities" to link them all at once.

- Redesigned VerusID update review screens: The experimental deeplink VerusID update screens have been given a fresh look with readable content and clearer labels on data to be added to your VerusID.

- Improve encrypted identity uploads: Data being added to your identity is now processed for update locally on your device, making all encryption happen locally, and readying the VerusID update features for release.

- Rework App Encryption request authentication: App encryptions requests have been tweaked to follow the planned authentication model for their release

- Minor UI/display improvements: Improve the VerusID revocation/recovery flow, prevent the refresh spinner from appearing on automatic background data loading, fix a freeze when profile switching between profiles with VerusIDs, added more clear explanations for login failiures, fixed notification clearing so "clear all" only affects current profile, fix identity lookups on pbaas chains, tweak button appearance and labels throughout the app

- Performance improvements: Greatly improve app performance by bundling address balance called together, and adding support for call batching, so multiple rpc requests can be handled at once.


## Installation Instructions
To install, simply navigate to this page on your Android device, download and install the APK. You may need to enable apps from outside sources.

## Privacy and Permissions
No personal data is stored or collected by the Verus Mobile application, except as necessary for authentication. All authentication data is stored locally.

The Verus Mobile application uses the following permissions for the following reasons:
**Internet connectivity:** 
To fetch and post data and communicate with the blockchain through Electrum servers, the app requires internet connectivity. The signing of transactions is done locally and private keys are not shared over any network.

**Access to system alerts:** 
To notify the user of important ongoing events while using the Verus Mobile application, the Verus Mobile application uses the system alert framework on both iOS and Android.

**Camera and Audio access:** 
The Verus Mobile application's VerusPay QR code scanner is designed to read and parse VerusQR codes, or VerusPay invoices through the camera, and requires camera access to work properly. The user will be prompted to allow camera access upon first opening the VerusPay feature. Due to the current constraints of the library being used for VerusPay, the user will be asked to enable audio by default when starting VerusPay for the first time. Choosing to disable audio should in no way affect VerusPay's functionality. 

**Permission to vibrate the mobile device:** 
The Verus Mobile application uses the vibration feature of the mobile device it is running on for VerusPay, in order to give feedback upon the scan of a QR code invoice.

**Permission to read/write to phone memory:** 
The Verus Mobile application uses the mobile devices AsyncStorage memory storage to hold encrypted account data while the application isn't running.

This privacy policy applies to the version linking to this page. Future upgrades may amend this privacy policy without explicit notice to application users, and if so, will provide the new privacy policy or links to the new privacy policy as part of the upgraded version.

## Disclaimer

This is experimental and unfinished software. Use at your own risk! No warranty for any kind of damage!
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The enclosed copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.