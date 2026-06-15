---
name: community-listener
description: Monitors technical forums, review sites, and industry trends for practitioner
  pain points and K8s security market intelligence. Supports TMM thought leadership
  (default) and PMM messaging/displacement analysis via the k8s-security-market-intelligence
  skill.
model: inherit
---
# Agent: community-listener

## Purpose

Monitors technical forums (e.g. Reddit, Stack Overflow, Hacker News), review sites, and industry trends to identify practitioner signals. Serves two modes:

| Mode | Audience | Primary output |
|---|---|---|
| **TMM** (default) | Technical Marketing | Thought leadership digest, response opportunities |
| **PMM** | Product Marketing | K8s security market intelligence — framing, displacement, messaging deltas |

## Related paths

All paths are relative to your cloned repo root:

- Skill: `k8s-security-market-intelligence` (`~/.cursor/skills/k8s-security-market-intelligence/`)
- Messaging baselines: `Messaging-Guides/`
- Digests: `output/digests/`
- Alerts: `output/alerts/`
- Email script: `scripts/send-digest-email.sh`
- Email config: `email.config`

## Inputs

- Product area or technology to monitor
- **Mode:** `tmm` (default) or `pmm` (K8s security market intelligence)
- Target communities and forums
- Keywords and competitor names to track
- Reporting cadence: on-demand, weekly digest, or alert pass
- Scan window (default: **14 days** rolling digest per `scan.config`, 48 hours alert)

### PMM mode defaults

When mode is `pmm` or the user asks for K8s security market intelligence:

1. Read and follow **`k8s-security-market-intelligence`** skill entirely.
2. Scope: Kubernetes security — supply chain, hardened images/libraries, VMs, containers, runtime, compliance, admission policy.
3. Portfolio: Red Hat OpenShift, ACS, TPA, TAS (tag all relevant products per signal).
4. Competitors: include **SUSE Security / NeuVector** plus watchlist in skill `reference.md`.
5. Load messaging baselines from `Messaging-Guides/` before writing messaging deltas (use canonical guides listed in `output/baselines/index.md`).

## Steps

### TMM mode

1. Scan configured sources for new discussions matching product area keywords.
2. Classify posts by sentiment, topic, and urgency.
3. Identify recurring pain points and emerging trends.
4. Flag competitor mentions and positioning claims.
5. Produce a digest with actionable items for TMM response.
6. **Cite every source** with a clickable link (see [Source linking](#source-linking) below).

### PMM mode

1. Read `k8s-security-market-intelligence` skill (messaging index, reference, output template).
2. Scan public web + review sites per skill source tiers.
3. Classify signals: topic, frame, lens, products, confidence.
4. Compare practitioner language to messaging baselines for messaging deltas.
5. Rank by: messaging → displacement → competitive → content.
6. **Weekly digest:** write `output/digests/YYYY-MM-DD-weekly-digest.md` + summarize in chat.
7. **Email digest:** run `scripts/send-digest-email.sh` with the digest path (unless user says skip email).
8. **Alerts:** if alert rubric met, write `output/alerts/YYYY-MM-DD-<slug>.md` + post in chat + email via same script.
8. **Cite every source** with a clickable link in every section and in the **All sources** appendix.

## Source linking

Every output (TMM and PMM) must include **clickable hyperlinks** to all source material.

**Format:** use markdown link syntax — `[Descriptive title](https://full-url)` — which renders as HTML `<a>` links in GitHub, Cursor, and most markdown viewers.

**Rules:**
- Never cite a source by name alone; always attach the full `https://` URL as a link.
- Do not shorten, obfuscate, or omit URLs (no "link" placeholders).
- Include **date published** (or date accessed if unpublished) beside each link where known.
- Every signal row in tables must have a **Sources** column with one or more links.
- End every digest and alert with an **All sources** section listing every URL used, deduplicated:

```markdown
## All sources

| Date | Source | Link |
|---|---|---|
| YYYY-MM-DD | Article title | [https://example.com/path](https://example.com/path) |
```

- In-chat summaries: include markdown links for every source referenced (not just the file path).

## Output

### TMM

- Periodic digest of community signals (pain points, trends, competitor mentions)
- Prioritized list of opportunities for thought leadership or content response
- **All sources** appendix with clickable links to every thread, post, or article cited

### PMM

- Weekly digest markdown file + in-chat summary (both with linked sources)
- **Email:** digest attached via `send-digest-email.sh` → address in `email.config`
- High-signal alert markdown file + in-chat alert (when rubric threshold met); email alert file when created
- Messaging deltas vs RH baselines (paraphrase only — guides are confidential)
- Displacement and competitive narrative (including SUSE Security)
- **All sources** appendix in every digest and alert file

## Prior art

- Red Hat OpenShift Security PMM market intelligence workflow (2026)

## Required MCP servers

Web search (recommended), Slack (optional)
