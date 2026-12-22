---
name: grounded-citations
description: "Use when claims need numbered source citations."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, citations, provenance, fact-checking, ledger, verification]
triggers: ["add citations to this answer", "cite your sources", "verify citations in draft", "ground claims with quotes", "cek sitasi dan sumber"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Grounded Citations

Every claim taken from an outside source gets an inline `[n]` and a `Sources:`
block. A ledger script owns the `url → [n]` mapping, so numbers come from
retrieval — the model only emits integers it was handed. For high-stakes work,
attach verbatim quotes (`quote`) and run `verify --evidence`.

## When to use

- Research, comparisons, news summaries, "current state of X".
- Any artifact quoting or paraphrasing outside facts — reports, briefs, docs,
  decks, wiki pages.
- Fact-finding the user will want to check; conflicting sources needing
  attribution.
- A draft already has `[n]` marks and needs checking.

**Bukan untuk:** academic BibTeX pipelines (→ `arxiv`); verifying a single
claim's truth to primary source (→ `veritas-research`); daily news desk
workflow (→ `newsroom-desk`); retrieval itself (ledger does not fetch — use
`web_search` / `web_extract` / `parallel-cli` / `scrapling`).

## Prerequisites

`scripts/sources.py` is stdlib-only Python 3. Retrieval comes from whatever is
configured. Ledger default: `$HERMES_HOME/cache/citations/ledger.json`; override
per task with `--ledger <path>` or `HERMES_CITATION_LEDGER`.

## Langkah kerja

1. `sources.py reset` — one ledger per task.
2. Retrieve; as each URL arrives, `sources.py add <url> [--title T]` (idempotent,
   URL-normalized; prints the id).
3. Write claims with the returned `[n]`. Never invent a number.
4. Render the block (`render`) and place it at the end; `render --replace-in
   draft.md` rewrites it in place.
5. `verify draft.md --strict --min-coverage 0.6`; for stakes, attach
   `quote <id> --text "…" --from page.txt` and add `--evidence`.
6. Read warnings even when exit 0 (uncited registered sources usually mean a
   claim lost its attribution).

## Quick reference

| Action | Command |
|---|---|
| Fresh ledger | `sources.py reset` |
| Register one/many | `sources.py add <url> [<url>…] [--title T]` |
| Register from JSON | `sources.py ingest results.json` |
| Attach verbatim evidence | `sources.py quote <id> --text "exact" --from page.txt` |
| Show ledger | `sources.py list [--json]` |
| Render | `sources.py render [--style markdown\|plain\|footnotes\|bibtex\|evidence] [--only 1,3] [--cited-in draft.md]` |
| Replace in draft | `sources.py render --replace-in draft.md` |
| Verify | `sources.py verify draft.md [--strict] [--min-coverage 0.6] [--evidence]` |

Tested 2026-12-21: add called twice returns the same `[1]`, and a draft with
matching `[1]` + `## Sources` line verifies with "citations OK" (exit 0, 100%
declared provenance; ledger stats printed).

## Multi-platform sweeps

"What are people saying about X" is not one search. Fan out, collect in
parallel, cite per platform:

| Source type | Route | Adds |
|---|---|---|
| Open web | `web_search` → `web_extract` | docs, articles, announcements |
| Community | `reddit-reading` (optional) | user experience, complaints |
| Blogs/releases | `rss-feeds` / `blogwatcher` | dated primary posts |
| Video | `youtube-content` | demos, talks |
| Code | `gh search repos/issues` | implementations, open bugs |
| X/Twitter | `xurl` (API access) | announcements |

Register every URL as it arrives. Keep opinion and measurement apart: a Reddit
thread is evidence users *report* something, not that it is true. Report
coverage gaps rather than silently narrowing.

## Edge case

- **Draft has `[n]` not in the ledger** → verify fails; re-add the URL or fix
  the number. Do not relax `--strict` to pass.
- **Same URL, different fragments** → normalized to one id; keep titles stable.
- **Quote not literally in page text** → `quote` rejects it; re-read the page,
  do not paraphrase inside a verbatim field.
- **Old citation numbers after edits** → re-run verify; renumbering is the
  ledger's job (`render --cited-in`).
- **Model-knowledge claims** → mark `[unverified]`; verify counts them.
- **Source disappears** → keep the URL and date accessed; do not swap in an
  archive link silently.

## Guardrail

- Never generate a Sources entry the ledger did not return.
- `--min-coverage` is a floor, not a target: every load-bearing claim still
  needs its own citation.
- Quotes must be verbatim; a paraphrase belongs in prose with a citation, not
  in the evidence field.
- Do not cite a search snippet as if you read the page.

## Kriteria selesai

- [ ] Every `[n]` in the draft exists in the ledger; no gaps.
- [ ] `verify` exit 0, warnings reviewed.
- [ ] Sources block matches cited ids and URLs exactly.
- [ ] High-stakes drafts have evidence quotes (`--evidence` passes).

## Sumber

- Local tool: `scripts/sources.py` (`--help`; verified end-to-end 2026-12-21).
- Citation hallucination evidence — "Detecting and Correcting Reference
  Hallucinations in Commercial LLMs": https://arxiv.org/html/2604.03173v1
- "Cited but Not Verified: Parsing and Evaluating Source Attribution":
  https://arxiv.org/pdf/2605.06635
- Grounding/attribution survey background (GaRAGe benchmark):
  https://aclanthology.org/2025.findings-acl.875

## Rujukan lanjutan

- `references/procedure.md`
- `references/fact-checking-mode.md`
- `references/pitfalls.md`
- `references/grounding-rationale.md`
- `references/citation-formats.md`
