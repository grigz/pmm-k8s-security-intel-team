# K8s Security Market Intelligence (PMM)

Team template for OpenShift Security portfolio PMM work: scans public forums and industry sources, compares signals to Red Hat messaging baselines, and emails a weekly digest.

Runs via **Cursor SDK** on a schedule. Pick one scheduler (don't run two):

| Method | Install |
|--------|---------|
| **cron** (recommended on Mac) | `scripts/install-cron.sh` |
| launchd | `scripts/install-launchd.sh` |
| Cursor Automation | `config/cursor-automation-prompt.md` (local runtime + Save/Enable) |

## Quick start

```bash
git clone https://github.com/grigz/pmm-k8s-security-intel-team.git
cd pmm-k8s-security-intel-team

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .secrets/env.example .secrets/env   # fill CURSOR_API_KEY, RESEND_*
chmod 600 .secrets/env

# Edit email.config — set TO= or use PMM_DIGEST_EMAIL env var
scripts/install-cursor-artifacts.sh
```

Add your internal messaging guide PDFs/DOCX to `Messaging-Guides/` (never commit them).

Manual run:

```bash
scripts/run-pmm-scheduled.sh
```

On-demand in Cursor chat:

```
Use the k8s-security-market-intelligence skill now
```

## What lives where

| Path | Purpose |
|------|---------|
| `scripts/` | Pipeline: signals, indexer, agent, email |
| `cursor/` | Skill + agent copies (install to `~/.cursor`) |
| `config/` | Scheduler templates (launchd, cron, automation prompt) |
| `Messaging-Guides/` | Internal RH PDFs/DOCX (local only — not in git) |
| `email.config` | Recipient and email transport |
| `scan.config` | Rolling scan window (`SCAN_DAYS=14`) |
| `.secrets/env` | API keys (local only — not in git) |

## Backup

- **GitHub:** code, skill, agent, config (this repo)
- **Local encrypted backup:** `scripts/backup-local.sh` — secrets + messaging guides

See [RESTORE.md](RESTORE.md) for disaster-recovery steps.

## Schedule (Mon / Wed / Fri 12:00 PM Central)

### cron (macOS)

```bash
scripts/install-cron.sh
scripts/cron-run-pmm-digest.sh   # test manually
tail -f output/logs/cron.log
```

**Desktop TCC:** macOS may block cron from `~/Desktop`. Grant **Full Disk Access** to `/usr/sbin/cron`, or clone under `~/Projects/`.

### launchd (alternative)

```bash
scripts/install-launchd.sh
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.pmm.k8s-security-digest.plist
```

If using cron, unload launchd first: `launchctl bootout gui/$(id -u)/com.pmm.k8s-security-digest`

## Dependencies

- macOS: `textutil`, launchd or cron
- Homebrew: `poppler` (`pdftotext`)
- [Cursor API key](https://cursor.com/settings)
- [Resend](https://resend.com) for headless email (optional: Mail.app via `EMAIL_VIA=mailapp`)

## Team notes

- **New teammates:** start with [TEAM.md](TEAM.md) for full onboarding, prompts, and troubleshooting.
- Messaging guides are **confidential** — keep them local; never push to this repo.
- Paths in scripts resolve from the repo root automatically — no per-user path edits required.
- See `config/cursor-automation-prompt.md` for scheduled Cursor Automation setup.
