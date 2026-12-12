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
