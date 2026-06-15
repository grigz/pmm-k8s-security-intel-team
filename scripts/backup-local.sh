#!/usr/bin/env bash
# Encrypted-local backup of secrets + messaging guides (not in GitHub).
# Usage: scripts/backup-local.sh [output-dir]
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="${1:-$HOME/Desktop/pmm-k8s-intel-backups}"
STAMP="$(date +%Y-%m-%d)"
ARCHIVE="$OUT_DIR/pmm-k8s-intel-local-$STAMP.tar.gz"

mkdir -p "$OUT_DIR"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

[[ -f "$REPO/.secrets/env" ]] && cp "$REPO/.secrets/env" "$TMP/env"
[[ -d "$REPO/Messaging-Guides" ]] && cp -R "$REPO/Messaging-Guides/." "$TMP/Messaging-Guides/"

tar -czf "$ARCHIVE" -C "$TMP" .
echo "Local backup written: $ARCHIVE"
echo "Store in iCloud, 1Password secure note, or encrypted disk — not in public git."
