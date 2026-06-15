# Cursor Automation prompt — K8s Security Market Intelligence

Copy into the Automations editor if prefill is empty.

## Schedule

- **Cron:** `0 12 * * 1,3,5` (Monday, Wednesday, Friday)
- **Time:** 12:00 PM **America/Chicago** (CDT/CST) — confirm timezone in the editor

## Runtime (required)

Use **Local** agent runtime (not Cloud). This job needs:

- Your cloned repo root (where you ran `git clone`)
- `.secrets/env` (`CURSOR_API_KEY`, `RESEND_*`)
- `Messaging-Guides/` and `scripts/`

## Prompt

Replace `REPO_ROOT` with the absolute path to your clone before pasting.

```
Run the scheduled PMM market intelligence pipeline.

Working directory:
REPO_ROOT

Execute:
  scripts/run-pmm-scheduled.sh

That script:
1. Fetches Reddit + LinkedIn signals
2. Indexes messaging guides to output/baselines/
3. Runs the community-listener PMM agent (Cursor SDK)
4. Writes digest + battle card
5. Emails HTML report + attachment (recipient in email.config or PMM_DIGEST_EMAIL)

If the script fails, run community-listener in PMM mode manually:
- Read ~/.cursor/skills/k8s-security-market-intelligence/SKILL.md
- Follow the full workflow (14-day rolling scan per scan.config, messaging deltas, battle card, All sources)
- Email via scripts/send-digest-email.sh

Report: exit code, digest path, email transport used (Resend/gws/Mail.app), top 3 executive signals.
Do not skip email unless send fails — include the error in your summary.
```
