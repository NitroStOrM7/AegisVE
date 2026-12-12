#!/usr/bin/env bash
set -euo pipefail
source /etc/aegis/azure.env
OSCAL_FILE="/var/log/proxmox-oscal-ssp.json"
[ -f "$OSCAL_FILE" ] || { echo "No OSCAL file at $OSCAL_FILE"; exit 0; }
TS=$(date -u +%Y%m%dT%H%M%SZ)

az storage blob upload \
  --account-name "$STORAGE_ACCOUNT" \
  --account-key "$STORAGE_KEY" \
  --container-name oscal-ssp-archive \
  --file "$OSCAL_FILE" \
  --name "proxmox-oscal-ssp-latest.json" \
  --overwrite --only-show-errors

az storage blob upload \
  --account-name "$STORAGE_ACCOUNT" \
  --account-key "$STORAGE_KEY" \
  --container-name oscal-ssp-archive \
  --file "$OSCAL_FILE" \
  --name "archive/proxmox-oscal-ssp-${TS}.json" \
  --overwrite --only-show-errors

echo "Synced OSCAL SSP to Azure Blob Storage ($STORAGE_ACCOUNT/oscal-ssp-archive)"
