#!/usr/bin/env python3
"""Convert PMM digest Markdown to a simple styled HTML email body (stdlib only)."""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

WRAPPER = """\
<div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;font-size:14px;line-height:1.5;color:#1a1a1a;max-width:900px;margin:0 auto;">
{body}
<p style="margin-top:24px;font-size:12px;color:#666;">Internal use — Red Hat market intelligence digest. Full source links are in the attached Markdown file.</p>
</div>
"""


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" style="color:#0066cc;">\1</a>',
        text,
    )
    return text


def convert(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]

        if line.startswith("# "):
            out.append(f'<h1 style="font-size:22px;border-bottom:1px solid #ddd;padding-bottom:8px;">{inline(line[2:])}</h1>')
            i += 1
            continue

        if line.startswith("## "):
            out.append(f'<h2 style="font-size:18px;margin-top:24px;color:#ee0000;">{inline(line[3:])}</h2>')
            i += 1
            continue

        if line.startswith("### "):
            out.append(f'<h3 style="font-size:15px;margin-top:16px;">{inline(line[4:])}</h3>')
            i += 1
            continue

        if line.startswith("> "):
            out.append(f'<blockquote style="border-left:3px solid #ccc;margin:12px 0;padding:8px 12px;color:#444;">{inline(line[2:])}</blockquote>')
            i += 1
            continue

        if line.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*[-:| ]+\|", lines[i + 1]):
            table_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table_lines]
            header, body_rows = rows[0], rows[2:] if len(rows) > 2 else []
            out.append('<table style="border-collapse:collapse;width:100%;margin:12px 0;font-size:13px;">')
            out.append("<thead><tr>")
            for cell in header:
                out.append(f'<th style="border:1px solid #ddd;padding:6px 8px;background:#f5f5f5;text-align:left;">{inline(cell)}</th>')
            out.append("</tr></thead><tbody>")
            for row in body_rows:
                out.append("<tr>")
                for cell in row:
                    out.append(f'<td style="border:1px solid #ddd;padding:6px 8px;vertical-align:top;">{inline(cell)}</td>')
                out.append("</tr>")
            out.append("</tbody></table>")
            continue

        if line.strip().startswith("- "):
            out.append('<ul style="margin:8px 0 8px 20px;">')
            while i < len(lines) and lines[i].strip().startswith("- "):
                out.append(f"<li>{inline(lines[i].strip()[2:])}</li>")
                i += 1
            out.append("</ul>")
            continue

        if line.strip() == "---":
            out.append('<hr style="border:none;border-top:1px solid #eee;margin:20px 0;">')
            i += 1
            continue

        if line.strip():
            out.append(f'<p style="margin:8px 0;">{inline(line)}</p>')
        i += 1

    return WRAPPER.format(body="\n".join(out))


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if not path or not path.is_file():
        print("Usage: md_to_email_html.py <digest.md>", file=sys.stderr)
        sys.exit(1)
    print(convert(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
