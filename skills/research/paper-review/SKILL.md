---
name: paper-review
description: "Use when conducting a reviewer-style manuscript review."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: academic-writing-skills
tags: [research, peer-review, manuscript, refereeing, review, academic-writing]
triggers: ["review this manuscript as a reviewer", "write a referee report", "assess this paper for a venue", "check whether my revisions resolved reviewer comments", "mock peer review of my draft"]
dependencies: [academic-writing-skills]
metadata:
  hermes:
    category: research
---

# Paper Review

Conduct reviewer-style, evidence-safe reviews of academic manuscripts without
editing them unless the user authorizes revision. The review is graded against
the manuscript's actual stage and (when supplied) venue or reviewer rules.

## When to use

- "Review this manuscript like a reviewer / write me a referee report."
- "Assess this paper for <venue> and say what blocks acceptance."
- "Did my revisions resolve the prior round's comments?"
- "Stress-test this draft against reviewer criteria before submission."

**Bukan untuk:** editing the manuscript without explicit authorization (that's a
revision task handled with `academic-writing-skills`); formatting citations or
extracting PDFs (use document/PDF skills); reviewing a literature cluster
(`literature-triage-matrix`); summarizing one cited paper (`paper-summarize`).

## Use the Manuscript-Integrity Base

Use `academic-writing-skills` as the manuscript-integrity base for lifecycle,
evidence, prose, change-impact, and release checks. Apply this skill as a
reviewer orchestrator that selects only the method, domain, review-round,
venue, or reviewer modules needed for the manuscript.

Do not edit the manuscript unless the user authorizes revision. A request to
review, critique, comment, or assess a round is non-mutating. Use the
appropriate document or PDF skill for extraction, comments, tracked changes,
and visual rendering.

## Langkah kerja

1. **Fix the review basis.** Identify the manuscript + companion artifacts,
   review-only vs authorized revision, archetype/study design, lifecycle stage,
   venue, claimed contribution, and any prior round/comments/responses. Prefer
   an explicit round; if none is supplied use `developmental`, `substantive`,
   `integration`, or `submission` — never infer R1–R4 from prose quality,
   filename, or comment count.
2. **Select modules progressively** (`references/select-modules-progressively.md`).
   Read `references/overlay-contract.md` before optional modules; read
   `references/round-calibration.md` only when maturity/cross-round progress is
   in scope.
3. **Set the standard from the venue.** If a venue is named, read its current
   reviewer guidance rather than assuming. For ML venues: ICLR's guide asks for
   timely, substantive reviews and grades by soundness/contribution clarity;
   NeurIPS 2026 asks reviewers to judge each submission **according to the
   Contribution Type the authors selected** (General, Theory, Use-Inspired,
   Concept & Feasibility, Negative Results) even though the form is the same.
   If no venue is given, say the standard is general scientific reviewing.
4. **Check validity before style.** Read methods, results, evidence strength,
   claim scope, and reproducibility. For a rubric/coded check/version comparison
   use `references/review-checklist-and-cases.md` to record checks and
   evidence-backed repairs.
5. **Verify cross-round claims.** A response letter or resolved comment thread
   is an author claim, not evidence the current artifact contains the change.
   Classify issues as resolved / partial / open / regressed / waived / new /
   not verifiable using current evidence.
6. **Write the report** in the output format below, anchored to short
   quotations/fragments; separate validity, reporting, domain convention,
   venue rule, reviewer preference, and local prose improvement.
7. **Hand off** the prioritized action list and the named next-stage
   readiness. Never call a partial review final.

## Establish the Review Basis

Identify:

- manuscript and companion artifacts in scope
- review-only versus authorized revision
- manuscript archetype, study design, lifecycle stage, and intended venue
- main questions, outcomes, methods, evidence, and claimed contribution
- prior draft, prior comments, responses, and round label when supplied
- candidate method, domain, venue, reviewer, and project overlays
- unavailable sources or ambiguities that could change the review standard

Read [overlay-contract.md](references/overlay-contract.md) before applying
optional modules. Read [round-calibration.md](references/round-calibration.md)
only when review maturity or cross-round progress is in scope.

For a supplied rubric, coded check report, or version-comparison review, use
[review-checklist-and-cases.md](references/review-checklist-and-cases.md) to
record applicable checks and evidence-backed repairs. It adds traceability and
worked cases, not another mandatory full-paper pass.

## Support New Domain Modules

Keep reusable domain knowledge in a direct reference file rather than expanding
this routing file. A contributed module should contain:

1. explicit trigger and exclusion cues
2. method and evidence checks
3. claim-scope and alternative-explanation checks
4. figure, table, equation, and reproducibility checks where relevant
5. terminology cautions without project facts
6. at least one routing or boundary eval

Add the module to the routing list and architecture tests. Keep professor,
laboratory, journal, and project rules in separate conditional overlays.

## Protect Evidence and Reviewer Boundaries

Do not invent mechanisms, citations, facts, thresholds, analyses, prior
comments, or reviewer preferences. A request to explain “why” does not authorize
a causal story unsupported by analysis or literature.

Do not infer AI authorship from prose. Report observable features such as vague
subjects, stock transitions, empty intensifiers, repetitive cadence, duplicated
synthesis, or unsupported mechanisms.

Do not call a cross-round issue resolved without the prior instruction and
current evidence. A response letter or resolved comment thread is evidence of
an author claim, not evidence that the current artifact contains the requested
change. Do not make a preference blocking unless a verified venue, reporting,
author, or reviewer requirement makes it so.

COPE's ethical guidelines for peer reviewers frame the non-negotiables:
confidentiality of the manuscript, declaration of conflicts of interest,
unbiased and constructive critique, promptness, and respect for intellectual
property. These are conduct rules, not reasons to soften a validity finding.

## Output Format

Adapt the memo to the available artifact and stage. Do not invent comments for
absent sections or target a fixed number.

### Header

```text
REVIEW PROFILE: [general scientific / named conditional overlay]
PAPER: [title]
MODE: [review only / authorized revision]
STAGE OR ROUND: [maturity label or supplied round]
MODULES: [selected references and why]
SOURCE BASIS: [current files, prior material, unavailable sources]
READINESS: [named next-stage readiness and primary bottleneck]
```

### Cross-Round Status

Include only with prior evidence. Classify issues as resolved, partial, open,
regressed, waived, new, or not verifiable.

### Priority-Ranked Action Items

For each material issue, give its location, classification, severity and
evidence status, specific problem, bounded action or decision, affected
artifacts, and whether it blocks the named next stage.

### Section-Linked Comments

Follow the manuscript's actual reader functions and structure. Anchor comments
to short fragments. Distinguish validity, reporting, domain convention, venue
rule, reviewer preference, and local prose improvement.

### Writing and Presentation Flags

Include representative cases and a revision direction. Do not rewrite unless
authorized.

### Next-Step Instruction

State which issues, decisions, sources, and artifacts must be addressed before
the next review.

### Functional-Completeness Retrospective

Use the base retrospective. Name the lifecycle stage, modules loaded, selection
evidence, unresolved ambiguity, prior-round evidence, artifacts covered, change
propagation, checks performed, and readiness limits.

## Safety and Restraint

Be direct, technically precise, and respectful. Do not impersonate a named
reviewer, express frustration, or use humiliation. Never suppress a validity,
ethics, evidence, or metadata issue because the manuscript is in a late round.

## Edge case

- **No venue supplied** — use a general standard and say so; do not invent a
  venue's acceptance bar.
- **Reviewer asks for "why" without analysis** — report the gap, don't
  manufacture a causal mechanism.
- **Contribution Type mismatch** — judge the submission against the type the
  authors selected, not a preferred type.
- **Mixed round artifacts** — use the round the user names; if absent, label
  the maturity and list what evidence is missing.
- **Unavailable supplement** — mark the affected claims unverifiable rather
  than assuming compliance.
- **Author response claims a fix** — check the current manuscript; "addressed"
  in prose is not evidence.
- **Conflict of interest** — disclose it in the review basis; do not pretend
  to be impartial.

## Guardrail

Do not edit unless explicitly authorized. Do not fabricate literature,
thresholds, reviewer identities, or prior-round history. Do not treat prose
style as proof of AI authorship or scientific invalidity. Keep blocking
reasons limited to verified venue/ethical/validity requirements.

## Kriteria selesai

- [ ] Review profile, stage/round, and source basis are explicit.
- [ ] Every material issue has location, evidence status, and bounded action.
- [ ] Cross-round status is backed by the current artifact, not the response
      letter.
- [ ] Readiness names the blocking bottleneck (or states none).
- [ ] No invented citations, mechanisms, or reviewer preferences.

## References

- `references/overlay-contract.md` — venue/reviewer overlays.
- `references/round-calibration.md` — cross-round maturity.
- `references/review-checklist-and-cases.md` — rubric/coded-check cases.
- `references/run-the-review.md`, `references/select-modules-progressively.md`.
- Domain modules: `references/ai-llm-computational.md`,
  `references/quantitative-psychometrics-sem.md`,
  `references/flood-hydrodynamics-catastrophe.md`,
  `references/water-cnhs-uncertainty.md`,
  `references/advisor-strict-overlay.md`, `references/project-precedents.md`.

## Sumber

- https://publicationethics.org/resources/guidelines/cope-ethical-guidelines-peer-reviewers
- https://iclr.cc/Conferences/2026/ReviewerGuide
- https://neurips.cc/Conferences/2026/ReviewerGuidelines

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
