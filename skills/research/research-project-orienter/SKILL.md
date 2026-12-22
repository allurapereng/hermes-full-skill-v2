---
name: research-project-orienter
description: "Use when orienting in a repo via .research manifests."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, onboarding, orientation, manifest, research-hub, context]
triggers: ["orient me in this research project", "what is this repo about", "summarize this project's research question and datasets", "build a context map for this paper", "read the .research manifests"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# research-project-orienter

Quickly orient an AI assistant inside a research workspace **without
scanning the whole repository**. Reads the `.research/` manifest files
written by `research-context-compressor` and produces a single
in-conversation orientation memo.

Part of the research-hub skill pack; works alongside Zotero, Obsidian,
and NotebookLM workflows but does not require any of them.

This skill is fast and read-only. If `.research/` doesn't exist yet,
defer to `research-context-compressor` first.

## When to use

- "Understand this research project before helping me."
- "Summarize this repo's research question, data, experiments, and outputs."
- "Build a context map for this paper/project."
- "Orient me in this codebase." / "What is this repo about?"

**Bukan untuk:** detailed code review; generating new manifests
(`research-context-compressor` runs first); literature review
(`literature-triage-matrix`); summarizing the manuscript
(`paper-memory-builder`); proposing code changes.

## Langkah kerja

1. **Check for `.research/`.**
   - Present → read in the order below and stop when the memo is complete.
   - Absent → ask before falling back: create manifests with
     `research-context-compressor` (~30 s) or scan README/`docs/`/entrypoint.
     Never silently scan the whole repo.
2. **Read `project_manifest.yml` first** (required). Note `project_name`,
   `research_question`, `current_stage`, `last_updated`.
3. **Check `design_brief.md`** frontmatter (`status`, `source`,
   `placeholder_segments`) and §1 (sharpened RQ + explicit nonclaims). Warn if
   `draft`, placeholders are non-empty, or it is newer than
   `project_manifest.yml` / differs from `provenance.brief_sha256`.
4. **Read companions if present:** `experiment_matrix.yml`,
   `data_dictionary.yml`, last 5 `decisions.md`, all `open_questions.md`,
   last 3 `run_log.md` entries; compare mtimes with `workspace.sqlite3` and
   `literature_matrix.md` to flag stale manifests.
5. **Emit the memo** in the exact structure below; when the manifest lacks a
   field, say so rather than guessing.
6. **Suggest the next action** from the current stage, and name the skill that
   would do it.

If the user chose the one-shot scan fallback, read `README.md` + `AGENTS.md`
(if present) + `docs/` + the top-level entrypoint, then caveat that the memo
came from a scan and that `research-context-compressor` should be run once for
reliable future sessions. `AGENTS.md` is the agent-facing companion to
`README.md` (build/test commands, conventions), so it often answers the
"how do I work here" part faster than prose docs.

## Inputs

Read in this order:

1. `.research/project_manifest.yml` — top-level orientation. **Required.**
2. `.research/design_brief.md` — read frontmatter (`status`, `source`,
   `placeholder_segments`) + §1 (Sharpened RQ and explicit nonclaims) if
   present. Report when `status` is still `draft`, when
   `placeholder_segments` is non-empty, or when `design_brief.md` was updated
   more recently than `project_manifest.yml` (or differs from
   `provenance.brief_sha256`).
3. `.research/experiment_matrix.yml` — experiment status. Read if present.
4. `.research/data_dictionary.yml` — datasets. Read if present.
5. `.research/decisions.md` — recent ADRs. Read last 5 if present.
6. `.research/open_questions.md` — known unknowns. Read all.
7. `.research/run_log.md` — last 3 entries. Also check mtimes against
   `.research/workspace.sqlite3` and `.research/literature_matrix.md` if
   present; flag potential staleness when curation/screening changed after the
   latest manifest or matrix update.

Do **not** read source code, data files, or PDFs unless the manifest
points you at a specific path AND the user's question requires it.

## What if `.research/` doesn't exist?

Tell the user:

> This project doesn't have a `.research/` manifest yet. I can create one
> first (loads `research-context-compressor` skill, takes ~30 seconds and
> writes 3 small YAML files), or I can fall back to scanning the repo
> directly (slower, more tokens). Which?

Don't auto-fall-back — ask first. If they pick "scan", read README.md +
`docs/` + the top-level entrypoint (plus `AGENTS.md` if present), and produce
the memo from that, but caveat: "this orientation came from a one-shot scan;
for more reliable future sessions, run `research-context-compressor` once."

## Output: orientation memo

Single message in this exact structure:

```
## Project orientation: <project_name>

**Research question**: <one sentence from manifest>

**Stage**: <current_stage>  ·  **Last updated**: <last_updated>

**Datasets** (<count>):
- `<name|id>`: <purpose|description; "(no description)" if both absent>
- ...

**Experiments** (<count>, by status):
- <status>: <id> — <hypothesis or method, one line; "(no hypothesis)" if both absent>
- ...

**Entrypoints**:
- `<path>` — <one-line purpose>  # if list form (`main_entrypoints`)
- `<key>: <path>`                # if object form (`entrypoints` map)
- ...

**Recent decisions** (<count>):
- <date>: <decision title>

**Open questions** (<count>):
- <question text>
- ...

**Evidence artifacts**:
- `<path>` — supports claim/figure
- ...

**Suggested next action**: <based on current_stage>
```

Length budget: ~200-400 tokens for typical project. Don't pad.

## Token-saving behavior

- The whole point of this skill is to save tokens. If you find yourself
  reading > 5 files outside `.research/`, stop and tell the user the
  manifest is incomplete — they should refresh with
  `research-context-compressor`.
- Cache-friendly: the orientation memo is identical between sessions if
  the manifests don't change. Future sessions can paste it back as
  context.

## What NOT to do

- Don't summarize the manuscript — `paper-memory-builder` does that.
- Don't compare papers — `literature-triage-matrix` does that.
- Don't propose code changes — that's a separate task.
- Don't invent missing fields. If `research_question` is empty, say "no
  research question recorded; please add one to
  .research/project_manifest.yml" rather than guessing.
- Don't read PDFs in `data/` or `outputs/` unless directly asked.
- Don't silently scan the repo when `.research/` is absent.

## Edge case

- **Stale manifest** — report the mtime mismatch; recommend a refresh, don't
  present old stage as current.
- **Draft/placeholder design brief** — say so in the memo; downstream work
  should not treat it as approved.
- **Multi-project workspace** — take the project id from the user or
  `.research/projects/`; do not mix manifests from two projects.
- **Missing optional file** — omit the section, don't say "none" as if the
  project has zero datasets.
- **Manifest lists a path that no longer exists** — flag as an evidence gap.
- **Huge repo** — never fall back to a full scan; the memo stays manifest-based.

## Guardrail

Read-only. Do not write `.research/` files, edit manifests, or modify code.
Do not fabricate a research question or treatment of missing fields. The memo
is a pointer to evidence, not a claim that the evidence is valid.

## Kriteria selesai

- [ ] Memo follows the exact section structure and stays within ~200–400 tokens.
- [ ] Missing fields are named, not invented.
- [ ] Staleness/placeholder warnings appear when detected.
- [ ] One concrete next action is suggested.
- [ ] No more than 5 files outside `.research/` were read.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/research-project-orienter/SKILL.md
- https://agents.md
- https://github.com/WenyuChiou/research-hub/blob/master/docs/research-workspace-manifest.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
