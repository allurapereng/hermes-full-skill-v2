# Workflow

## Workflow

### §0 — Detect Stage 2 handoff (gap-to-topic)

Before starting the Socratic dialog, check whether `.research/topic_dossier.gaps.yml` exists.

- **If absent** → behave exactly as before (skip to the 5-segment table below; no regression for users who run this skill standalone).
- **If present** → filter `gaps[]` to entries with `verdict` in `{conditional-go, go}` as assessed eligible options. A `no-go` is an assessment, not a user's decision to reject it. Preserve actual user choice; do not infer it from a verdict, a single option or packet validity. Then:
  - **Filtered list has exactly one entry** → it is eligible, not automatically chosen. If no clear prior user selection exists, ask *"Would you like to design this candidate, or revisit the options?"* before writing a brief. Only after the user selects it, auto-pre-fill:
    - **Segment 1 (RQ)** ← write `gaps[].statement` **verbatim** into the *Sharpened RQ* field, replacing the template's `_TODO_` placeholder. **Do not add any `_PRE-FILL_`-style annotation inside the file content** — the chat message below is where you signal "this is pre-fill, sharpen me". Keeping the file content clean means segment 1 dialog can simply overwrite the statement with the sharpened RQ; no later cleanup step is needed. The *Falsification condition* and *Smallest answerable version* sub-fields stay `_TODO_` — those only get filled during segment 1 dialog.
    - **Segment 5 (Risk register)** ← add one row per relevant `open_questions[]` entry (match `candidate_ids` when present; copy global entries without `candidate_ids`), plus a row for the specific concern indicated by `gaps[].feasibility` (e.g. `feasible-with-effort` → a "binding constraint" risk row). Check optional `record_status` / `interpretation_context` before treating historical files as active decisions.
    - Tell the user (chat message, not in the file): *"I pre-filled segment 1 (RQ) from `gaps[<id>].statement` and segment 5 (risks) from relevant `open_questions[]` + the `feasibility: <value>` hint. Segment 1's *Sharpened RQ* is a starting point — segment 1 dialog will sharpen it into an answerable form appropriate to your field. Review and revise as we walk through."*
  - **Filtered list has 2+ entries** → use an actual prior user selection if clear; otherwise ask *"Which candidate are we designing for?"* before pre-filling. Do not invent a selection or choose by score/order.
  - **Filtered list is empty** → explain *"No viable candidate has been assessed in this dossier yet."* Give the reasons and a bounded revision/reassessment path; do not treat unknown as a demonstrated scientific failure or claim the user rejected every idea. Do not auto-start a design brief.
  - **Explicit user choice names a `no-go` option** → preserve that actual choice and surface the blocking assessment; discuss revision/reassessment before treating it as design-ready. Never silently substitute another candidate.
- **Segments 2 (mechanism), 3 (identifiability), 4 (validation) are NEVER pre-filled.** The `.gaps.yml` doesn't carry that material; pre-filling those segments with non-content corrupts the Socratic dialog. Leave them blank → `_TODO_` until the segment runs.
- **Provenance.** When you write `.research/design_brief.md`, fill the frontmatter `source:` field with `topic_dossier.gaps.yml#<gap-id>` (e.g. `topic_dossier.gaps.yml#G2`) and the `gap_verdict:` field with a frozen snapshot of the complete `verdict` + full `verdict_reason` (never truncate at an arbitrary character count). This makes the brief self-contained — a future reader sees which dossier candidate this design was framed for without losing conditional feasibility qualifications.
- **Optional direction-review handoff.** For the selected candidate, preserve the supplied `candidate_version`, reviewed candidate-content hash, review path, and unresolved material/resource limitations in the brief's *Notes*. Missing versions stay unknown; do not assume version 1. A missing review leaves the standalone/legacy dialogue available. A stale candidate version/content binding or changed source bytes requires rechecking the affected assessment before relying on it; keep the old record and do not silently carry `supported` forward. Carry `unknown`/`contradicted` items, their reasons and bounded next checks into the risk discussion; a justified `not-applicable` is valid for work that does not need that prerequisite. If binding has not been checked, say so rather than treating a matching ID as verification. The checker only checks supplied records, source-byte bindings and resource estimates: it does not establish semantic support, select the candidate, authorize execution or prove scientific feasibility. `within-estimate` is not verified runtime spending. See `docs/direction-review-contract.md` in the research-hub repository for the optional checker contract.

### §1 to §5 — the 5 Socratic segments

Run the 5 Socratic segments **in order**, one at a time. For each, ask the listed questions, capture the user's answer, then save verbatim to the corresponding section of `.research/design_brief.md`. If the user can't answer a segment yet, write `_TODO: <reason>_` and move on; do not fabricate.

Adapt the prompts to the research type. Do not require an empirical study, hypothesis, causal mechanism, predictive model or LLM; a justified `not-applicable` is preferable to inventing one. Preserve the five section headings, using field-appropriate questions about evidence or argument where needed. An unresolved answer is `_TODO_`, not `not-applicable`. Explicitly record the intended claim and time boundary, a matched-information comparison where applicable, the researcher's minimum worthwhile gain, and the smallest answerable version with its nonclaims. Narrowing countries, periods, populations or objectives requires the user's choice. Only describe a reduced design as expected executable when its necessary materials, essential comparisons and resource needs fit confirmed available resources; otherwise record the constraint and next check. A fixed duration or successful prototype is not a universal feasibility threshold.

Segments + their prompts: `references/socratic-segments.md`.

| # | Segment | What it produces |
|---|---|---|
| 1 | Research question sharpening | answerable RQ + claim/time boundary + smallest answerable version and nonclaims |
| 2 | Expected mechanism | mechanism or argument + uncertainty annotations, as applicable |
| 3 | Identifiability check | discriminating evidence + alternative explanations + missing-material plan |
| 4 | Validation plan | assessment criterion + matched-information comparator + minimum worthwhile gain + control, as applicable |
| 5 | Risk register | 3–5 risks each with early-warning + mitigation |

