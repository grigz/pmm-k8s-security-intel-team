#!/usr/bin/env python3
"""Discover recent LinkedIn Pulse articles on K8s security via DuckDuckGo search."""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from ddg_search import circuit_is_open, pause_between_queries, search_text_with_retry
from scan_window import scan_days

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "signals"

QUERIES = [
    "kubernetes security site:linkedin.com/pulse",
    "OpenShift security site:linkedin.com/pulse",
    '"Advanced Cluster Security" OR RHACS site:linkedin.com/pulse',
    "Wiz OR NeuVector container security site:linkedin.com/pulse",
    "kubernetes supply chain SBOM site:linkedin.com/pulse",
]

PULSE = re.compile(r"https?://(?:[\w-]+\.)?linkedin\.com/pulse/[a-zA-Z0-9_-]+", re.I)


def _parse_pulse_item(item: dict) -> dict | None:
    url = item.get("href") or item.get("link") or ""
    m = PULSE.search(url)
    if not m:
        return None
    clean = m.group(0).split("?")[0]
    return {
        "title": (item.get("title") or "").strip(),
        "url": clean,
        "snippet": (item.get("body") or item.get("snippet") or "").strip()[:400],
    }


def search_ddg(query: str, max_results: int = 8) -> list[dict]:
    rows = search_text_with_retry(
        query,
        max_results=max_results,
        parse_item=_parse_pulse_item,
        label="linkedin-ddg",
    )
    for row in rows:
        row["query"] = query
    return rows


def main() -> int:
    days = scan_days(BASE)
    hits: list[dict] = []
    seen: set[str] = set()

    for query in QUERIES:
        rows = search_ddg(query)
        for row in rows:
            host = urlparse(row["url"]).netloc
            if "linkedin.com" not in host:
                continue
            if row["url"] in seen:
                continue
            seen.add(row["url"])
            hits.append(row)
        pause_between_queries()

    OUT.mkdir(parents=True, exist_ok=True)
    out_json = OUT / "linkedin-signals.json"
    out_md = OUT / "linkedin-signals.md"
    out_json.write_text(json.dumps(hits, indent=2), encoding="utf-8")

    lines = [
        "# LinkedIn Pulse signals",
        "",
        f"Scan window: rolling last **{days} days** (agent must exclude older articles when citing)",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"Articles matched: {len(hits)}",
        "",
        "_Note: LinkedIn feed posts require login; this scan covers public Pulse articles only._",
        "",
    ]
    if circuit_is_open() and not hits:
        lines.append("_DDG skipped (network/DNS unavailable — circuit breaker)._")
        lines.append("")
    if not hits:
        lines.append("_No Pulse articles found. Re-run or broaden queries in fetch_linkedin_signals.py._")
    else:
        lines.append("| Title | Snippet | Link |")
        lines.append("|---|---|---|")
        for h in hits[:30]:
            title = h["title"].replace("|", "\\|")[:90]
            snippet = h["snippet"].replace("|", "\\|").replace("\n", " ")[:120]
            lines.append(f"| {title} | {snippet} | [article]({h['url']}) |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"LinkedIn: {len(hits)} Pulse articles → {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
