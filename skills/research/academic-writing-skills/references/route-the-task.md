# Route the Task

## Route the Task

Before editing, identify: requested action (plan, draft, review, revise, proofread, certify readiness); artifact scope (sentence through submission package) separately from change impact and available sources; study archetype/design and review maturity; active files vs historical references; user-locked wording/facts/terminology/decisions; and edit vs diagnosis-only permission.

| Request scope | Default mode | What runs (skip the rest) |
|---|---|---|
| Single sentence or paragraph edit | Zero-setup lightweight | Edit only the requested unit; check local meaning, flow, and cited terms; zero setup files created |
| Core section or chapter pass | Scoped lightweight (+ Blueprint for new drafts) | Use `scripts/build_context_envelope.py` when editing mid-paper or delegating; no whole-paper audit |
| Full manuscript or revision package | Managed-project + four passes | Full alignment, cross-file sync, `scripts/manuscript_check.py`, and pre-delivery checks |

Use **lightweight mode** for bounded text work and **managed-project mode** for full-manuscript integration, companion coordination, or release certification. Reuse an existing managed context for local work without turning a paragraph edit into a whole-paper audit. Route checks via [lifecycle-and-routing.md](references/lifecycle-and-routing.md).

**Edit Scope ≠ Context Anchor Scope (`Agent A → Agent B` Scoped Handoff Contract):** lightweight mode bounds *write permission*, never *architectural context*. Whenever checking or revising a mid-paper section or when the primary session (`Agent A`) delegates a bounded pass to a subagent, plugin, or external CLI (`Agent B`), build a deterministic spine envelope via `scripts/build_context_envelope.py` (or run `scripts/run_scoped_manuscript_pass.py`) instead of an ad-hoc summary; keep writes locked to target units and verify returned prose with `scripts/verify_delegate_numbers.py` and `scripts/audit_candidate_text.py` before adoption.

In managed-project mode or project terminology work, follow [state-and-authority.md](references/state-and-authority.md): reuse existing state, run `scripts/init_manuscript_state.py` only when sustained coordination lacks a record (never for one-off edits or new turns), read confirmed terminology before writing, separate new suggestions from confirmed choices, and distinguish scan results from vocabulary completeness.

