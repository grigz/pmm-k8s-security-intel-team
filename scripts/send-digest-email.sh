#!/usr/bin/env bash
# Send PMM digest: HTML body in email + Markdown attachment via Gmail (gws CLI).
set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
DIGESTS="$BASE/output/digests"
CONFIG="$BASE/email.config"
SCRIPT_DIR="$BASE/scripts"

TO="${PMM_DIGEST_EMAIL:-}"
SUBJECT_PREFIX="${PMM_DIGEST_SUBJECT_PREFIX:-K8s Security Market Intelligence}"

if [[ -f "$CONFIG" ]]; then
  # shellcheck disable=SC1090
  source "$CONFIG"
fi

SECRETS="$BASE/.secrets/env"
if [[ -f "$SECRETS" ]]; then
  # shellcheck disable=SC1090
  set -a
  source "$SECRETS"
  set +a
fi

EMAIL_VIA="${EMAIL_VIA:-auto}"

if [[ -z "${TO:-}" ]]; then
  echo "Error: set TO in $CONFIG or PMM_DIGEST_EMAIL env var" >&2
  exit 1
fi

if [[ $# -ge 1 ]]; then
  DIGEST="$1"
else
  DIGEST="$(ls -t "$DIGESTS"/*.md 2>/dev/null | head -1)"
fi

if [[ -z "${DIGEST:-}" || ! -f "$DIGEST" ]]; then
  echo "Error: no digest file found in $DIGESTS" >&2
  exit 1
fi

BASENAME="$(basename "$DIGEST")"
DATE="$(echo "$BASENAME" | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}' | head -1 || date +%F)"
HTML_BODY="$(python3 "$SCRIPT_DIR/md_to_email_html.py" "$DIGEST")"
HTML_FILE="$(mktemp /tmp/pmm-digest-XXXXXX.html)"
STAGING_ATTACH=""
trap 'rm -f "$HTML_FILE" "${STAGING_ATTACH:-}"' EXIT
printf '%s' "$HTML_BODY" > "$HTML_FILE"

send_via_resend() {
  if [[ -z "${RESEND_API_KEY:-}" ]]; then
    return 1
  fi
  if [[ -z "${RESEND_FROM:-}" ]]; then
    echo "Error: RESEND_FROM is required when using Resend (verified domain in Resend dashboard)." >&2
    return 1
  fi

  if python3 "$SCRIPT_DIR/send_via_resend.py" \
    "$TO" \
    "$SUBJECT_PREFIX — $DATE" \
    "$HTML_FILE" \
    "$DIGEST" \
    "$RESEND_FROM" 2>/tmp/pmm-email-resend.err; then
    EMAILS_DIR="$BASE/output/emails"
    mkdir -p "$EMAILS_DIR"
    cp "$HTML_FILE" "$EMAILS_DIR/${DATE}-digest.html"
    echo "Emailed $BASENAME (HTML body + attachment) to $TO via Resend"
    echo "HTML archive: $EMAILS_DIR/${DATE}-digest.html"
    return 0
  fi

  cat /tmp/pmm-email-resend.err >&2
  return 1
}

send_via_mailapp() {
  EMAILS_DIR="$BASE/output/emails"
  mkdir -p "$EMAILS_DIR"
  cp "$HTML_FILE" "$EMAILS_DIR/${DATE}-digest.html"

  if osascript "$SCRIPT_DIR/send-via-mail.applescript" "$TO" "$SUBJECT_PREFIX — $DATE" "$HTML_FILE" "$DIGEST" 2>/tmp/pmm-email-mail.err; then
    echo "Emailed $BASENAME to $TO via Mail.app"
    echo "HTML archive: $EMAILS_DIR/${DATE}-digest.html"
    return 0
  fi

  cat /tmp/pmm-email-mail.err >&2
  echo "Error: could not send email. HTML saved to $EMAILS_DIR/${DATE}-digest.html" >&2
  return 1
}

send_via_gws() {
  if ! command -v gws >/dev/null 2>&1; then
    echo "Error: gws CLI not found" >&2
    return 1
  fi

  # gws requires attachment paths under the current working directory.
  cd "$BASE"
  local attach_rel staging
  if [[ "$DIGEST" == "$BASE"/* ]]; then
    attach_rel="${DIGEST#"$BASE"/}"
  else
    staging="$BASE/output/emails/.send-staging-$BASENAME"
    mkdir -p "$BASE/output/emails"
    cp "$DIGEST" "$staging"
    attach_rel="output/emails/.send-staging-$BASENAME"
    STAGING_ATTACH="$staging"
  fi

  if gws gmail +send \
    --to "$TO" \
    --subject "$SUBJECT_PREFIX — $DATE" \
    --body "$(cat "$HTML_FILE")" \
    --html \
    --attach "$attach_rel" 2>/tmp/pmm-email-gws.err; then
    echo "Emailed $BASENAME (HTML body + attachment) to $TO via gws"
    return 0
  fi

  cat /tmp/pmm-email-gws.err >&2
  if grep -q 'serviceusage.serviceUsageConsumer\|itpc-gcp-' /tmp/pmm-email-gws.err 2>/dev/null; then
    echo "Note: gws blocked by GCP project permissions on your Red Hat OAuth client." >&2
    echo "      Mail.app fallback will be used, or ask IT for Service Usage Consumer on the project." >&2
  fi
  return 1
}

if [[ "$EMAIL_VIA" == "resend" ]]; then
  send_via_resend
  exit $?
fi

if [[ "$EMAIL_VIA" == "mailapp" ]]; then
  send_via_mailapp
  exit $?
fi

if [[ "$EMAIL_VIA" == "gws" ]]; then
  send_via_gws
  exit $?
fi

# auto: Resend (if configured), then gws, then Mail.app
if [[ -n "${RESEND_API_KEY:-}" ]]; then
  if send_via_resend; then
    exit 0
  fi
  echo "Resend send failed; trying next transport..." >&2
fi

if send_via_gws; then
  exit 0
fi

echo "gws send failed; trying Mail.app fallback..." >&2
send_via_mailapp
exit $?
