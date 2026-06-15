#!/usr/bin/env python3
"""Send digest email via Resend API (HTML body + Markdown attachment)."""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 6:
        print(
            "Usage: send_via_resend.py <to> <subject> <html_file> <digest_md> <from>",
            file=sys.stderr,
        )
        return 2

    to_addr, subject, html_path, digest_path, from_addr = sys.argv[1:6]
    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if not api_key:
        print("RESEND_API_KEY is required", file=sys.stderr)
        return 1

    html = Path(html_path).read_text(encoding="utf-8")
    digest = Path(digest_path)
    attachment_b64 = base64.b64encode(digest.read_bytes()).decode("ascii")

    payload = json.dumps(
        {
            "from": from_addr,
            "to": [to_addr],
            "subject": subject,
            "html": html,
            "attachments": [
                {
                    "filename": digest.name,
                    "content": attachment_b64,
                    "content_type": "text/markdown",
                }
            ],
        }
    )

    # curl avoids Cloudflare 1010 blocks that urllib hits from some networks.
    proc = subprocess.run(
        [
            "curl",
            "-sS",
            "-w",
            "\nHTTP_CODE:%{http_code}",
            "-X",
            "POST",
            "https://api.resend.com/emails",
            "-H",
            f"Authorization: Bearer {api_key}",
            "-H",
            "Content-Type: application/json",
            "-d",
            payload,
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    output = proc.stdout
    if proc.returncode != 0:
        print(proc.stderr or output, file=sys.stderr)
        return 1

    body, _, trailer = output.rpartition("\nHTTP_CODE:")
    http_code = trailer.strip() if trailer else ""

    if http_code != "200":
        print(f"Resend API error ({http_code}): {body}", file=sys.stderr)
        return 1

    try:
        result = json.loads(body)
    except json.JSONDecodeError:
        print(f"Resend returned unexpected body: {body}", file=sys.stderr)
        return 1

    email_id = result.get("id", "unknown")
    print(f"Resend email queued: {email_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
