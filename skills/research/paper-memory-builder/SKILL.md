---
name: paper-memory-builder
description: "Use when extracting manuscript claims into .paper/."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, manuscript, claims, evidence, zotero, research-hub]
triggers: ["build paper memory for this manuscript", "extract claims and figures from this paper", "prepare claims.yml for writing and revision", "make a claims layer for my rebuttal", "convert manuscript to evidence memory"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# paper-memory-builder

Bridge between research-hub and `academic-writing-skills`. Reads a
manuscript draft (Word, LaTeX, Markdown, Obsidian paper folder) plus the
figures it references, and writes structured `.paper/claims.yml` +
`.paper/figures.yml` so the writing skill can reason about the paper
without parsing the manuscript on every call.

This skill **does not edit the manuscript itself**. That's the writing
skill's job. We just produce the memory layer it consumes.

## When to use

- "Build paper memory for this manuscript."
- "Extract claims, figures, and evidence from this paper folder."
- "Prepare reusable memory for writing and revision."
- "I'm starting a rebuttal — give me the claims layer first."
- "Verify and categorize citations in this manuscript, enrich gaps, and sync
  to Zotero/Obsidian."

**Bukan untuk:** writing the rebuttal or manuscript (`academic-writing-skills`);
building the orientation memo (`research-project-orienter`); comparing papers
(`literature-triage-matrix`); verifying a NotebookLM brief
(`notebooklm-brief-verifier`); summarizing cited works rather than the
author's own draft (`paper-summarize`).

## Langkah kerja

1. **Locate the authority.** Resolve the `.paper/` directory per the rules
   below (single-project root vs `.research/projects/<id>/.paper/`). Parse an
   existing `claims.yml` first and refresh — preserve existing IDs (`C1`,
   `C2`, …) and human edits.
2. **Read the manuscript once** in its actual format: Word, LaTeX, Markdown,
   or the Obsidian paper note. Copy claim text verbatim; do not paraphrase.
3. **Extract claims** with an evidence pointer for each: manuscript anchor
   (section/paragraph) plus, when applicable, figure/table id, dataset, or
   file path. If evidence is missing, mark `status: gap` with a non-empty
   `gap_reason` — never self-anchor an unsupported claim.
4. **Inventory figures.** Read filename + caption only (no OCR/visual
   description), map each figure to the claim IDs it supports, and record key
   numbers with their source location.
5. **Write the YAML files** in `.paper/`: `claims.yml`, `figures.yml`, and
   append a round to `revision_history.yml`. Validate against
   `references/claims.schema.json` / `figures.schema.json` when editing by
   script.
6. **Cross-check citation metadata** against Zotero when the user asks to
   enrich citations, but never let a Zotero title override the manuscript's
   own claim text.
7. **Hand off:** tell the user the claims/figures files are ready, then load
   `academic-writing-skills` for writing/revision/audit.

## Outputs

Write to the project's single `.paper/` authority:

- **Single-project workspace (or explicitly designated root `.paper/`):**
  `<project-root>/.paper/` (when `.research/projects/<id>/project.json` sets
  `"paper_dir_scope": "root"`, or when only a single project exists and root
  `.paper/` is the sole authority).
- **Multi-project workspace (`.research/projects/<id>/`):**
  `<project-root>/.research/projects/<id>/.paper/` is canonical. Do not
  maintain parallel `.paper/` files at both workspace root and
  `.research/projects/<id>/.paper/` unless `project.json` explicitly sets
  `paper_dir_scope` (`"project"`, `"root"`, or `"none"`).

Inside the authoritative `.paper/` directory, write:

- `claims.yml` — every paper-level claim, with evidence pointers + status.
  Schema: `references/yaml-schemas.md` / `references/claims.schema.json`.
- `figures.yml` — every figure inventory, with key numbers + supported claims.
  Schema: `references/figures.schema.json`.
- `revision_history.yml` — append-only log of revision rounds. Schema +
  append-vs-overwrite rules: `references/revision_history_schema.md`.

Do **not** touch `journal_format.md`, `reviewer_comments.md`, or
`style_overrides.md` — those belong to `academic-writing-skills`.

## Inputs

In priority order:

1. **Existing `.paper/` files** — refresh rather than replace human edits.
2. **The manuscript file** — `paper/manuscript.docx` / `.tex` / `.md`, an
   Obsidian paper note, or a sibling repo path given by the user.
3. **Figure files** under `figures/` or `outputs/figures/` — filenames +
   captions.
4. **Zotero metadata** — only if the user asks to enrich/fix citations.

## Token-saving behavior

- Read manuscript ONCE per session, extract claims + figures, then
  reference `.paper/*.yml` in subsequent writing turns.
- Pass-through claim text exactly as in the manuscript; do not rephrase.
- For figures, read just the caption + filename; don't OCR or describe visual
  content.
- After running, hand off cleanly: "claims.yml and figures.yml ready. Load
  `academic-writing-skills` next for any writing/revision/audit pass."

## Output format for the user

```
[paper-memory-builder]
  Read manuscript: paper/manuscript.docx (8 pages, 12 figures)
  Wrote: .paper/claims.yml (9 claims; 2 marked at risk)
  Wrote: .paper/figures.yml (12 figures; 8 mapped to claims, 4 are context)
  Suggested next: load academic-writing-skills for revision/audit passes.
```

## What NOT to do

- Don't edit the manuscript file. Read-only.
- Don't paraphrase claim text. Copy exactly from the manuscript.
- Don't fabricate figures or claims that aren't in the source.
- Don't emit an unsupported claim as `status: draft` (never self-anchor an
  unbacked claim to its own sentence/section) — see
  `references/anti-leakage-rule-binding-contract.md`.
- Don't write to `.paper/journal_format.md`, `reviewer_comments.md`, or
  `style_overrides.md`. Those are owned by `academic-writing-skills`.
- Don't write to `.research/` — that's the workspace layer.
- Don't extract claims from cited works — only from THIS paper.
- Don't renumber existing claim IDs; downstream references depend on them.

## Edge case

- **`claims.yml` already exists** — merge by claim id; preserve human edits
  and noncontiguous numbering.
- **Claim with no evidence** — `status: gap` + `gap_reason`; the schema
  enforces this for active claims.
- **Figure referenced but file missing** — keep the row with a missing-file
  note; do not describe an unseen image.
- **Multi-project workspace** — obey `paper_dir_scope`; never write two
  `.paper/` copies.
- **Manuscript in LaTeX with macros** — preserve the rendered claim meaning;
  record the source location (`\section`, label) rather than guessing.
- **DOCX tables** — treat table captions/numbers as evidence pointers; do
  not invent row values.
- **Claim-evidence verification benchmark** — SciFact pairs expert claims
  with evidence sentences and SUPPORT/REFUTE labels; use that pattern as a
  model for keeping each claim tied to a locatable passage.

## Guardrail

Read-only on the manuscript. Evidence pointers are mandatory for active
claims; missing evidence becomes a visible gap, never a quiet assumption. Do
not invent numbers, citations, figure mappings, or author intent. Preserve
verbatim claim text and existing IDs.

## Kriteria selesai

- [ ] Every claim has an id, verbatim text, status, and evidence pointer or
      `gap_reason`.
- [ ] Every figure has a caption/filename and mapped claims (or "context").
- [ ] Files validate against the provided schemas.
- [ ] Existing claim IDs and human edits are preserved.
- [ ] User receives the handoff with the next skill named.

## References

- `references/yaml-schemas.md` — `.paper/claims.yml` and `.paper/figures.yml`.
- `references/claims.schema.json`, `references/figures.schema.json` — schemas.
- `references/revision_history_schema.md` — append-only audit trail.
- `references/anti-leakage-rule-binding-contract.md` — no self-anchoring.
- `references/inputs.md` — input discovery details.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/paper-memory-builder/SKILL.md
- https://github.com/WenyuChiou/research-hub/blob/master/skills/paper-memory-builder/references/claims.schema.json
- https://huggingface.co/datasets/allenai/scifact

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
