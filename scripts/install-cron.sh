#!/usr/bin/env bash
# Install Mon/Wed/Fri noon cron job for PMM market intelligence.
set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
CRON_SCRIPT="$BASE/scripts/cron-run-pmm-digest.sh"
MARKER="# pmm-k8s-security-digest"
CRON_LINE="0 12 * * 1,3,5 $CRON_SCRIPT"

chmod +x "$CRON_SCRIPT"
chmod +x "$BASE/scripts/run-pmm-scheduled.sh"

mkdir -p "$BASE/output/logs"

echo "=== PMM cron installer ==="
echo
echo "Schedule: Mon/Wed/Fri 12:00 PM America/Chicago"
echo "Runner:   $CRON_SCRIPT"
echo "Logs:     $BASE/output/logs/cron.log"
echo

existing="$(crontab -l 2>/dev/null || true)"
if printf '%s\n' "$existing" | grep -Fq "$MARKER"; then
  echo "Crontab entry already installed ($MARKER)."
else
  {
    printf '%s\n' "$existing" | sed '/^$/d'
    echo "$MARKER"
    echo "SHELL=/bin/bash"
    echo "TZ=America/Chicago"
    echo "$CRON_LINE"
  } | crontab -
  echo "Crontab entry installed."
fi

echo
echo "Current crontab:"
crontab -l
echo

if launchctl print "gui/$(id -u)/com.pmm.k8s-security-digest" &>/dev/null; then
  echo "Note: launchd job com.pmm.k8s-security-digest is still loaded."
  echo "Disable it to avoid duplicate runs:"
  echo "  launchctl bootout gui/$(id -u)/com.pmm.k8s-security-digest"
  echo
fi

echo "macOS permissions (required if project is on Desktop):"
echo "  System Settings → Privacy & Security → Full Disk Access → enable cron (/usr/sbin/cron)"
echo
echo "Test now:"
echo "  $CRON_SCRIPT"
echo
echo "Tail logs:"
echo "  tail -f $BASE/output/logs/cron.log"
