---
name: academic-writing-skills
description: "Use when drafting or revising academic manuscripts."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: academic-writing-skills
tags: [research, academic-writing, manuscript, revision, reporting-guidelines, lifecycle]
triggers: ["frame and outline an academic paper", "revise this manuscript section", "respond to reviewer comments", "check reporting guidelines for my study", "audit my manuscript before submission"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Academic Writing Skills

Frame, outline, draft, and revise academic manuscripts while preserving the
authors' evidence, meaning, and locked decisions.

## When to use

- "Frame / outline this paper" or "write the Introduction / Methods / Results."
- "Revise this section without overstating the evidence."
- "Draft a response to reviewers" / "check the rebuttal."
- "Which reporting guideline applies to my study?" / "audit the manuscript
  before submission."
- "Check consistency across abstract, figures, tables, and supplement."

**Bukan untuk:** reviewer-style evaluation of someone else's manuscript
(`paper-review`); extracting manuscript claims into `.paper/` YAML
(`paper-memory-builder`); editing DOCX/PDF formatting directly (use the
dedicated docx/pdf skills); compiling a literature comparison table
(`literature-triage-matrix`).

## Governing Principle

Preserve the authors' evidence, intended meaning, and locked decisions while making the scholarly argument clear, reproducible, internally consistent, and no stronger than the evidence permits. Never invent results, mechanisms, citations, metadata, analyses, or field requirements.

Treat a manuscript as an evolving evidence system, not isolated prose. Follow the author's writing sequence, reopening earlier sections whenever later evidence changes them.

## Langkah kerja

1. **Route the task** (`references/route-the-task.md`): new draft, section
   rewrite, reviewer response, style pass, or submission audit. Do not expand a
   grammar-only edit into a section review.
2. **Pin the venue and reporting standard.** For venue-directed work, confirm
   journal, article type, audience, and stage (Venue Profile in
   `references/overlay-contract.md`). For the study design, check the matching
   reporting guideline — CONSORT (randomized trials), STROBE (observational),
   PRISMA (systematic reviews/meta-analyses), STARD (diagnostic accuracy),
   SAGER (sex/gender reporting) — and the EQUATOR Network index for the full
   list. Cite the guideline/checklist version you used.
3. **Map the section's job** (`outline-draft-*`, `introduction-and-study-context.md`,
   `methods-and-assumptions.md`, `results-and-explanation.md`,
   `discussion-and-limitations.md`, `conclusion-and-abstract.md`). State the
   claim boundary and explicit nonclaims before prose.
4. **Classify every change** as Class A–D (below) and list what reopens.
5. **Edit scoped to the request.** Protect equations, field codes, citations,
   XML, and metadata; run the deterministic audits
   (`scripts/audit_prose_patterns.py`, `scripts/audit_citations.py`,
   `scripts/audit_text_consistency.py`, `scripts/audit_companion_limits.py`)
   on the candidate text/state and inspect their real output.
6. **Run the acceptance gate** (`references/execution-and-acceptance.md`) and
   report readiness, what changed vs was preserved, and unresolved blockers.
7. **For rebuttals**, use `references/reviewer-response-workflow.md`: align the
   comment ledger, response order, evidence, cross-references, and formatted
   checks; keep reviewer-facing prose, manuscript/SM edits, and internal
   advisor replies distinct.

## Confirm Venue Direction, Format, and Style

For venue-directed planning, substantive restructuring, display/reference
formatting, or submission checks, confirm target journal, article type,
audience, and stage using the **Venue Profile** in
[overlay-contract.md](references/overlay-contract.md). Reuse current profiles,
verify changed official requirements, keep advice provisional without a
selected venue, and do not trigger journal reselection on grammar-only edits.
Use ABM examples as source-grounded reasoning aids, not universal templates.

For extended outlines or requested summary, rebuttal, or display
demonstrations, consult [professor-teaching-cases.md](references/professor-teaching-cases.md)
(author-supplied examples first; readable topic sentences with attached
citations and evidence needs); never load all examples or expand grammar-only
edits into section reviews.

## Handle Reviewer Responses

For rebuttals, response-to-reviewers, or advisor-edited response drafts,
follow [reviewer-response-workflow.md](references/reviewer-response-workflow.md):
align comment ledger, response order, evidence, cross-references, and
formatted checks while keeping reviewer-facing prose, manuscript/SM edits, and
internal advisor replies distinct. First substantive responses must state the
change, evidence, interpretation, manuscript effect, and remaining boundary.

## Control Material Changes

Classify every change before editing:

- **Class A — semantic contract:** gap, task, question, outcome, contribution,
  causal/validation framing (reopens full chain + summaries)
- **Class B — evidence or method:** data, sample, model, analysis, numbers,
  figures, tables, limitations (reopens affected methods, results, visuals,
  SM, summaries)
- **Class C — metadata:** authors, affiliations, funding, roles, declarations,
  links (reopens all submission artifacts and metadata)
- **Class D — surface:** grammar, punctuation, formatting, local clarity
  without scientific change (requires semantic diff + formatted check)

Run protected-context checks and post-change diffs before any global
replacement across equations, field codes, citations, XML, or metadata.

## Work with Formatted Files & Report the Outcome

Follow [figures-tables-and-supplements.md](references/figures-tables-and-supplements.md),
run `scripts/audit_companion_limits.py`, and log rendered checks in
[execution-and-acceptance.md](references/execution-and-acceptance.md) when
tables or figures are present (use dedicated docx/xlsx/pptx/pdf skills for
format rendering and visual inspection; skip table-wide audits for narrow
prose edits). Lead final reports with readiness and remaining blockers, stating
changes vs preserved elements, Class A–D impact on
meaning/evidence/numbers/citations/metadata, checked vs unverified gates,
unresolved waivers, and the retrospective outcome — never call partial reviews
final.

## Edge case

- **No venue selected** — give provisional advice; do not impose a journal's
  house style or invent a word limit.
- **Study design has no matching guideline** — say so and state the reporting
  principles you applied instead.
- **Reviewer asks for a change that weakens the evidence** — flag the
  trade-off; do not silently comply or silently refuse.
- **Numbers in abstract vs results differ** — treat as Class B, reopen the
  affected sections, and cite both locations.
- **Grammar-only request** — Class D; do not rewrite scientific claims.
- **Supplementary file missing** — mark the check unverified, not passed.
- **Non-English venue** — follow the venue's language requirement; do not
  translate technical terms inconsistently.
- **Reported script audit returns non-zero** — inspect the real output before
  claiming compliance; a missing script or wrong path is a blocker, not a pass.

## Guardrail

Never invent results, mechanisms, citations, metadata, or field requirements.
Do not upgrade a hedged claim without new evidence. Do not overwrite author
files without a backup/diff. Preserve the authors' intended meaning and locked
decisions; when a reviewer request conflicts with the evidence, explain the
conflict rather than manufacturing support.

## Kriteria selesai

- [ ] Target venue/stage and reporting guideline are explicit (or marked
      provisional/not applicable).
- [ ] Changes are classified A–D with reopened artifacts listed.
- [ ] Deterministic audits were run on the actual candidate, not just cited.
- [ ] Final report leads with readiness and remaining blockers.
- [ ] No unsupported claim, number, citation, or metadata was introduced.

## References

- `references/route-the-task.md`, `references/lifecycle-and-routing.md`
- `references/overlay-contract.md`, `references/venue` profiles in that file
- `references/reviewer-response-workflow.md`
- `references/figures-tables-and-supplements.md`
- `references/execution-and-acceptance.md`
- `references/universal-integrity.md`,
  `references/apply-universal-integrity-gates.md`
- Section guides: `introduction-and-study-context.md`,
  `methods-and-assumptions.md`, `results-and-explanation.md`,
  `discussion-and-limitations.md`, `conclusion-and-abstract.md`,
  `prose-and-citation-editing.md`
- Scripts: `scripts/audit_prose_patterns.py`, `scripts/audit_citations.py`,
  `scripts/audit_text_consistency.py`, `scripts/audit_companion_limits.py`,
  `scripts/apply_verified_pass.py`

## Sumber

- https://icmje.org/recommendations/browse/manuscript-preparation/preparing-for-submission.html
- https://equator-network.org/reporting-guidelines

## Verifikasi

- Jalankan `scripts/apply_verified_pass.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
