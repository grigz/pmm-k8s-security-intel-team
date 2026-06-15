# Team onboarding — K8s Security Market Intelligence

Guide for OpenShift Security PMM teammates setting up the market intelligence agent from this repo.

**Repo:** https://github.com/grigz/pmm-k8s-security-intel-team

---

## What this does

The agent monitors public forums, review sites, and industry sources for Kubernetes security market signals. It compares practitioner language to **your local** Red Hat messaging baselines and produces:

| Output | Location |
|---|---|
| Weekly digest | `output/digests/YYYY-MM-DD-weekly-digest.md` |
| AE battle card | `output/battlecards/YYYY-MM-DD-weekly-battlecard.md` |
| High-signal alerts | `output/alerts/` (when threshold met) |
| Email report | HTML body + markdown attachment |

**Agent:** `community-listener` in **PMM mode**  
**Skill:** `k8s-security-market-intelligence`

---

## Prerequisites

- macOS (recommended for scheduled runs)
- [Cursor IDE](https://cursor.com) with agent/skills support
- [Cursor API key](https://cursor.com/settings) (for scheduled SDK runs)
- [Resend](https://resend.com) account (recommended for headless email) **or** Mail.app / Gmail via `gws`
- Homebrew: `brew install poppler` (`pdftotext` for PDF messaging guides)
- Internal messaging guide PDFs/DOCX from your PMM share (see below)

---

## Setup (first time)

### 1. Clone and install dependencies

```bash
git clone https://github.com/grigz/pmm-k8s-security-intel-team.git
cd pmm-k8s-security-intel-team

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Clone under `~/Projects/` if possible — macOS may block cron from `~/Desktop` without extra permissions.

### 2. Secrets

```bash
cp .secrets/env.example .secrets/env
chmod 600 .secrets/env
```

Edit `.secrets/env`:

| Variable | Purpose |
|---|---|
| `CURSOR_API_KEY` | Cursor SDK scheduled runs |
| `RESEND_API_KEY` | Headless email (if using Resend) |
| `RESEND_FROM` | Verified sender domain in Resend |

### 3. Email recipient

Edit `email.config`:

```bash
TO="you@example.com"
```

Or export `PMM_DIGEST_EMAIL` in your shell / launchd / cron environment.

### 4. Messaging guides (local only)

Copy internal OpenShift Security messaging PDFs/DOCX into `Messaging-Guides/`.

**Never commit these files.** They are gitignored. The indexer extracts text to `output/baselines/` at run time.

To mark a superseded guide, add its filename to `Messaging-Guides/.reference-only` (one per line).

### 5. Install Cursor skill + agent

```bash
scripts/install-cursor-artifacts.sh
```

This copies the skill to `~/.cursor/skills/k8s-security-market-intelligence/` and the agent to `~/.cursor/agents/community-listener.md`.

Re-run after `git pull` if skill or agent files change.

### 6. Verify with a manual run

```bash
scripts/run-pmm-scheduled.sh
```

Check `output/digests/` for a new file. Fix any errors before scheduling.

---

## Running on demand (Cursor chat)

Paste one of these into Cursor chat:

**Full weekly digest (simplest):**

```
Use the k8s-security-market-intelligence skill now
```

**Explicit PMM mode:**

```
Run community-listener in PMM mode. Follow the k8s-security-market-intelligence skill for a full 14-day rolling scan. Write the weekly digest and battle card, then email via send-digest-email.sh unless I say skip email.
```

**Scoped scan:**

```
Use k8s-security-market-intelligence for the past 14 days. Focus on [ACS / OpenShift / supply chain / SUSE Security displacement]. Compare to messaging baselines and write messaging deltas only for High/Medium confidence signals.
```

**Skip email:**

```
Use the k8s-security-market-intelligence skill now — skip email
```

---

## Scheduling (pick one)

Do not run **cron**, **launchd**, and **Cursor Automation** for the same pipeline at the same time.

### Option A — cron (recommended on Mac)

```bash
scripts/install-cron.sh          # Mon/Wed/Fri 12:00 PM Central
scripts/cron-run-pmm-digest.sh   # test
tail -f output/logs/cron.log
```

If the repo is on Desktop, grant **Full Disk Access** to `/usr/sbin/cron` in System Settings → Privacy & Security.

### Option B — launchd

```bash
scripts/install-launchd.sh
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.pmm.k8s-security-digest.plist
```

Logs: `output/logs/launchd.out.log`, `launchd.err.log`

### Option C — Cursor Automation

See `config/cursor-automation-prompt.md`. Use **Local** runtime (not Cloud). Replace `REPO_ROOT` in the prompt with your clone path.

---

## What each run does

`scripts/run-pmm-scheduled.sh`:

1. Fetches Reddit + LinkedIn Pulse signals → `output/signals/`
2. Indexes messaging guides → `output/baselines/`
3. Runs PMM agent via Cursor SDK → digest + battle card
4. Emails report via `scripts/send-digest-email.sh`

Default scan window: **14 days** (`scan.config`, `SCAN_DAYS=14`).

---

## Confidentiality rules

- Messaging guides are **internal Red Hat** — local only, never push to GitHub
- Digests **paraphrase** approved RH messaging; do not paste full guide text into outputs or shared docs
- Quote **practitioner/market** language verbatim with source links
- §4 recommended messaging changes in digests are **PMM drafts** — not field-approved
- Do not commit `.secrets/env` or generated `output/` files

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `CURSOR_API_KEY not set` | Fill `.secrets/env`, ensure cron/launchd sources it (scheduled script loads it automatically) |
| Cron never runs / empty logs | Full Disk Access for `/usr/sbin/cron`; or move repo off Desktop |
| Reddit/LinkedIn sparse | Normal — fetchers use public archives; agent supplements with web search |
| Email fails | Check `RESEND_API_KEY`, `RESEND_FROM`, verified domain; or set `EMAIL_VIA=mailapp` in `email.config` |
| Skill not found | Re-run `scripts/install-cursor-artifacts.sh` |
| No messaging deltas | Ensure PDFs/DOCX are in `Messaging-Guides/` and run `scripts/index_messaging_guides.py` |

---

## Keeping up to date

```bash
git pull
scripts/install-cursor-artifacts.sh   # if skill/agent changed
```

Back up secrets + messaging guides locally:

```bash
scripts/backup-local.sh
```

See [RESTORE.md](RESTORE.md) for full disaster recovery.

---

## Key files reference

| File | Purpose |
|---|---|
| `cursor/skills/.../SKILL.md` | Full scan workflow and output rules |
| `cursor/skills/.../output-template.md` | Digest + battle card structure |
| `cursor/skills/.../reference.md` | Taxonomy, competitors, scoring rubric |
| `cursor/agents/community-listener.md` | Agent definition (TMM + PMM modes) |
| `email.config` | Recipient and email transport |
| `scan.config` | Rolling scan window |

---

## Questions

Open a GitHub issue on this repo for setup problems or template improvements. For messaging guide access or PMM process questions, contact your OpenShift Security PMM lead.
