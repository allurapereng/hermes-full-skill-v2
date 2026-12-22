---
name: research-context-compressor
description: "Use when saving a repo's research context to .research/."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, context, manifest, workspace, research-hub, memory]
triggers: ["compress this project context for future agents", "create a research manifest", "build a .research folder for this repo", "save the key project context", "refresh the research manifests"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# research-context-compressor

Build a compact, machine-readable workspace memory at the **project root**
under `.research/`. Other research-hub skills (project-orienter,
literature-triage-matrix, paper-memory-builder) read these files instead of
rescanning the repo every session, which is where the token savings come from.

This is the **foundation** skill. Run it once per project and refresh when
the project's research question, datasets, or experiment set changes.

## When to use

- "Compress this project context for future agents."
- "Create a research manifest so future sessions don't reread everything."
- "Save the key project context before we continue."
- "Build a `.research/` folder for this repo."

**Bukan untuk:** compressing source code or generating docstrings (code task);
running experiments or analyzing results (those write to `outputs/`); writing
the manuscript (`academic-writing-skills`); building the manuscript claim
layer (`paper-memory-builder`); the literature comparison table
(`literature-triage-matrix`).

## Langkah kerja

1. **Detect the project shape.** Code-based, qualitative/archival, or mixed.
   Note whether `.research/` already exists (refresh, not rebuild) and which
   project id applies under `.research/projects/<id>/`.
2. **Skim in priority order** (below). Stop at the first source that answers
   each field; do not deep-read.
3. **Fill `project_manifest.yml`** with the required fields only:
   `project_name`, `research_area`, `research_question`, `current_stage`
   (`discovery / exploration / experiments / writing / rebuttal / submission`),
   `last_updated` (ISO date). Leave unknown fields empty.
4. **Mirror the design brief, don't invent it.** If
   `.research/design_brief.md` exists, copy its `status`,
   normalized `brief_sha256`, `gap_verdict`, and any non-empty
   `placeholder_segments`; flag a `draft`/placeholder brief instead of
   treating it as approved. Carry `source: topic_dossier.gaps.yml#<id>` into
   `provenance.from_gap`.
5. **Write the companion files** that the evidence supports:
   `experiment_matrix.yml`, `data_dictionary.yml`, `run_log.md` (append),
   `decisions.md` (ADR), `open_questions.md`. Do not write
   `literature_matrix.md` or anything under `.paper/`.
6. **Flag staleness.** Compare mtimes: if `workspace.sqlite3` or
   `literature_matrix.md` changed after `project_manifest.yml`, record the
   mismatch so the next session knows curation is newer than the manifest.
7. **Report what changed** with the 5-line summary below and tell the user the
   next skill to run (`research-project-orienter`).

## Inputs you should read (whichever exist — priority order)

The compressor reads whatever your project has. **None of these are
required.** If a file is missing, that field of the manifest stays
empty. Skim, do not deep-read.

**For any project**:

1. `README.md` at the repo root — project overview. Single most useful input.
2. `.research/design_brief.md` (or `.research/projects/<id>/design_brief.md`)
   if it exists — Stage 3a handoff from `research-design-helper` (plugin
   v0.3.12+):
   - Read the frontmatter (`project`, `status`, `source`, `gap_verdict`,
     `placeholder_segments`) plus section 1 (Research question, claim boundary,
     and explicit nonclaims) — informs the `project_manifest.yml`
     `research_question` field. The brief is the authority on the sharpened RQ;
     the manifest mirrors it.
   - Compute/record `brief_status`, normalized `brief_sha256`, and non-empty
     `placeholder_segments` warning rather than implying a `draft` or
     placeholder brief is approved downstream.
   - If `source: topic_dossier.gaps.yml#<id>` is set, copy that gap id into
     `provenance.from_gap`.
   - Note whether `.research/workspace.sqlite3` or `literature_matrix.md` was
     modified after `project_manifest.yml`.

**For code-based research projects** (Python / JS / R / Julia / etc.):

3. `pyproject.toml` / `package.json` / `requirements.txt` / `renv.lock` /
   `Project.toml` — primary tools.
4. `scripts/` and `notebooks/` — main entrypoints.
5. `data/` and `outputs/` — datasets and artifacts.

**For qualitative / archival / interpretive projects**:

3. `notes/`, `drafts/`, `sources/` — manuscript-track work.
4. `.obsidian/` — Obsidian vault settings, if present.
5. Any plain-text bibliography file (`bibliography.md`, `sources.bib`,
   `references.json`).

**For both**:

6. `docs/` — long-form descriptions.
7. `.git/HEAD` and `git log --oneline -20` — current branch + recent activity,
   if a git repo.
8. `.research/` (if it already exists) — for refresh, not first-time create.

**An empty manifest field is better than an invented one.** For a worked
humanities-project example with minimal scaffold (README + notes/ only, no
code, no data/), see `references/example-humanities-project.md`.

## Schema reference

Full schema lives in
[docs/research-workspace-manifest.md](../../docs/research-workspace-manifest.md)
(upstream: https://github.com/WenyuChiou/research-hub/blob/master/docs/research-workspace-manifest.md).
Quick reminder of `project_manifest.yml` required fields:

- `project_name`
- `research_area`
- `research_question`
- `current_stage` (one of `discovery / exploration / experiments / writing / rebuttal / submission`)
- `last_updated` (today's date in ISO format)

If you don't know a field, leave it empty (`""` or `[]`). Do **not** guess
research questions, hypotheses, or claims.

## Output format for the user

After writing the files, print a 5-line summary:

```
[research-context-compressor]
  Wrote: .research/project_manifest.yml (3 datasets, 2 entrypoints)
  Wrote: .research/experiment_matrix.yml (2 experiments)
  Wrote: .research/data_dictionary.yml (3 datasets)
  Open questions surfaced: 2 — see .research/open_questions.md
  Refresh later: ask "compress this project context" again.
```

## Token-saving behavior

- Read manifest files first if they exist; only inspect code/data when the
  manifest doesn't already cover what you need.
- For large directories, list contents and pick representative entrypoints
  rather than reading every file.
- After running, tell the user that future agents loading
  `research-project-orienter` can orient themselves without re-reading the
  whole repo.

## What NOT to do

- Don't write to `.paper/` — that's `paper-memory-builder`'s job.
- Don't write `.research/literature_matrix.md` — that's
  `literature-triage-matrix`'s job.
- Don't write to `.research_hub/` — research-hub's internal cache, managed by
  the CLI.
- Don't invent fields not in the schema. Add a line to
  `.research/open_questions.md` instead.
- Don't overclaim: if the project has no clear research question yet, leave
  `research_question` empty and add a question to `open_questions.md`.

## Edge case

- **No `.research/` yet** — create it; this is the foundation skill.
- **Refresh vs rebuild** — parse existing files and preserve human edits
  (append to `run_log.md`, don't overwrite decisions/open questions).
- **Multi-project workspace** — honour `.research/projects/<id>/project.json`
  and `paper_dir_scope`; never maintain two competing `.paper/` copies.
- **Missing design brief** — leave the RQ empty or use README wording only if
  it is explicit, and flag that the brief is absent.
- **Manifest newer than code** — record the refresh date; do not assert that
  experiment results are current.
- **Non-code project** — use the humanities path; never fabricate datasets or
  entrypoints just to fill a YAML list.

## Guardrail

Empty is honest; invented is not. The manifest is a summary of existing
artifacts, not a research plan. Do not create credentials, run experiments, or
modify data as part of compression. Keep ownership boundaries: `.paper/` and
`literature_matrix.md` belong to other skills.

## Kriteria selesai

- [ ] `project_manifest.yml` has all five required fields (empty allowed).
- [ ] Every dataset/experiment listed has a real artifact behind it.
- [ ] `design_brief.md` status/hash/placeholder warnings are surfaced.
- [ ] Staleness vs SQLite/matrix is recorded if detectable.
- [ ] User-facing summary matches the files written.

## References

- `references/example-humanities-project.md` — non-code worked example.
- `references/outputs-you-must-produce.md` — file set and schemas.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/research-context-compressor/SKILL.md
- https://github.com/WenyuChiou/research-hub/blob/master/docs/research-workspace-manifest.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
