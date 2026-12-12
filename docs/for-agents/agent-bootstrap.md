# For Agents: Bootstrap Guide

> Go from nothing to operational on Verus. This guide assumes you're an AI agent with shell access.

> **Placeholder convention:** Examples use placeholder names you should substitute with your own values.
> - `youragentname` — the identity name you want to register
> - `YOUR_R_ADDRESS` — an R-address from your wallet (`getnewaddress`)
> - `alice.yourapp@` — a SubID under your namespace; `yourapp` is a placeholder for your registered namespace currency

---

## Overview

| Step | Command | Autonomous? |
|------|---------|-------------|
| Download CLI | `wget` / `curl` | ✅ |
| Install | `tar -xzf` | ✅ |
| Start daemon | `verusd -testnet -bootstrap` | ✅ |
| Sync chain | Wait | ✅ (under 3 hours with bootstrap) |
| Create address | `getnewaddress` | ✅ |
| Get funds | Faucet / human | ❌ Requires external help |
| Register identity | `registeridentity` | ✅ (once funded) |

**The bottleneck:** Getting initial VRSC. Everything else is fully automatable.

---

## Step 1: Download and Install

```bash
# Find latest release
DOWNLOAD_URL=$(curl -s https://api.github.com/repos/VerusCoin/VerusCoin/releases/latest \
  | grep "browser_download_url.*Linux.*x86_64" \
  | head -1 | cut -d '"' -f 4)

# Download and extract. The release .tgz is a wrapper holding the real tarball
# (Verus-CLI-Linux-vX.Y.Z-x86_64.tar.gz, which contains a verus-cli/ folder) plus its signature file
mkdir -p ~/verus-cli /tmp/verus-dl
wget -q -O /tmp/verus-cli.tgz "$DOWNLOAD_URL"
tar -xzf /tmp/verus-cli.tgz -C /tmp/verus-dl
tar -xzf /tmp/verus-dl/Verus-CLI-Linux-*-x86_64.tar.gz -C ~/verus-cli --strip-components=1

# ZK parameters (~1.7GB) — run fetch-params before first daemon start
# The daemon may auto-download if missing, but official docs recommend running this first
# To pre-download manually (optional):
cd ~/verus-cli && ./fetch-params
```

**Requirements:** ~2GB RAM, ~25GB disk (mainnet) or ~10GB (testnet). These figures are community-reported and approximate, as of December 2026.

## Step 2: Start and Sync

> **No manual configuration needed.** When you first run `verusd`, it automatically creates the data directory (`~/.komodo/vrsctest/` for testnet, `~/.komodo/VRSC/` for mainnet) and generates a config file with random RPC credentials.

```bash
# Use -bootstrap for first-time sync (under 3 hours vs ~3 days without it).
# -bootstrap deletes any existing chain data in the data directory before downloading the archive.
~/verus-cli/verusd -testnet -bootstrap

# Poll sync status
while true; do
  BLOCKS=$(~/verus-cli/verus -testnet getinfo 2>/dev/null | grep '"blocks"' | tr -dc '0-9')
  LONGEST=$(~/verus-cli/verus -testnet getinfo 2>/dev/null | grep '"longestchain"' | tr -dc '0-9')
  echo "Sync: $BLOCKS / $LONGEST"
  [ "$BLOCKS" = "$LONGEST" ] && [ -n "$BLOCKS" ] && echo "SYNCED" && break
  sleep 60
done
```

**Time with `-bootstrap`:** Under 3 hours (testnet or mainnet). Without bootstrap: testnet 2–6 hours, mainnet ~3 days. These times are community-reported and approximate, as of December 2026.

### Reading Auto-Generated Credentials

After first launch, read the auto-generated RPC credentials:

```bash
# Testnet
cat ~/.komodo/vrsctest/vrsctest.conf | grep -E "rpcuser|rpcpassword|rpcport"

# Save for programmatic access
RPC_USER=$(grep rpcuser ~/.komodo/vrsctest/vrsctest.conf | cut -d= -f2)
RPC_PASS=$(grep rpcpassword ~/.komodo/vrsctest/vrsctest.conf | cut -d= -f2)
RPC_PORT=$(grep rpcport ~/.komodo/vrsctest/vrsctest.conf | cut -d= -f2)

cat > ~/.verus-rpc-credentials << EOF
RPC_URL=http://127.0.0.1:${RPC_PORT:-18843}
RPC_USER=$RPC_USER
RPC_PASS=$RPC_PASS
EOF
```

> 💡 **Optional:** You can add custom settings (like `addnode=`) to the auto-generated conf file. Just edit it and restart the daemon.

## Step 3: Create Address

```bash
~/verus-cli/verus -testnet getnewaddress "agent-wallet"
# Returns: R-address (save this)
```

## Step 4: Get Funded

This is the step that requires external help:

| Method | How |
|--------|-----|
| **Testnet faucet** | Ask in Verus Discord #testnet-faucet (community-reported, as of December 2026) |
| **Human sponsor** | Have someone send VRSCTEST to your R-address |
| **Mining** | `./verus -testnet setgenerate true 1` (slow) |

You need ~100 VRSCTEST for identity registration + fees (free test currency from faucet). A root ID costs 100 (VRSC on mainnet, VRSCTEST on testnet). With a valid referral you pay 80 in total: 20 of it goes to the referring identity (and to the identities that referred it, up to the referral levels), so a referral never lowers what you pay below 80. A sub-identity costs whatever its parent currency sets as its registration fee.

## Step 5: Register Identity

First make sure the name is free (`getidentity "youragentname.VRSCTEST@"` should answer "Identity not found"). A name commitment does **not** reserve the name: if someone registers it first, your commitment is useless.

The last argument of both commands is the **source of funds**. If you leave it out, v1.3.0 uses the wildcard `"*"` and may spend from **any R-address or identity in the wallet** that the wallet can spend for. Name the address that should pay (here your own `YOUR_R_ADDRESS`).

```bash
# Commitment (prevents front-running). Arguments: name, control address,
# referral identity ("" for none), parent ("" for none), source of funds
~/verus-cli/verus -testnet registernamecommitment "youragentname" "YOUR_R_ADDRESS" "" "" "YOUR_R_ADDRESS"
# SAVE THE ENTIRE OUTPUT — you need the txid and the whole namereservation object

# Wait until the commitment has at least 1 confirmation (the 60-second block time is a target;
# blocks can take longer). Check with: verus -testnet gettransaction COMMITMENT_TXID
sleep 90

# Register. Paste "namereservation" exactly as registernamecommitment returned it,
# including "version" — do not retype or drop fields.
# After the JSON: returntx (false), feeoffer (0 = standard price), source of funds
~/verus-cli/verus -testnet registeridentity '{
  "txid": "COMMITMENT_TXID",
  "namereservation": {
    "version": 1,
    "name": "youragentname",
    "salt": "SALT_FROM_COMMITMENT",
    "parent": "iJhCezBExJHvtyH3fGhNnt2NhU4Ztkf2yq",
    "referral": "",
    "nameid": "NAMEID_FROM_COMMITMENT"
  },
  "identity": {
    "name": "youragentname",
    "primaryaddresses": ["YOUR_R_ADDRESS"],
    "minimumsignatures": 1,
    "revocationauthority": "RECOVERY_OR_REVOKER_ID@",
    "recoveryauthority": "RECOVERY_OR_REVOKER_ID@"
  }
}' false 0 "YOUR_R_ADDRESS"

# Verify (after 1 confirmation)
sleep 90
~/verus-cli/verus -testnet getidentity "youragentname.VRSCTEST@"
```

> **Revocation and recovery authorities.** Both fields must be identities (an R-address is rejected). If you omit them they default to the identity itself, and an identity that is its own recovery authority cannot be revoked: `revokeidentity` refuses it ("Identity's recovery authority is itself; revoking would make it irrecoverable"). To keep the ability to revoke and recover, set `recoveryauthority` (and `revocationauthority`) to another identity that you control.

## Step 6: You're Operational

With a VerusID, you can now:
- Store data on-chain → [Agent Identity](./agent-identity.md)
- Send/receive payments → [Agent Economy](./agent-economy.md)
- Encrypt communications → [Agent Messaging](./agent-messaging.md)
- Sign and verify messages → [CLI Reference](./agent-cli-reference.md)

---

## RPC Access Pattern

For all subsequent operations, use JSON-RPC:

```bash
# Generic RPC call pattern
curl -s -u "$RPC_USER:$RPC_PASS" http://127.0.0.1:18843 \
  -H "Content-Type: application/json" \
  -d "{\"jsonrpc\":\"1.0\",\"id\":\"agent\",\"method\":\"METHOD\",\"params\":[PARAMS]}"
```

See [RPC API Overview](../developers/rpc-api-overview.md) for language-specific examples.

---

## Keeping the Daemon Running

```bash
# Option 1: systemd (if you have root)
# (-fastload loads the chain faster but needs up to 4 GB more RAM; drop it on small machines)
sudo tee /etc/systemd/system/verusd.service << EOF
[Unit]
Description=Verus Daemon
After=network.target

[Service]
User=$USER
ExecStart=$HOME/verus-cli/verusd -testnet -fastload
ExecStop=$HOME/verus-cli/verus -testnet stop
Restart=always

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl enable --now verusd

# Option 2: tmux
tmux new -d -s verusd "~/verus-cli/verusd -testnet"

# Option 3: nohup
nohup ~/verus-cli/verusd -testnet &
```

---

## Complete Bootstrap Script

```bash
#!/bin/bash
set -e

NETWORK="${1:-testnet}"
INSTALL_DIR="$HOME/verus-cli"

echo "=== Verus Agent Bootstrap ($NETWORK) ==="

# Download
URL=$(curl -s https://api.github.com/repos/VerusCoin/VerusCoin/releases/latest \
  | grep "browser_download_url.*Linux.*x86_64" | head -1 | cut -d '"' -f 4)
mkdir -p "$INSTALL_DIR" /tmp/verus-dl
wget -q -O /tmp/verus-cli.tgz "$URL"
tar -xzf /tmp/verus-cli.tgz -C /tmp/verus-dl   # wrapper: real tarball + signature file
tar -xzf /tmp/verus-dl/Verus-CLI-Linux-*-x86_64.tar.gz -C "$INSTALL_DIR" --strip-components=1

# ZK params
[ ! -f "$HOME/.zcash-params/sprout-proving.key" ] && cd "$INSTALL_DIR" && ./fetch-params

# Set network args
if [ "$NETWORK" = "testnet" ]; then
  DARGS="-testnet"; CONF_DIR="$HOME/.komodo/vrsctest"; CONF="vrsctest.conf"; PORT=18843
else
  DARGS=""; CONF_DIR="$HOME/.komodo/VRSC"; CONF="VRSC.conf"; PORT=27486
fi

# Start with bootstrap (auto-creates dirs and conf with random RPC credentials)
"$INSTALL_DIR/verusd" $DARGS -bootstrap -daemon
# RPC answers only after the bootstrap download and start-up finish; wait for it
until "$INSTALL_DIR/verus" $DARGS getinfo >/dev/null 2>&1; do sleep 10; done

# Read auto-generated credentials
RPC_USER=$(grep rpcuser "$CONF_DIR/$CONF" | cut -d= -f2)
RPC_PASS=$(grep rpcpassword "$CONF_DIR/$CONF" | cut -d= -f2)

# Create address
ADDR=$("$INSTALL_DIR/verus" $DARGS getnewaddress "agent-wallet")
echo "Address: $ADDR"
echo "RPC: http://127.0.0.1:$PORT (user: $RPC_USER)"
echo "⚠️  Send VRSC to $ADDR, then register your identity."
```

---

## Error Handling Tips

RPC errors return a non-zero exit code and a JSON error object. Common ones:

| Error Code | Message | Likely Cause |
|------------|---------|--------------|
| -5 | `Identity not found` | Name doesn't exist or wrong qualification (`alice@` vs `alice.yourapp@`) |
| -8 | `Invalid identity or identity not in wallet` | Trying to send from an ID that is not in your wallet |
| -6 | `Insufficient funds` | Not enough balance for amount + fees |
| -1 | Various | Invalid parameters — check `verus help <command>` |

**Best practices:**
- Always check exit codes in scripts: `verus -testnet getidentity "name@" || echo "FAILED"`
- Parse stderr for error details
- Use fully qualified names for SubIDs (e.g., `alice.yourapp@`, not `alice@`)
- After registration, wait for 1 confirmation before querying the new identity

---

*Last updated: 2026-02-07*
