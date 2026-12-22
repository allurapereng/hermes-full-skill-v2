---
name: gap-to-topic
description: "Use when vetting a research gap or thesis topic."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, gap-analysis, novelty, thesis, research-hub, methodology]
triggers: ["is this research gap worth pursuing", "help me pick a thesis topic", "is this idea already taken", "find a defensible research gap", "vet this research idea before I commit"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# gap-to-topic

Choosing a thesis or proposal topic is not "do a literature review." It is a
decision under uncertainty: *given everything already known, what should I do
next, and why is it defensible?* This skill produces the document that
decision actually needs — a **3-gate decision dossier** for one (or a few)
candidate breakthrough points.

It deliberately stops short of the verdict. It assembles the evidence for
three gates and hands the final *"is this worth doing"* call back to the
researcher and their advisor — where it belongs.

## When to use

- "Is this research gap worth pursuing?" / "Is this idea already taken?"
- "Help me pick a thesis / proposal topic."
- "Find me a defensible research gap in <area>."
- "Vet this research idea before I commit." / "Should I do this?"

**Bukan untuk:** a comparison matrix over a known paper set
(`literature-triage-matrix`); designing the study after a topic is chosen
(`research-design-helper`); a narrative literature review (writing task);
building manuscript claim memory (`paper-memory-builder`); one-off paper
summary (`paper-summarize`).

## Inputs

In priority order:

1. A research area or a candidate idea, stated by the user in conversation.
2. `.research/literature_matrix.md` — produced in §1 step 2, or reused
   (appended to) if an earlier run already wrote one.
3. `.paper/claims.yml` (`<project-root>/.paper/claims.yml`, or project-scoped
   `.research/projects/<id>/.paper/claims.yml`) if it exists — only when the
   user is *also* drafting a manuscript; its `status: gap` claims cross-link
   to §2.
4. The user's free-text answers during the §0 and §3 conversational steps.

This skill orchestrates other research-hub capabilities as tools:

- `search --adversarial --screen --json` (§1 step 1) — recall, the fit-check
  BM25 relevance gate, and the metadata the `.bib` is built from.
- `literature-triage-matrix` (§1 step 2) — turns the on-topic search results
  into the prior-art comparison matrix.
- `paper gaps` — used only when a relevant ingested cluster already exists; at
  topic-selection time it usually does not, so the `search` →
  `literature-triage-matrix` path is the default.
- **Note on `cite --format bibtex`:** **not** used for the §1 `.bib` — it
  resolves identifiers only against an already-ingested Zotero library, and at
  topic-selection time the candidate papers are not ingested (see §1 step 3).

## Langkah kerja

1. **Frame the decision.** Restate the objective, population/geography/date
   boundaries, and constraints. Zero or multiple justified candidates are both
   valid; never invent a gap to fill a quota.
2. **Name candidates and classify openings.** Give each a readable name and a
   machine tag (`G1`, `G2`), then label the opening type: A method limitation,
   B unoccupied application, or C conceptual/formal/design-science opening.
   Split a multi-gap candidate into its constituent gaps.
3. **Gate 1 — is the gap open?** Map each information need to a query family,
   run adversarial query phrasings, screen candidates against the preserved
   scope, and write `.research/literature_matrix.md` (step 1–2 in
   `references/workflow.md`). Record planned vs executed searches.
4. **Gate 2 — is it a contribution?** Apply `references/contribution-typing.md`
   and the dead-end test in `references/dead-end-history.md`. Cross-link any
   `status: gap` claims from `.paper/claims.yml`.
5. **Gate 3 — is it feasible?** State data/compute/time/skill/ethics
   requirements as concrete requirements, not optimistic assumptions.
6. **Write the dossier.** Use `references/dossier-template.md`; fill
   `topic_dossier.md`, `.bib`, and `.gaps.yml`. Optional Word export:
   `node scripts/dossier_to_docx.js <dossier.md>` (needs `npm install docx`).

## Shared research contract

Use `../research-hub/references/research-protocol.md` for the user's original
constraints, information-needs/query map, closest prior work and
contrary/dead-end searches, and bounded completion. Use
`../research-hub/references/source-claim-audit.md` for actual evidence levels
and version-bound source passages. Missing Hub runtime blocks its
commands/writes, not available native discovery. Preserve explicit
population/geography/date boundaries; suggested filters are not user
decisions. If these shared files are absent in a standalone install, retain
these rules and disclose any unassessed load-bearing evidence rather than
implying novelty.

## Honesty rules

- **Never decide "worth it."** §4 is a hard boundary.
- **Quote verification:** every evidence quote in §1/§2 must be confirmed to
  exist in the cited source; an unverified quote is dropped, not downgraded.
- **Absence is not proof:** every "open" verdict carries the recall caveat.
- **Screening-grade, not systematic:** the dossier says so in §4.
- **No fabricated identifiers:** verify supplied DOI/arXiv IDs;
  identifier-free sources need explicitly verified bibliographic/acquisition
  provenance.

## Edge case

- **Zero justified candidates** — a legitimate outcome; report why and what
  evidence would reopen the decision.
- **All results are already in the library** — `--screen` keeps
  `already_in_library: true` candidates visible; do not treat them as absent.
- **Backend/tool failure** — zero results may reflect an error, not
  saturation; label recall `unassessed` and record the failure.
- **Preprint or version drift** — cite the version actually read; a newer
  version can close the gap.
- **DOCX export unavailable** — Node exists on this host, but `docx` is not
  installed by default (`Cannot find module 'docx'`); Markdown dossier is the
  source of truth. `python-docx` is available if a DOCX is required.

## Guardrail

Do not invent novelty, citations, searches, or feasibility numbers. Do not
convert a screening hit into proof that a gap exists. Do not run external
writes or spend-heavy experiments without the user's decision. Keep the
final go/no-go with the researcher and advisor.

## Kriteria selesai

- [ ] Every candidate has an opening type, gate status, evidence links, and a
      recall caveat.
- [ ] `.research/literature_matrix.md` exists (or its absence is stated).
- [ ] `.bib` entries resolve to verified identifiers.
- [ ] Feasibility gate names concrete resource requirements.
- [ ] Dossier states explicitly that it is a recommendation aid, not a verdict.

## References

- `references/dossier-template.md` — the blank reader-first dossier + companion-file schemas.
- `references/dead-end-history.md` — §2 dead-end detection method.
- `references/contribution-typing.md` — §2 contribution-type classification.
- `references/workflow.md` — the §0–§4 gate contract.
- `references/what-it-produces.md` — output files and structure.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/gap-to-topic/SKILL.md
- https://skills.sh/wenyuchiou/research-hub/gap-to-topic
- https://github.com/WenyuChiou/research-hub/blob/master/docs/research-workspace-manifest.md

## Verifikasi

- Jalankan `scripts/README.md` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
