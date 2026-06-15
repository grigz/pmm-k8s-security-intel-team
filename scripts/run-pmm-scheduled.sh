#!/usr/bin/env bash
# Scheduled entry point: run PMM scan via Cursor agent, then email digest.
# Used by Cursor Automation and optional local launchd job.
set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
SECRETS="$BASE/.secrets/env"
VENV_PYTHON="$BASE/.venv/bin/python3"
LOG_DIR="$BASE/output/logs"

mkdir -p "$LOG_DIR"

if [[ -f "$SECRETS" ]]; then
  # shellcheck disable=SC1090
  set -a
  source "$SECRETS"
  set +a
fi

cd "$BASE"

SCAN_CONFIG="$BASE/scan.config"
if [[ -f "$SCAN_CONFIG" ]]; then
  # shellcheck disable=SC1091
  source "$SCAN_CONFIG"
fi
SCAN_DAYS="${SCAN_DAYS:-14}"

if [[ -z "${CURSOR_API_KEY:-}" ]]; then
  echo "Error: CURSOR_API_KEY not set. Add it to $SECRETS or export it." >&2
  exit 1
fi

if [[ ! -x "$VENV_PYTHON" ]]; then
  echo "Error: venv missing at $BASE/.venv — run: python3 -m venv .venv && .venv/bin/pip install cursor-sdk ddgs" >&2
  exit 1
fi

echo "Fetching Reddit and LinkedIn signals (rolling ${SCAN_DAYS}-day window)..."
export SCAN_DAYS
"$VENV_PYTHON" "$BASE/scripts/fetch_reddit_signals.py" || true
"$VENV_PYTHON" "$BASE/scripts/fetch_linkedin_signals.py" || true

echo "Indexing messaging guides..."
"$VENV_PYTHON" "$BASE/scripts/index_messaging_guides.py" || true

exec "$VENV_PYTHON" "$BASE/scripts/run_pmm_agent.py"
