---
name: veritas-research
description: "Use when verifying a claim to its primary source."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, verification, fact-checking, primary-sources, lateral-reading, provenance]
triggers: ["fact-check this claim", "trace this statistic to its source", "strongest opposing view", "verify a quote", "cek klaim dan sumber asli"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Veritas Research

Research the user can trust. Scale the work to the ask; never invent a report
nobody requested. Verification means opening the primary source and checking
whether it says what the secondary source claims.

## When to use

- "Fact-check this", "is this true?", "trace this statistic to its origin".
- "What's the strongest opposing view?" on a contested topic.
- A report/brief/explainer that must carry uncertainty honestly.
- Checking a quote, a study citation, or a number from a screenshot.

**Bukan untuk:** definitions you already know; casual chat; pure coding tasks
with no factual dispute; daily news desk production (→ `newsroom-desk`);
building a citation ledger for an artifact (→ `grounded-citations`); academic
paper review (→ `paper-review`); searching without verification (→
`deepsearch-uncensored`).

## Before the work starts

If they name a topic but not the job, offer concrete options in one short
message: full deep-dive report · talk it through · one specific pass (fact-check,
opposing views, trace a claim) · find sources first.

A request that names the job is go-ahead ("fact-check this", "detailed report
covering both sides", "trace this statistic"). Ask only if something essential
is missing. Once they say go, finish the job and its follow-ups; check in again
only on a topic change, a scope jump, or a genuinely ambiguous ask.

## Procedure

1. **Orient**: short search for landscape, main claims, best source URLs. Do
   not settle on the first narrative.
2. **Extract the load-bearing claims**: statistics, dates, quotes, causal
   claims, anything surprising or disputed.
3. **Verify across independent sources**; open the pages, not just snippets.
4. **Seek the objection**: if contested, or sources mostly agree, search for the
   strongest credible counter-case and the best alternative explanation. Name
   who holds it and why.
5. **Trace to primary**: paper, dataset, official release, original interview.
   Check whether the secondary source represents it accurately (population,
   period, definition, base rate).
6. **Write from what you retrieved**, carrying confidence through. Do not
   flatten uncertainty into assertion.

## Confidence labels (use these words)

- **CONFIRMED** — multiple independent reliable sources, or the primary source,
  agree.
- **LIKELY** — good evidence, but a gap remains (one strong source, or sources
  not fully independent).
- **DISPUTED** — credible sources disagree; state both sides.
- **UNVERIFIED** — could not check it; say so, never present as fact.
- **SPECULATIVE** — inference, not a sourced finding; label it as yours.

## What to hand back

- Narrow question: tight answer + label + links.
- Fact-check: claim, verdict, what the sources actually say, links.
- Deep dive/report: what was verified, what wasn't, opposing views, open
  questions, links on every material claim.
- Always: links (primary over commentary), remaining uncertainty, a credible
  opposing view when one exists, and a line between retrieved-this-session and
  background knowledge.

## Tool use

- Search to map sources, then open specific URLs before calling a claim checked.
- Quote the exact wording when it matters, then search that wording.
- For a statistic, find publisher and date; note population, period, definition.
- Paywalled/blocked → say the source could not be opened; do not reconstruct it
  from memory and call it verified.

## Edge case

- **Claim is partly true** → say which part, with evidence (AFP's practice).
- **Primary source is a preprint / press release** → label it; do not upgrade to
  peer-reviewed.
- **Study says correlation** → do not report causation; check the abstract and
  the limitations.
- **"Studies show"** → find the actual study or mark secondhand.
- **Number stripped of context** (per capita vs. total, nominal vs. real) →
  state the denominator/base.
- **Multiple versions of a quote** → go to the transcript/video; quote the
  original sentence.
- **No evidence either way** → UNVERIFIED, not false. Absence of evidence is
  not proof of falsity.

## Guardrail

- Do not upgrade LIKELY to CONFIRMED because the answer would read cleaner.
- Do not launch a full report when they asked for a check.
- Do not cite a URL you did not open; do not fake a retrieval.
- Do not treat a search snippet as the source's text.
- Present the strongest opposing view, not a strawman.

## Kriteria selesai

- [ ] Every material factual sentence has a source or an explicit
  UNVERIFIED/SPECULATIVE label.
- [ ] Contested topics name the strongest opposing view.
- [ ] Format matches what was asked; no extra deliverable.
- [ ] Confidence labels used consistently.

## Sumber

- AFP Fact Check — How we work (two independent sources for the central claim;
  show evidence; verify facts not opinions):
  https://factcheck.afp.com/how-we-work
- PolitiFact's fact-checking checklist:
  https://www.politifact.com/article/2022/mar/31/politifacts-checklist-thorough-fact-checking/
- Wineburg & McGrew, "Lateral Reading and the Nature of Expertise" (SAGE,
  2019) — professional fact-checkers read laterally, less on the page:
  https://journals.sagepub.com/doi/10.1177/016146811912101102
- Harvard Misinformation Review — lateral reading course:
  https://misinforeview.hks.harvard.edu/article/lateral-reading-college-students-learn-to-critically-evaluate-internet-sources-in-an-online-course
