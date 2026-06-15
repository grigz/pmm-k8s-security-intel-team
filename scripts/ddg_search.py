"""Resilient DuckDuckGo text search with retries (shared by signal fetchers)."""
from __future__ import annotations

import random
import sys
import time
from typing import Callable, TypeVar

T = TypeVar("T")

DEFAULT_TIMEOUT = 25
MAX_RETRIES = 3
RETRY_BACKOFF = (2.0, 4.0, 8.0)
CIRCUIT_THRESHOLD = 2

_ddg_circuit_open = False
_network_fail_streak = 0


def _is_hard_network_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "dns error" in msg or "client error (connect)" in msg or "connection refused" in msg


def reset_circuit_breaker() -> None:
    """Reset circuit breaker (for tests)."""
    global _ddg_circuit_open, _network_fail_streak
    _ddg_circuit_open = False
    _network_fail_streak = 0


def search_text_with_retry(
    query: str,
    *,
    max_results: int = 10,
    timeout: int = DEFAULT_TIMEOUT,
    parse_item: Callable[[dict], T | None],
    label: str = "ddg",
) -> list[T]:
    """Run ddgs.text() with retries; return parsed items (skip None from parse_item)."""
    global _ddg_circuit_open, _network_fail_streak

    if _ddg_circuit_open:
        return []

    try:
        from ddgs import DDGS
        from ddgs.exceptions import DDGSException, TimeoutException
    except ImportError:
        print("Install ddgs in .venv: .venv/bin/pip install ddgs", file=sys.stderr)
        return []

    last_err: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            results: list[T] = []
            with DDGS(timeout=timeout) as ddgs:
                for item in ddgs.text(query, max_results=max_results):
                    parsed = parse_item(item)
                    if parsed is not None:
                        results.append(parsed)
            _network_fail_streak = 0
            return results
        except (TimeoutException, DDGSException, OSError) as exc:
            last_err = exc
            if _is_hard_network_error(exc):
                _network_fail_streak += 1
                if _network_fail_streak >= CIRCUIT_THRESHOLD:
                    _ddg_circuit_open = True
                    print(
                        "Warning: DDG circuit breaker open (network/DNS unavailable); "
                        "skipping remaining DDG queries this run.",
                        file=sys.stderr,
                    )
                    return []

            if attempt < MAX_RETRIES - 1:
                wait = RETRY_BACKOFF[attempt] + random.uniform(0, 1.5)
                print(
                    f"Warning: {label} query failed (attempt {attempt + 1}/{MAX_RETRIES}): {exc}",
                    file=sys.stderr,
                )
                print(f"  Retrying in {wait:.1f}s: {query[:80]}...", file=sys.stderr)
                time.sleep(wait)
            else:
                print(
                    f"Warning: {label} query gave up after {MAX_RETRIES} attempts: {query[:80]}...",
                    file=sys.stderr,
                )

    if last_err:
        print(f"  Last error: {last_err}", file=sys.stderr)
    return []


def pause_between_queries() -> None:
    """Small jitter between queries to reduce rate-limit/timeouts."""
    if _ddg_circuit_open:
        return
    time.sleep(random.uniform(0.8, 2.0))


def circuit_is_open() -> bool:
    return _ddg_circuit_open
