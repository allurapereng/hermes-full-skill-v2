# When to Use

## When to Use
PDF bug report: use skill format, deliver to chat.


Before loading this skill, ALL of these MUST be verified:

```
[ ] $BB_DATA/_progress/<target>/PHASE_LOG.md exists
[ ] PHASE_LOG.md shows Phase 0C COMPLETE (all vectors tested)
[ ] $BB_DATA/_progress/<target>/findings.json exists
[ ] findings.json has ≥1 candidate entry OR explicit "vectors tested, no bounty-worthy findings"
[ ] Phase 0F is the ONLY remaining phase
```

**VERIFICATION METHOD (not optional):**
```bash
# MUST run this — do not assume
cat $BB_DATA/_progress/<target>/PHASE_LOG.md
# Verify: Phase 0A=COMPLETE, Phase 0B=COMPLETE, Phase 0C=COMPLETE
# Verify: Phase 0F=PENDING
```

**If ANY item unchecked or Phase 0C ≠ COMPLETE:**
- REFUSE to load report generation
- Print: "⛔ PRE-LOAD CHECK FAILED: Phase 0C incomplete. Return to testing."
- Return user to Phase 0C with: "Testing must complete before report. See PHASE_LOG.md for gaps."
- DO NOT generate ANY report content until this passes.

**Exception — ad-hoc target with NO pipeline workspace.** If there is no `$BB_DATA/_progress/<target>/`
directory at all (the target was worked directly, outside the 0A-0F pipeline), the PHASE_LOG gate has
nothing to check and must NOT be used to refuse — the operator can legitimately ask for a report on a
target that was never run through the pipeline. In that case: (a) do the VRT/viability/program-exclusion
reasoning by hand (Phase 1 + 2), (b) label every finding with its honest severity (an info-disclosure =
Low/Informational, likely excluded — say so), and (c) when the operator explicitly asks for low/info
reports, produce them as clearly-labelled *documentation*, never inflated — **one PDF + one staged draft
email per finding** (see "Self-hosted VDPs" below for the mechanics). Re-confirm no workspace with
`ls $BB_DATA/_progress/` before treating a target as ad-hoc. A clean negative ("no exploitable finding
on this surface") remains a valid deliverable and needs no PDF at all.

**After PRE-LOAD PASS:**
- EVICT Phase 0C skills from context (summarize to digest)
- Load this skill (30KB)
- Proceed with report generation

> This hard gate prevents report-before-done. A report generated before all vectors
> are tested is worse than no report — it wastes the bounty opportunity.

> **⚠️ COMPACTION RECOVERY:** If context was compressed and you're unsure where you are,
> read PHASE_LOG.md FIRST. It is the single source of truth for audit progress.
> Resume from the last COMPLETE phase. Do NOT restart from scratch.

---

# Bug Report Delivery — MANDATORY HARD RULE



