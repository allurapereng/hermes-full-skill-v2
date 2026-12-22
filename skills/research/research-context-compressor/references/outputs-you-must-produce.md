# Outputs you must produce

## Outputs you must produce

Write these to `<project-root>/.research/`:

- `project_manifest.yml` — top-level orientation. **Required.**
- `experiment_matrix.yml` — per-experiment status. **Required if `scripts/` or `notebooks/` exist.**
- `data_dictionary.yml` — datasets and schemas. **Required if `data/` exists.**
- `run_log.md` — append a single entry recording this run.
- `decisions.md` — leave empty if no ADRs yet; do not invent decisions.
- `open_questions.md` — list any obvious unknowns you spotted (e.g.
  undocumented dataset, missing license, ambiguous entrypoint).

**Design brief & Stage 2 → 3a provenance (v0.3.13+).** Whenever
`design_brief.md` exists (at `<project-root>/.research/design_brief.md` or
`.research/projects/<id>/design_brief.md`), record `provenance.brief_status`
and `provenance.brief_sha256` in `project_manifest.yml`. Include
`provenance.from_gap` **only** when the brief's frontmatter sets
`source: topic_dossier.gaps.yml#<gap-id>`:

```yaml
# project_manifest.yml — minimal example showing the provenance & brief readiness wire
project_name: "..."
research_question: |
  ...  # mirrored from design_brief.md §1 (sharpened RQ)
current_stage: "exploration"
last_updated: "YYYY-MM-DD"
provenance:
  from_gap: "topic_dossier.gaps.yml#G2"   # include ONLY when design_brief frontmatter sets `source`
  brief_status: "reviewed"                # draft | reviewed | confirmed | locked
  brief_sha256: "<64-hex-sha256>"         # normalized SHA-256 of design_brief.md
```

If `design_brief.md` exists with an empty `source` (standalone brief), still
write `provenance:` with `brief_status` and `brief_sha256` (omitting
`from_gap`). Omit `provenance:` **only** when no `design_brief.md` exists —
do NOT write `provenance: {}` or `provenance: null`. The schema doc
(`docs/research-workspace-manifest.md`) records `provenance` as optional;
absent is the honest state only when no design brief exists.

If a file already exists, **update don't replace**: keep human-edited
fields, fill in only the empty ones unless the user said "regenerate from
scratch". This rule also applies to `provenance.from_gap` — if a
manifest already has `provenance.from_gap` and the current
`design_brief.md` source differs, ask the user before overwriting
(matches the v0.3.12 provenance-protection logic in
`research-design-helper`).

