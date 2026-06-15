"""Shared rolling scan window (days)."""
from __future__ import annotations

import os
import re
from pathlib import Path

DEFAULT_SCAN_DAYS = 14


def scan_days(base: Path | None = None) -> int:
    """Days to look back (rolling from today). Env SCAN_DAYS overrides scan.config."""
    env = os.environ.get("SCAN_DAYS", "").strip()
    if env.isdigit():
        return max(1, int(env))

    root = base or Path(__file__).resolve().parent.parent
    cfg = root / "scan.config"
    if cfg.is_file():
        for line in cfg.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"SCAN_DAYS\s*=\s*(\d+)", line)
            if m:
                return max(1, int(m.group(1)))

    return DEFAULT_SCAN_DAYS


def window_label(base: Path | None = None) -> str:
    days = scan_days(base)
    return f"past {days} days"
