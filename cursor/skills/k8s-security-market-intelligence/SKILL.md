---
name: k8s-security-market-intelligence
description: >-
  Scans public forums, review sites, and industry sources for Kubernetes security
  market signals — practitioner framing, tool adoption/displacement, and competitor
  narrative — and compares them to Red Hat messaging baselines for OpenShift,
  ACS, TPA, and TAS. Use when running community-listener in PMM mode, generating
  K8s security market digests or alerts, or when the user asks for market
  intelligence on container security, supply chain, hardened images, or runtime security.
---

# K8s Security Market Intelligence

Domain skill for the `community-listener` agent **PMM mode**. Produces weekly digests and high-signal alerts for Red Hat OpenShift Security portfolio PMM work.

## Workspace paths

| Purpose | Path (relative to repo root) |
|---|---|
| Messaging baselines (source) | `Messaging-Guides/` |
| Messaging baselines (extracts) | `output/baselines/` |
| Weekly digests | `output/digests/` |
| Weekly battle cards (AE) | `output/battlecards/` |
| High-signal alerts | `output/alerts/` |

Read [messaging-guides.md](messaging-guides.md) for routing hints. At run time, read the auto-generated index at `output/baselines/index.md`. Read [reference.md](reference.md) for taxonomy, competitor watchlist, and scoring rubric.

## Trigger

Invoke when the user:
- Runs a K8s security market scan, weekly digest, or alert check
- Asks about practitioner framing, displacement, or messaging gaps for OpenShift / ACS / TPA / TAS
- Uses `community-listener` with PMM mode or K8s security scope

## Pre-run: load messaging baselines

Before writing **messaging deltas**:

1. **Index (drop-and-forget):** Scheduled runs call `scripts/index_messaging_guides.py`, which extracts every `.pdf`/`.docx` in `Messaging-Guides/` to `output/baselines/*.txt` and writes `output/baselines/index.md`. Drop a new guide in the folder — no manual index edit required.
2. Read `output/baselines/index.md` and load **canonical** extracts only (skip rows marked `reference-only`; see `Messaging-Guides/.reference-only` to tag superseded files).
3. Load only guides for products implicated by the scan (see routing in [reference.md](reference.md) and [messaging-guides.md](messaging-guides.md)).
4. **Confidentiality:** Guides are internal Red Hat. Do not paste full guide text into outputs. Paraphrase approved RH messaging in short form; quote **practitioner/market** language verbatim with attribution.

## Scan workflow

### 1. Define the window

Default: rolling past **14 days** for weekly digest (see `scan.config`); past **48 hours** for alert pass. User may override via `SCAN_DAYS` env or `scan.config`.

### 2. Scan sources

**Tier 1 — forums & community (daily weight)**
- Reddit: r/kubernetes, r/devops, r/openshift, r/devsecops
- Hacker News (search)
- Stack Overflow tags: kubernetes, openshift, devsecops, container-security

**Pre-fetch (scheduled runs):** before scanning, run:

```bash
.venv/bin/python3 scripts/index_messaging_guides.py
.venv/bin/python3 scripts/fetch_reddit_signals.py
.venv/bin/python3 scripts/fetch_linkedin_signals.py
```

Read `output/baselines/index.md` and canonical `.txt` extracts for messaging deltas.

Read `output/signals/reddit-signals.md` and `linkedin-signals.md`. Follow every thread/article link; cite in the digest. Mark appendix checkboxes for Reddit and LinkedIn.

**Reddit access notes:**
- Direct reddit.com JSON/HTML is often blocked (403) from automated clients.
- Use PullPush archive + DuckDuckGo `site:reddit.com/r/...` discovery (see fetch script).
- PullPush may lag live Reddit; DDG fills gaps with indexed threads.
- Reddit OAuth API is optional upgrade if you register a Reddit app.

**LinkedIn access notes:**
- Public **Pulse articles** (`linkedin.com/pulse/...`) are searchable and fetchable.
- Feed posts and comments require login — do not scrape; skip or note as unavailable.
- LinkedIn content skews thought leadership; weight **practitioner decision language** lower unless comments/discussion are cited from another source.
- Search queries: ACS/RHACS, OpenShift security, Wiz/NeuVector displacement, supply chain/SBOM.

**Tier 1b — LinkedIn Pulse (weekly weight)**
- Practitioner and vendor Pulse articles on K8s security, OpenShift, ACS, supply chain
- Use fetch script output + web search `site:linkedin.com/pulse` for gaps

**Tier 2 — industry (weekly weight)**
- CNCF blog, KubeCon session titles/abstracts, The New Stack, Security Week
- Vendor blogs when tied to practitioner reaction (not press-release-only)

**Tier 3 — review sites (weekly structured pass)**
- G2, Gartner Peer Insights, TrustRadius
- Search themes: ACS/RHACS, OpenShift security, NeuVector/SUSE Security, Aqua, Prisma, Wiz, Sysdig, Sigstore, supply chain signing

Use web search. Prefer primary sources (link + date + quote).

**Source linking:** every cited item must include a clickable markdown link — `[Title](https://full-url)` — with the full URL. Include a **Sources** column in all tables and an **All sources** appendix in every digest and alert (see [output-template.md](output-template.md)).

### 3. Classify each signal

Tag every item with:
- **Topic** (from taxonomy in reference.md)
- **Frame:** pain | solution | trust | org
- **Lens:** messaging | displacement | competitive | content
- **Products:** OpenShift, ACS, TPA, TAS (multi-tag allowed)
- **Confidence:** High | Medium | Low

### 4. Score and rank

When signals compete for space, rank by:
1. Messaging deltas
2. Displacement (adopt / evaluate / replace)
3. Competitive narrative
4. Content opportunities

See alert threshold in [reference.md](reference.md).

### 5. Write messaging deltas

For each High or Medium messaging signal:
- **Market says:** practitioner quote or paraphrase + source
- **RH baseline says:** short paraphrase from the relevant messaging guide section (challenges, key messages, or differentiators)
- **Delta type:** validate | gap | opportunity | threat
- **Affected products:** tag all that apply
- **Suggested PMM action:** one sentence (no draft copy unless user asks)

For TSSC topics, consult **both** TSSC PDF and Feb 2026 docx; note if draft docx diverges from PDF.

### 6. Write recommended messaging changes (PMM draft)

After §3 Messaging deltas, produce **§4 Recommended messaging changes**:

- Derive only from **High/Medium** messaging deltas in the same run.
- Every row uses a change verb: **Emphasize**, **Add**, **De-emphasize**, **Retire**, or **Reframe**.
- Priority **P1** (act this week) vs **P2** (monitor).
- Header must state: **PMM review required — draft only, not field-approved.**
- Do **not** write customer-facing copy; internal phrasing only.
- Add **Suggested field assets to update** if PMM approves (FAQ, talk track, blog, sales note).

See [reference.md](reference.md) for rubric.

### 7. Write weekly battle card (Account Executives)

Produce **§7 Weekly battle card** in the digest **and** a standalone file:

`output/battlecards/YYYY-MM-DD-weekly-battlecard.md`

**Audience:** Account Executives only — concise, conversational, deal-focused.

**Personas** — tag every discovery question and grenade:
- **ITDM** — IT decision maker (CIO, VP Infrastructure, CISO economic buyer)
- **Platform Architect** — platform/K8s architect, OpenShift owner
- **SRE Leader** — ops/SRE/platform engineering leader

**Multi-competitor:** Include a row for **each** competitor/narrative with **Medium+** evidence this week (from watchlist: Wiz/CNAPP, SUSE Security, Prisma, Aqua, Sysdig, Microsoft Defender, OSS DIY stack). Omit vendors with no in-window signal.

**Grenades** = landmine discovery questions that expose competitor gaps (see competitive-brief “Landmines to Set”):
- ≥3 grenades per weekly card
- Each must cite **Intel basis** (URL from this scan)
- Columns: Grenade | Targets | Persona | Intel basis | Listen for | RH follow-up

**Discovery questions:** 3–5 per persona (or balanced mix); qualify the deal, not product trivia.

**Talk track:** Short sentences an AE can say aloud — not polished marketing prose.

Use template in [output-template.md](output-template.md). Do not use `redhat-brand-voice` for battle card unless user asks for customer-facing copy.

## Output modes

### Weekly digest

Write to:
`output/digests/YYYY-MM-DD-weekly-digest.md`

Also write battle card to:
`output/battlecards/YYYY-MM-DD-weekly-battlecard.md`

Use the template in [output-template.md](output-template.md). Include the **one-line section definition** (blockquote) under every section heading exactly as in the template. Also summarize top items **in chat**, with markdown links to every source you mention.

Include all Medium+ confidence signals from the scan window. Deduplicate by theme. End the digest with **All sources** listing every URL used.

### Email delivery (after digest is written)

When the user has email delivery enabled (default: **yes** unless they say skip email):

1. Write the digest file first.
2. Send it with the helper script:

```bash
scripts/send-digest-email.sh output/digests/YYYY-MM-DD-weekly-digest.md
```

3. Config: `email.config` (`TO=` recipient). Override with env `PMM_DIGEST_EMAIL`.
4. Requires `gws` Gmail OAuth (`gws gmail +send`) **or Resend** (`EMAIL_VIA=resend` in email.config). Sends **HTML body** (converted from digest) plus the `.md` file as attachment via `scripts/md_to_email_html.py`.
5. Confirm in chat: “Digest emailed to …” or report the send error.

For **alerts**, email only when an alert file is created (same script, pass alert path).

**Fully scheduled runs:** use **cron or launchd + local SDK** (`scripts/run-pmm-scheduled.sh`) with Resend email. Rolling scan window: `scan.config` (`SCAN_DAYS=14`). Cursor Cloud Automations require standard Privacy Mode (blocked on Red Hat Legacy Privacy teams).

### High-signal alert

Write to:
`output/alerts/YYYY-MM-DD-<short-slug>.md`

Also post the alert **in chat** when ALL alert criteria in reference.md are met.

One alert file per theme; do not spam multiple files for the same thread.

## Quality bar

- Every signal needs a **clickable source link** (`[title](https://full-url)`) and **date**.
- Every digest and alert ends with an **All sources** table of deduplicated URLs.
- In-chat output must link sources the same way — no citation without a URL.
- High confidence messaging recommendations require **≥2 independent sources** OR a review-site trend (≥3 similar reviews in 90 days).
- Do not treat single CVE threads as displacement signals unless they include tool/decision context.
- Flag **SUSE Security / NeuVector** displacement and OpenShift migration narratives explicitly when present.
- Separate **observation** from **recommendation**.
- §4 messaging changes are **PMM drafts only** — never mark as field-approved.
- Battle card grenades must trace to a **source URL** from the current scan.
- Battle card covers **multiple competitors** when evidence exists; do not invent vendor moves.

## Related skills

- `competitive-brief` — deep dive on a single competitor move; landmine/grenade patterns
- `portfolio-seller-guidance` — AE talk track and discovery structure (adapt, do not run full 9-section workflow in digest)
- `redhat-brand-voice` — only when user requests draft customer-facing copy
- `portfolio-content-review` — review PMM-facing recommendations before external use
