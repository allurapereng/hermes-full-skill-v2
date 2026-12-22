# 8. Secondary observation (same contract, lower impact)

## 8. Secondary observation (same contract, lower impact)
```

and a second, unrelated root cause described inside it. Observed live 2026-10-08: a
reentrancy-guard finding (High) carried a dangling-`approve` finding (Low) as section 8
of the same PDF, justified as "same contract, weaker variant". The operator's own rule
has no such exception — **"same asset" is explicitly NOT a reason to merge, and neither
is "it is only a note".** By the time the section exists, the PDF is already a
two-finding deliverable and the draft is already a rejected deliverable.

Guard against it structurally, because you will feel reasonable while doing it:

- Before building, list the findings as separate ids. If the list has two entries, there
  are two PDFs and two drafts — **do not open the report with one and append the other**.
- Treat the words *secondary / related / also noticed / weaker variant / same contract* in
  a planned heading as a hard stop. Each phrase means "this is its own finding".
- If a second finding is too weak to stand alone, the honest move is to **drop it**, not
  to attach it to a stronger one. Padding a credible High report with a Low observation
  dilutes it and invites a downgrade of the whole submission.
- A genuine CHAIN is the only merge, and it is a *dependency* (`A` enables `B`, and the
  impact needs both), not co-location on one asset.

The concrete harness (store schema, the two thin scripts, the recurring-loop prompt,
the four verification gates) is in **`references/disclosure-draft-pipeline.md`**.
Read it before building a new engagement's pipeline rather than re-deriving it.

**When the operator's wording asks for ONE combined artefact** — e.g. *"masukkan f1-f3 jd draft
report"* — that phrasing collides with RULE 0. Do not silently pick a side. Build the literal
combined artefact they asked for **and** flag the conflict in one line of the hand-off (*"this is one
combined draft; say the word and I'll split it into N per-finding drafts + PDFs"*). Silently splitting
ignores a direct instruction; silently bundling is the deliverable the operator has rejected before.
Reserve the automatic N-way split for when *you* are choosing the shape — when the operator names the
shape, respect it and surface the rule. Bundling stays unacceptable for an unsolicited submission.

> Mechanics for running RULE 0 at engagement scale — the findings store → PDF per
> finding → one Gmail draft per finding with the PDF attached → read-back
> verification, how to make the drafts idempotent, how to drive it from a cron loop
> (and the schedule argument that silently turns a recurring loop into a one-shot),
> plus the harness-writing traps that bite: `references/per-finding-draft-pipeline.md`.

