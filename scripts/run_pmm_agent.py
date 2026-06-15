#!/usr/bin/env python3
"""Run PMM market-intelligence agent locally (for launchd / cron). Requires CURSOR_API_KEY."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(BASE / "scripts"))
from scan_window import scan_days  # noqa: E402


def build_prompt() -> str:
    days = scan_days(BASE)
    root = str(BASE)
    return f"""Run the community-listener agent in PMM mode.

Working directory (repo root):
{root}

1. Read ~/.cursor/skills/k8s-security-market-intelligence/SKILL.md and output-template.md
2. Read pre-fetched social signals (if present):
   - output/signals/reddit-signals.md
   - output/signals/linkedin-signals.md
3. Scan the rolling past **{days} days only** for K8s security market signals (forums, news, reviews, Reddit, LinkedIn Pulse). Exclude any source older than {days} days.
4. Load messaging baselines:
   - Run is preceded by `scripts/index_messaging_guides.py` (drop-and-forget: any new `.pdf`/`.docx` in `Messaging-Guides/` is auto-extracted)
   - Read `output/baselines/index.md` and the listed **canonical** `.txt` extracts (skip `reference-only`)
   - Optional routing hints: messaging-guides.md; product-specific load rules in reference.md
5. Write digest to output/digests/YYYY-MM-DD-weekly-digest.md using the full template (include the one-line definition blockquote under every section heading, as in output-template.md):
   - Scan window in header: today minus {days} days through today
   - §3 Messaging deltas
   - §4 Recommended messaging changes (PMM draft — review required, not field-approved)
   - §5 Competitive narrative, §6 Content opportunities
   - §7 Weekly battle card (multi-competitor, AE audience, personas ITDM / Platform Architect / SRE Leader, discovery + grenades with intel basis URLs)
   - Full source links + All sources appendix; mark Reddit/LinkedIn scanned
6. Write standalone battle card to output/battlecards/YYYY-MM-DD-weekly-battlecard.md (same §7 content)
7. Run: scripts/send-digest-email.sh <digest-path>

Report top 3 executive signals when done."""


def main() -> None:
    api_key = os.environ.get("CURSOR_API_KEY")
    if not api_key:
        print("CURSOR_API_KEY is required", file=sys.stderr)
        sys.exit(1)

    try:
        from cursor_sdk import Agent, AgentOptions, LocalAgentOptions
    except ImportError:
        print("Install cursor-sdk: pip install cursor-sdk (in a venv)", file=sys.stderr)
        sys.exit(1)

    result = Agent.prompt(
        build_prompt(),
        AgentOptions(
            api_key=api_key,
            model="composer-2.5",
            local=LocalAgentOptions(cwd=str(BASE)),
        ),
    )
    print(result.status)
    if result.result:
        print(result.result)

    latest = sorted(
        (BASE / "output" / "digests").glob("*.md"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if latest:
        subprocess.run([str(BASE / "scripts" / "send-digest-email.sh"), str(latest[0])], check=False)


if __name__ == "__main__":
    main()
