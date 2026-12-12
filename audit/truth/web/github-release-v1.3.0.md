# GitHub release v1.3.0 (public web record)

Source: `https://api.github.com/repos/VerusCoin/VerusCoin/releases/tags/v1.3.0`, read 2026-12-12 (HTTP 200).

- Release name and tag: `v1.3.0`; published 2026-12-02; commit `b77518fc`.
- Assets (exact names):
  - `Verus-CLI-Linux-v1.3.0-x86_64.tgz`
  - `Verus-CLI-Linux-v1.3.0-arm64.tgz`
  - `Verus-CLI-MacOS-v1.3.0.tgz`
  - `Verus-CLI-Windows-v1.3.0.zip`
- The archives end in `.tgz` (not `.tar.gz`) and the macOS one is spelled `MacOS`.
- The release text describes three steps: extract the downloaded archive; verify the signature of the
  extracted archive with the extracted text file; extract that archive to the desired directory. The
  inner archive in its example is `Verus-CLI-Linux-v1.3.0-x86_64.tar.gz` inside a folder
  `Verus-CLI-Linux-v1.3.0`. Packages are signed by `Verus Coin Foundation Releases@`.
- The release text states no system requirements (RAM, disk, OS versions), does not describe the
  files inside the archive, and does not mention `fetch-params`, the bootstrap or a maximum supply.

## Archive layout (downloaded and listed 2026-12-12, nothing executed)

`https://github.com/VerusCoin/VerusCoin/releases/download/v1.3.0/Verus-CLI-Linux-v1.3.0-x86_64.tgz`
(12,302,072 bytes, sha256 `d701089cb0751ef502075fb88deb396769e44be42d39838fba17bc1f715dfff3`, the
digest GitHub reports for the asset).

- The downloaded `.tgz` holds two files: `Verus-CLI-Linux-v1.3.0-x86_64.tar.gz` and
  `Verus-CLI-Linux-v1.3.0-x86_64.tar.gz.signature.txt` (JSON with `hash`, `signature`, `signer`
  `Verus Coin Foundation Releases@`).
- The inner `.tar.gz` holds one folder, `verus-cli/`, with `verusd`, `verus`, `fetch-params`,
  `fetch-bootstrap`, `README.txt`, and a `.signature.txt` file for each of them.
- So installing takes two extractions:
  `tar -xzf Verus-CLI-Linux-v1.3.0-x86_64.tgz` then `tar -xzf Verus-CLI-Linux-v1.3.0-x86_64.tar.gz`,
  which leaves the programs in `verus-cli/`. A single `tar -xzf … --strip-components=1` on the
  download does NOT produce `verusd`; it only unpacks the inner archive and the signature file.
- Only the Linux x86_64 archive was opened. The other three assets are assumed, not checked, to
  follow the same layout.

## Windows archive layout (downloaded and listed 2026-12-12, nothing executed)

`https://github.com/VerusCoin/VerusCoin/releases/download/v1.3.0/Verus-CLI-Windows-v1.3.0.zip`
(13,240,941 bytes, sha256 `f8894346cc258a793ca4a65ef51a1bfea620899bb1a60b44c4b59037b32cdf94`).

- The downloaded `.zip` holds a folder `Verus-CLI-Windows-v1.3.0/` with two files: an inner
  `Verus-CLI-Windows-v1.3.0.zip` and `Verus-CLI-Windows-v1.3.0.zip.signature.txt`.
- The inner `.zip` holds one folder, `verus-cli/`, with `verusd.exe`, `verus.exe`,
  `fetch-params.bat`, `fetch-bootstrap.bat`, `README.txt`, and a `.signature.txt` for each.
- So Windows also needs two extractions, and `fetch-params.bat` is in the package.
- The macOS and Linux arm64 archives were not opened.
