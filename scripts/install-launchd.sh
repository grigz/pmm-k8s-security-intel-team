#!/usr/bin/env bash
# Install launchd job for Mon/Wed/Fri noon PMM digest (macOS).
set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$BASE/config/com.pmm.k8s-security-digest.plist.template"
PLIST_DEST="$HOME/Library/LaunchAgents/com.pmm.k8s-security-digest.plist"

mkdir -p "$BASE/output/logs" "$HOME/Library/LaunchAgents"

sed \
  -e "s|__REPO_ROOT__|$BASE|g" \
  -e "s|__HOME__|$HOME|g" \
  "$TEMPLATE" > "$PLIST_DEST"

chmod +x "$BASE/scripts/run-pmm-scheduled.sh"

echo "Installed launchd plist → $PLIST_DEST"
echo
echo "Load job:"
echo "  launchctl bootstrap gui/\$(id -u) \"$PLIST_DEST\""
echo
echo "If using cron instead, unload launchd first:"
echo "  launchctl bootout gui/\$(id -u)/com.pmm.k8s-security-digest"
echo
echo "Logs:"
echo "  $BASE/output/logs/launchd.out.log"
echo "  $BASE/output/logs/launchd.err.log"
