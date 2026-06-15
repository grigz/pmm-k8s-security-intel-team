#!/usr/bin/env python3
"""Fetch recent Reddit posts from K8s security subreddits (PullPush archive API)."""
from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ddg_search import MAX_RETRIES, RETRY_BACKOFF, circuit_is_open, pause_between_queries, search_text_with_retry
from scan_window import scan_days

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "signals"
SUBREDDITS = ("kubernetes", "devsecops", "openshift", "devops", "cybersecurity")
KEYWORDS = re.compile(
    r"\b(security|secops|devsecops|openshift|kubernetes|k8s|acs|rha?cs|"
    r"neuvector|wiz|aqua|sysdig|prisma|trivy|falco|kyverno|cosign|sbom|"
    r"supply.?chain|cve|vuln|runtime|admission|scc|compliance)\b",
    re.I,
)
REDDIT_URL = re.compile(r"https?://(?:[\w-]+\.)?reddit\.com/r/\w+/comments/[a-z0-9]+", re.I)

DDG_QUERIES = [
    "site:reddit.com/r/kubernetes security OR openshift OR ACS",
    "site:reddit.com/r/devsecops kubernetes security",
    "site:reddit.com/r/openshift security",
    "site:reddit.com/r/devops kubernetes Wiz OR NeuVector OR Falco",
]

DEFAULT_DAYS = scan_days(BASE)


def _parse_reddit_item(item: dict) -> dict | None:
    url = item.get("href") or item.get("link") or ""
    m = REDDIT_URL.search(url)
    if not m:
        return None
    clean = m.group(0).split("?")[0]
    return {
        "subreddit": _sub_from_url(clean),
        "title": (item.get("title") or "").strip(),
        "url": clean,
        "created": "unknown",
        "score": 0,
        "num_comments": 0,
        "selftext": (item.get("body") or item.get("snippet") or "")[:500],
        "source": "ddg",
    }


def search_reddit_ddg(query: str, max_results: int = 10) -> list[dict]:
    return search_text_with_retry(
        query,
        max_results=max_results,
        parse_item=_parse_reddit_item,
        label="reddit-ddg",
    )


def _sub_from_url(url: str) -> str:
    m = re.search(r"/r/(\w+)/", url)
    return m.group(1) if m else "unknown"


def pullpush_subreddit(subreddit: str, size: int = 25) -> list[dict]:
    url = (
        "https://api.pullpush.io/reddit/search/submission/"
        f"?subreddit={subreddit}&size={size}&sort=desc&sort_type=created_utc"
    )
    last_err = ""
    for attempt in range(MAX_RETRIES):
        proc = subprocess.run(
            ["curl", "-sS", "--max-time", "30", "-A", "competitive-intel/1.0", url],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            try:
                return json.loads(proc.stdout).get("data", [])
            except json.JSONDecodeError:
                last_err = "invalid JSON"
                break
        last_err = proc.stderr.strip() or f"curl exit {proc.returncode}"
        if attempt < MAX_RETRIES - 1:
            wait = RETRY_BACKOFF[attempt] + random.uniform(0, 1)
            print(
                f"Warning: PullPush r/{subreddit} failed (attempt {attempt + 1}/{MAX_RETRIES}), "
                f"retry in {wait:.1f}s",
                file=sys.stderr,
            )
            time.sleep(wait)

    print(f"Warning: PullPush failed for r/{subreddit}: {last_err}", file=sys.stderr)
    return []


def relevant(post: dict, cutoff: float) -> bool:
    if post.get("created_utc", 0) < cutoff:
        return False
    text = f"{post.get('title', '')} {post.get('selftext', '')}"
    return bool(KEYWORDS.search(text))


def main() -> int:
    days = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DAYS
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).timestamp()

    hits: list[dict] = []

    for sub in SUBREDDITS:
        for post in pullpush_subreddit(sub):
            if not relevant(post, cutoff):
                continue
            hits.append(
                {
                    "subreddit": sub,
                    "title": post.get("title", "").strip(),
                    "url": f"https://www.reddit.com{post.get('permalink', '')}",
                    "created": datetime.fromtimestamp(
                        post["created_utc"], tz=timezone.utc
                    ).strftime("%Y-%m-%d"),
                    "score": post.get("score", 0),
                    "num_comments": post.get("num_comments", 0),
                    "selftext": (post.get("selftext") or "")[:500],
                    "source": "pullpush",
                }
            )

    seen = {h["url"] for h in hits}
    deduped = list(hits)
    for query in DDG_QUERIES:
        rows = search_reddit_ddg(query)
        for row in rows:
            if row["url"] in seen:
                continue
            seen.add(row["url"])
            deduped.append(row)
        pause_between_queries()

    deduped.sort(key=lambda h: (h.get("created", ""), h.get("score", 0)), reverse=True)

    OUT.mkdir(parents=True, exist_ok=True)
    out_json = OUT / "reddit-signals.json"
    out_md = OUT / "reddit-signals.md"
    out_json.write_text(json.dumps(deduped, indent=2), encoding="utf-8")

    pullpush_count = sum(1 for h in deduped if h.get("source") == "pullpush")
    ddg_count = sum(1 for h in deduped if h.get("source") == "ddg")

    lines = [
        f"# Reddit signals (last {days} days)",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"Posts matched: {len(deduped)} (PullPush: {pullpush_count}, DDG: {ddg_count})",
        "",
    ]
    if circuit_is_open() and ddg_count == 0:
        lines.append(
            "_DDG discovery skipped (network/DNS unavailable — circuit breaker). PullPush results only if any._"
        )
        lines.append("")
    if not deduped:
        lines.append(
            "_No keyword-matched posts in window. Subreddits scanned: "
            + ", ".join(f"r/{s}" for s in SUBREDDITS)
            + "_"
        )
    else:
        lines.append("| Date | Subreddit | Source | Score | Title | Link |")
        lines.append("|---|---|---|---:|---|---|")
        for h in deduped[:40]:
            title = h["title"].replace("|", "\\|")[:100]
            lines.append(
                f"| {h['created']} | r/{h['subreddit']} | {h.get('source', '?')} | {h['score']} | "
                f"{title} | [thread]({h['url']}) |"
            )
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Reddit: {len(deduped)} signals (pullpush={pullpush_count}, ddg={ddg_count}) → {out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
