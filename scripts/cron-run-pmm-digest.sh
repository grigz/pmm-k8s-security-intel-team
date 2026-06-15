#!/usr/bin/env bash
# Cron entry point for K8s Security Market Intelligence (PMM).
# Wraps run-pmm-scheduled.sh with logging, lock file, and a minimal environment.
set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
RUNNER="$BASE/scripts/run-pmm-scheduled.sh"
LOG_DIR="$BASE/output/logs"
LOG_FILE="$LOG_DIR/cron.log"
LOCK_DIR="$LOG_DIR/cron.lock.d"

mkdir -p "$LOG_DIR"

log() {
  printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S %Z')" "$*" >>"$LOG_FILE"
}

if ! mkdir "$LOCK_DIR" 2>/dev/null; then
  log "SKIP: another PMM cron run is already in progress"
  exit 0
fi
trap 'rmdir "$LOCK_DIR" 2>/dev/null || true' EXIT

export HOME="${HOME:-$(eval echo ~"$(whoami)")}"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export TZ="${TZ:-America/Chicago}"

log "START: PMM scheduled digest (cron)"
log "USER=$(whoami) PWD=$BASE TZ=$TZ"

if [[ ! -x "$RUNNER" ]]; then
  log "ERROR: runner not executable: $RUNNER"
  exit 1
fi

if ! "$RUNNER" >>"$LOG_FILE" 2>&1; then
  rc=$?
  log "ERROR: run-pmm-scheduled.sh exited $rc"
  exit "$rc"
fi

log "DONE: PMM scheduled digest completed"
exit 0
