#!/usr/bin/env python3
"""Extract Messaging-Guides PDF/DOCX to text and write output/baselines/index.md."""
from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
GUIDES_DIR = BASE / "Messaging-Guides"
OUT_DIR = BASE / "output" / "baselines"
REF_ONLY_FILE = GUIDES_DIR / ".reference-only"
INDEX_PATH = OUT_DIR / "index.md"

SUPPORTED = {".pdf", ".docx"}


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")[:120] or "guide"


def load_reference_only() -> set[str]:
    names: set[str] = set()
    if REF_ONLY_FILE.is_file():
        for line in REF_ONLY_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                names.add(line)
    return names


def extract_pdf(src: Path, dest: Path) -> None:
    proc = subprocess.run(
        ["pdftotext", str(src), str(dest)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"pdftotext failed for {src.name}")


def extract_docx(src: Path, dest: Path) -> None:
    proc = subprocess.run(
        ["textutil", "-convert", "txt", "-stdout", str(src)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"textutil failed for {src.name}")
    dest.write_text(proc.stdout, encoding="utf-8")


def extract_guide(src: Path, dest: Path) -> None:
    suffix = src.suffix.lower()
    if suffix == ".pdf":
        extract_pdf(src, dest)
    elif suffix == ".docx":
        extract_docx(src, dest)
    else:
        raise ValueError(f"unsupported type: {suffix}")


def guess_products(filename: str) -> str:
    lower = filename.lower()
    tags: list[str] = []
    if "advanced cluster security" in lower or "acs" in lower or "rhacs" in lower:
        tags.append("ACS")
    if "openshift" in lower:
        tags.append("OpenShift")
    if "trusted artifact signer" in lower or " tas" in lower or filename.lower().startswith("tas"):
        tags.append("TAS")
    if "supply chain" in lower or "tssc" in lower:
        tags.append("TSSC")
    if "profile analyzer" in lower or " tpa" in lower:
        tags.append("TPA")
    return ", ".join(tags) if tags else "—"


def main() -> int:
    if not GUIDES_DIR.is_dir():
        print(f"Error: missing {GUIDES_DIR}", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ref_only = load_reference_only()

    entries: list[dict[str, str]] = []
    errors: list[str] = []

    for src in sorted(GUIDES_DIR.iterdir()):
        if not src.is_file() or src.name.startswith("."):
            continue
        if src.suffix.lower() not in SUPPORTED:
            continue

        dest = OUT_DIR / f"{slugify(src.stem)}.txt"
        src_mtime = src.stat().st_mtime
        needs_extract = not dest.exists() or src_mtime > dest.stat().st_mtime

        if needs_extract:
            try:
                extract_guide(src, dest)
                action = "extracted"
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{src.name}: {exc}")
                action = "failed"
        else:
            action = "cached"

        status = "reference-only" if src.name in ref_only else "canonical"
        entries.append(
            {
                "source": src.name,
                "extract": str(dest.relative_to(BASE)),
                "status": status,
                "products": guess_products(src.name),
                "action": action,
                "updated": datetime.fromtimestamp(
                    src_mtime, tz=timezone.utc
                ).strftime("%Y-%m-%d %H:%M UTC"),
            }
        )

    lines = [
        "# Messaging guide baseline index (auto-generated)",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"Source folder: `{GUIDES_DIR}`",
        "",
        "Drop new `.pdf` or `.docx` files into `Messaging-Guides/` — they are extracted on the next run.",
        "Mark reference-only files (one filename per line) in `Messaging-Guides/.reference-only`.",
        "",
        "| Source file | Extracted text | Status | Products (guess) | Updated |",
        "|---|---|---|---|---|",
    ]

    canonical_paths: list[str] = []
    for e in entries:
        lines.append(
            f"| `{e['source']}` | `{e['extract']}` | {e['status']} | {e['products']} | {e['updated']} |"
        )
        if e["status"] == "canonical" and e["action"] != "failed":
            canonical_paths.append(e["extract"])

    lines.extend(
        [
            "",
            "## Agent instructions",
            "",
            "Before writing §3 Messaging deltas or §4 Recommended messaging changes:",
            "",
            "1. Read **every canonical** extracted file listed below (skip `reference-only`).",
            "2. For each scan signal, load only guides whose products match (see skill routing).",
            "3. List guides actually read in the digest header (`Baselines loaded:`).",
            "",
            "### Canonical extracts (read these)",
            "",
        ]
    )

    if canonical_paths:
        lines.extend(f"- `{p}`" for p in canonical_paths)
    else:
        lines.append("_No canonical extracts available._")

    if errors:
        lines.extend(["", "## Extraction errors", ""])
        lines.extend(f"- {err}" for err in errors)

    INDEX_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok = sum(1 for e in entries if e["action"] != "failed")
    print(f"Messaging guides: {ok}/{len(entries)} indexed → {INDEX_PATH.relative_to(BASE)}")
    for err in errors:
        print(f"Warning: {err}", file=sys.stderr)
    return 1 if errors and ok == 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
