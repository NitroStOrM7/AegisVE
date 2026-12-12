#!/usr/bin/env bash
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/NitroStOrM7/proxmox-devsecops-private-cloud/main"
INSTALL_BIN="/usr/local/bin/aegisctl"
CONFIG_DIR="/etc/aegis"

echo "[*] Installing aegisctl (Proxmox VE Zero-Trust DevSecOps CLI v3.0.0)..."

if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] Python 3 is required. Install it with: apt-get install -y python3"
  exit 1
fi

if [ -f "./aegisctl" ]; then
  install -m 0755 ./aegisctl "$INSTALL_BIN"
else
  curl -fsSL "${REPO_RAW}/aegisctl" -o "$INSTALL_BIN"
  chmod 0755 "$INSTALL_BIN"
fi

mkdir -p "$CONFIG_DIR"
if [ ! -f "${CONFIG_DIR}/mode.conf" ]; then
  echo "enforce" > "${CONFIG_DIR}/mode.conf"
fi

echo "[+] Installed successfully! Run 'aegisctl --help' or 'aegisctl status' to verify."
