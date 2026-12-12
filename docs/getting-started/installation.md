# Installing Verus

This guide walks you through downloading and installing Verus on your computer. No prior experience needed.

## Choose Your Software

Verus offers two options:

| Option | Best For | Description |
|--------|----------|-------------|
| **Verus Desktop** | Most users | Graphical wallet with mining, staking, and VerusID management built in |
| **Verus CLI** | Advanced users, servers | Command-line tools (`verusd`, `verus`) for headless operation |

## System Requirements

> The figures below are community-reported and approximate, as of December 2026. The v1.3.0 release states no system requirements; the v1.3.0-1 release notes say the daemon now uses about half the memory or less, without giving figures.

- **OS**: Linux (Ubuntu 18.04+), macOS (10.14+), Windows (10+)
- **RAM**: 4 GB minimum, 8 GB recommended
- **Disk**: 15+ GB free (blockchain grows over time)
- **CPU**: Any modern x86_64 processor; ARM64 supported on Linux
- **Network**: Broadband internet for initial sync

## Download

### Official Sources

- **Website**: [https://verus.io/wallet](https://verus.io/wallet)
- **GitHub Releases**: [https://github.com/VerusCoin/VerusCoin/releases](https://github.com/VerusCoin/VerusCoin/releases)

> ⚠️ **Only download from official sources.** Never trust links from unofficial channels.

### Verus Desktop

Download from [verus.io/wallet](https://verus.io/wallet) — installers available for Linux, macOS, and Windows.

### Verus CLI

Download the appropriate archive from [GitHub Releases](https://github.com/VerusCoin/VerusCoin/releases):

| Platform | Filename Pattern |
|----------|-----------------|
| Linux x86_64 | `Verus-CLI-Linux-v*-x86_64.tgz` |
| Linux ARM64 | `Verus-CLI-Linux-v*-arm64.tgz` |
| macOS | `Verus-CLI-MacOS-v*.tgz` |
| Windows | `Verus-CLI-Windows-v*.zip` |

## Install — Linux

**Dependencies (if on a fresh system; package names vary by distribution and release, community-reported):**
```bash
sudo apt-get install libcurl3 g++-multilib    # Ubuntu/Debian
```

```bash
# Extract the downloaded archive (it holds a signed inner .tar.gz and a signature text file)
tar -xzf Verus-CLI-Linux-v*.tgz

# Verify the signature (see "Verifying Signatures" below), then extract the inner archive
tar -xzf Verus-CLI-Linux-v*.tar.gz

# Move into the verus-cli directory it created, then make binaries executable (usually already set)
cd verus-cli
chmod +x verusd verus fetch-params
```

### Zcash Parameters (Auto-Downloaded)

The daemon automatically downloads the required Zcash cryptographic parameters (~1.7 GB to `~/.zcash-params/`) on first run. The official docs recommend running `fetch-params` before first start, but the daemon will handle it if you skip this step:

```bash
./fetch-params   # Recommended before first start; daemon auto-downloads if missing
```

## Install — macOS

```bash
tar -xzf Verus-CLI-MacOS-v*.tgz
```

Then verify the signature and extract the inner archive in the same way as on Linux. Only the Linux x86_64 archive was opened in the v1.3.0 audit; the layout of the macOS archive is assumed to match.

If macOS blocks execution, go to **System Preferences → Security & Privacy** and click **Allow**.

## Install — Windows

1. Extract the downloaded `.zip` file. It holds a folder `Verus-CLI-Windows-v<version>` with a second `.zip` of the same name and a signature text file
2. Verify the signature (see "Verifying Signatures" below), then extract the inner `.zip` to a folder (e.g., `C:\`). It creates a `verus-cli` folder holding `verusd.exe`, `verus.exe`, `fetch-params.bat` and `fetch-bootstrap.bat`
3. Open **Command Prompt** or **PowerShell**
4. Navigate to that folder: `cd C:\verus-cli`

> Zcash parameters are downloaded automatically on first daemon start. You can optionally run `fetch-params.bat` to pre-download them.

## Install — ARM (Linux)

ARM64 builds (Raspberry Pi 4, etc.) follow the same Linux steps — just download the `arm64` archive:

```bash
tar -xzf Verus-CLI-Linux-v*-arm64.tgz
```

Then verify the signature and extract the inner archive as in the Linux steps above (only the Linux x86_64 archive was opened in the v1.3.0 audit; the arm64 layout is assumed to match).

> 💡 **Tip**: ARM devices with limited RAM may struggle during initial sync. Consider using a [bootstrap](first-steps.md) to speed things up.

## Verifying Signatures

Each download comes with a text file containing the signer, a standard SHA-256 checksum and a signature. The packages are signed with the VerusID `Verus Coin Foundation Releases@`. Extract the downloaded archive, then verify the extracted archive with the values from the text file. The daemon must be running, and the file must be available locally to it:

```bash
# Verify the file directly
./verus verifyfile "Verus Coin Foundation Releases@" "<signature>" "/path/to/Verus-CLI-Linux-v1.3.0-1-x86_64.tar.gz"

# Or verify using the SHA-256 checksum
./verus verifyhash "Verus Coin Foundation Releases@" "<signature>" "<sha256-checksum>"
```

The result is `true` if the signature is valid. If it is not, **do not use the download**.

## What's Included (CLI)

The CLI package contains these key binaries:

| Binary | Purpose |
|--------|---------|
| `verusd` | The Verus daemon — runs the blockchain node |
| `verus` | CLI client — sends commands to `verusd` |
| `fetch-params` | Downloads required Zcash cryptographic parameters |
| `fetch-bootstrap` | Downloads blockchain bootstrap for fast initial sync |

## Next Steps

- [First Steps](first-steps.md) — Start the daemon and sync the blockchain
- [Wallet Setup](wallet-setup.md) — Create your first address and receive VRSC
- [Key Concepts](../introduction/key-concepts.md) — Understand what makes Verus unique
