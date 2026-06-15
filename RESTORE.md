# Restore PMM K8s Security Market Intelligence

## 1. Clone

```bash
mkdir -p ~/Projects
cd ~/Projects
git clone https://github.com/grigz/pmm-k8s-security-intel-team.git
cd pmm-k8s-security-intel-team
```

Scripts resolve paths from the repo root — no manual `BASE` edits required.

## 2. Python environment

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## 3. Cursor skill + agent

```bash
scripts/install-cursor-artifacts.sh
```

## 4. Secrets

Restore from your password manager or local backup tarball:

```bash
mkdir -p .secrets
cp /path/to/restored/env .secrets/env
chmod 600 .secrets/env
```

Required variables (see `.secrets/env.example`):

| Variable | Source |
|---|---|
| `CURSOR_API_KEY` | [cursor.com/settings](https://cursor.com/settings) |
| `RESEND_API_KEY` | [resend.com](https://resend.com) |
| `RESEND_FROM` | Verified domain in Resend |

## 5. Messaging guides

Restore PDF/DOCX into `Messaging-Guides/` from your local backup:

```bash
# Example from backup tarball
tar -xzf ~/backups/pmm-k8s-intel-local-YYYY-MM-DD.tar.gz -C /tmp/pmm-restore
cp /tmp/pmm-restore/Messaging-Guides/* Messaging-Guides/
```

Re-index:

```bash
.venv/bin/python3 scripts/index_messaging_guides.py
```

## 6. Email recipient

Edit `email.config`:

```bash
TO="you@example.com"
```

Or set `PMM_DIGEST_EMAIL` in the environment.

## 7. Schedule

**cron (recommended):**

```bash
scripts/install-cron.sh
```

**launchd:**

```bash
scripts/install-launchd.sh
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.pmm.k8s-security-digest.plist
```

## 8. Verify

```bash
scripts/run-pmm-scheduled.sh
```

Check `output/digests/` for a new markdown file.

## Backup cadence

| What | When | How |
|---|---|---|
| Code + skill | After changes | `git pull` / contribute via PR |
| Secrets + messaging guides | Monthly or after guide updates | `scripts/backup-local.sh` → encrypted storage |
| API keys | If rotated | Password manager |
