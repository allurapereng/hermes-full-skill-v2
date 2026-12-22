---
name: literature-triage-matrix
description: "Use when comparing papers in a triage matrix."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, literature-review, prior-art, matrix, research-hub, screening]
triggers: ["make a literature matrix for these papers", "compare these papers by method and claims", "which papers are central to my review", "build a triage table over my Zotero collection", "prior-art comparison table"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# literature-triage-matrix

Produce a single comparison table over a set of papers, optimized for
review-writing decisions. The matrix lets the user (or a downstream
writing skill) see at a glance which papers cluster together by method,
which carry the load on a particular claim, and which can be cited in
passing vs deeply engaged.

This skill avoids the common AI failure mode of "give me a summary of
each paper" — which produces N independent bullet lists that the user
then has to manually compare.

## When to use

- "Make a literature matrix for these papers."
- "Compare these papers by method, data, claims, and limitations."
- "Help me decide which papers are central to my review."
- "Build a triage table over my Zotero collection / Obsidian cluster."

**Bukan untuk:** a 5-page narrative literature review (writing task);
citation formatting (Zotero and the writing skill handle that); a single
cited-paper deep dive (`paper-summarize`); the researcher's own manuscript
claims and figures (`paper-memory-builder`); deciding whether a gap is worth
pursuing (`gap-to-topic`).

## Langkah kerja

1. **Fix the scope.** Record the question, inclusion/exclusion criteria,
   date/geography boundaries, and the read budget. If this is a systematic
   review, align the flow with the PRISMA 2020 checklist (identification →
   screening → eligibility → included) even when you do not file a full
   PRISMA diagram.
2. **Screen before comparing.** Title/abstract first; mark each candidate
   `include`, `maybe`, or `exclude` with a reason. Keep excluded candidates
   and reasons in the log (PRISMA requires the counts).
3. **Snowball deliberately.** Wohlin's procedure: finalize a paper's
   inclusion *before* snowballing from it; iterate backward (reference list)
   and forward (citing papers) in distinct, traceable rounds. Stop when the
   last round adds no new included paper, and say the recall is still bounded.
4. **Populate the matrix row by row.** Default columns: Citation, Question,
   Method, Data/study area, Main claim, Evidence/source level, Limitation,
   Relevance, Use as. Put `?` where the source does not support a cell.
5. **Cross-check load-bearing cells.** A claim used to justify inclusion or a
   contribution needs a located passage and version, not a remembered result.
6. **Append, don't overwrite.** Merge new rows into
   `.research/literature_matrix.md`, keeping stable identifiers (DOI/arXiv ID).

## Evidence contract

Read `../research-hub/references/research-protocol.md` and
`../research-hub/references/source-claim-audit.md` for scope preservation,
core/closest/classic roles, version-aware findings, and bounded completion.
If a standalone install lacks these references, use the minimum rules below:
metadata, abstracts, remembered results and generated summaries are screening
leads; load-bearing claims need located source/version evidence; unchecked
claims and failed searches remain explicit gaps.

## Inputs

In priority order (cheapest to most expensive):

0. **Manual paper list** — a Markdown bullet list of titles + DOIs (or arXiv
   IDs) the user pastes directly into the chat. **Lowest-friction entry;
   works without any other research-hub setup.** Treat each line as one row
   in the matrix. DOI lookup establishes metadata, not findings. Remembered
   famous results are search leads only. Retrieve actual source passages for
   claim/method/limitation cells; otherwise mark `?` or clearly label the
   provisional screening source.

   Example minimal input:
   ```
   - "Memory enables ToM-like behaviour in LLM poker agents", arXiv:2604.04157
   - "Multi-agent LLM social learning", arXiv:2604.02677
   - "Triadic Loop alignment framework", arXiv:2604.18850
   ```

1. **`.research/literature_matrix.md`** — if it already exists, parse it
   first. Append-only by convention; only re-emit a row if the
   underlying paper changed materially.
2. **Obsidian cluster notes** under `raw/<cluster>/*.md` — these have
   structured frontmatter (title, authors, year, doi) plus
   research-hub-generated `Summary / Key Findings / Methodology /
   Relevance` sections. Read these first for screening; generated sections
   are not independently verified source findings.
3. **Zotero collection metadata** via local API (fast) — add child note
   contents only if Obsidian doesn't have the paper.
4. **NotebookLM downloaded briefs** under `.research_hub/artifacts/` — mine
   them for provisional comparison leads, with generated-summary labels.
5. **Actual source text / PDFs** — read the abstract for screening, then
   relevant methods/results/limitations, supplements or corrections for
   load-bearing detail. Report actual sections read; a fixed first-pages
   window does not constitute full-paper review.

## Output format for the user

After writing the matrix, print:

```
[literature-triage-matrix]
  Wrote/appended: .research/literature_matrix.md
  Papers in matrix: 12 (4 new this run)
  Skipped (already in matrix, unchanged): 8
  Source sections read: 1 (Smith 2024 — Methods §3 / Results §4)
  Claims checked / total: 3 / 4 (one load-bearing claim unassessed)
  Completion: partial; fourth source remains unchecked
  Suggested next: review High-relevance rows in .research/literature_matrix.md
```

Default table (details and optional BibTeX export in `references/output.md`):

| Citation | Question | Method | Data / study area | Main claim | Evidence / source level | Limitation | Relevance | Use as |
|---|---|---|---|---|---|---|---|---|

## Token-saving behavior

- Read existing `.research/literature_matrix.md` first; only emit rows
  for papers not already covered or whose underlying note changed.
- Prefer frontmatter and summaries for candidate screening. Reuse a prior
  verified passage only if source bytes/version and dependent decisions are
  unchanged; stale summaries cannot establish current support.
- Use stable paper identifiers so rows can be referenced as
  `Smith 2024 (10.1234/abcd)`.
- Declare a proportionate read/resource bound. If three reads are the
  approved bound, a fourth load-bearing source remains explicitly unassessed
  or is checked after an authorized continuation; the cap never certifies
  complete verification. Count all assessed and unchecked claims.

## What NOT to do

- Don't write to `.paper/` — that's `paper-memory-builder`'s territory.
- Don't fabricate findings if a paper's note is sparse. Emit the row with
  `?` in unknown columns and a note: `(Obsidian note incomplete — read
  the accessible source natively via paper-summarize, use research-hub
  summarize for abstract-only CLI backfill, or fill manually)`.
- Don't re-summarize unchanged verified evidence unnecessarily. Re-check
  claims when a publication version, correction or dependent decision changes.
- Don't include columns the user didn't ask for. The default 9 columns
  are a starting point; trim if requested.
- Don't present a matrix as a systematic review unless the search, screening
  counts, and inclusion criteria are documented.

## Edge case

- **Sparse or missing source** — `?` plus a stated gap; never infer.
- **Preprint vs published version** — record the version; conclusions can
  change between versions.
- **Duplicate conference/journal versions** — collapse to one row and note
  the venue relationship.
- **Retraction or correction** — exclude or flag prominently; do not count
  retracted evidence toward a claim.
- **Non-English paper** — record the language and whether an official
  translation/abstract was read.
- **Huge collection** — screen in batches; do not silently drop candidates
  from the count.

## Guardrail

Matrix cells must stay traceable to what was actually read. Relevance is a
judgment with a stated basis, not a score without criteria. Do not invent
paper metadata or citations; missing fields stay visible. Preserve the
user's inclusion/exclusion decisions rather than overriding them.

## Kriteria selesai

- [ ] Every row has a verified identifier or an explicit "unverified" note.
- [ ] Screening counts (identified / screened / excluded / included) are
      reported when the task is review-shaped.
- [ ] Load-bearing claim cells cite the section/version actually read.
- [ ] Unassessed cells are marked `?`, not filled with plausible text.
- [ ] The user-facing summary matches the file written.

## References

- `references/output.md` — full output format, column definitions, BibTeX.

## Sumber

- https://prisma-statement.org/prisma-2020-checklist
- https://qobilidop.com/library/wohlin2014-snowballing
- https://github.com/WenyuChiou/research-hub/blob/master/skills/gap-to-topic/SKILL.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
