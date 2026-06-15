# Messaging guide index

Internal Red Hat baselines for messaging delta analysis. **Do not reproduce full text in digests or alerts.**

## Drop-and-forget workflow

1. Drop any `.pdf` or `.docx` into:

   `Messaging-Guides/` (repo root)

2. On the next scheduled (or manual) run, `scripts/index_messaging_guides.py` auto-extracts text to:

   `output/baselines/*.txt`

3. The agent reads **`output/baselines/index.md`** — not this file — for the current canonical list.

4. To mark a file as superseded (extract for context but do not use as baseline), add its **exact filename** to:

   `Messaging-Guides/.reference-only` (one per line)

**Replace an existing guide:** overwrite the same filename — the indexer re-extracts when the source is newer.

**Add a new guide:** drop the file with any name — it appears in the index automatically.

## Routing hints (which guides to load per signal)

| Signal theme | Load extracts tagged (in index) |
|---|---|
| Runtime, policies, vuln mgmt, compliance in cluster | ACS |
| Platform security, SCCs, unified control plane, hybrid | OpenShift |
| Signing, attestations, artifact integrity | TAS + TSSC |
| SBOM, dependencies, profiles, golden paths, shift-left supply chain | TSSC (+ TPA if present) |
| Cross-portfolio supply chain | TSSC; cross-check ACS/OpenShift extracts for overlap |

Product tags in `index.md` are filename guesses — use judgment when a guide spans multiple products.

## Reference-only files

Add superseded filenames to `Messaging-Guides/.reference-only` (one per line). They are extracted for context but excluded from canonical baseline use.

## Manual re-index

```bash
.venv/bin/python3 scripts/index_messaging_guides.py
```

Requires `pdftotext` (PDF) and macOS `textutil` (DOCX).
