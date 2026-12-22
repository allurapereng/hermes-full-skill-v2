---
name: research-workflow-orchestrator
description: "Use when running a resumable multi-stage research flow."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, workflow, orchestration, state-machine, research-hub, approvals]
triggers: ["run the research workflow end to end", "resume the research project workflow", "orchestrate a multi-stage research project", "check research workflow status", "approve the next research stage"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# research-workflow-orchestrator

Coordinate an entire research project without turning consequential scientific
decisions into silent automation. The orchestrator resumes from
`.research/workflow_state.yml`, performs safe work automatically, and asks for
one structured decision only when the next action crosses a declared gate.

This is a coordination skill, not a new research engine. It routes to the
existing research-hub skills and available CLI/MCP integrations. Read
`references/workflow-contract.md` before the first run. Read
`references/tool-adapters.md` only for the current stage or when selecting a
tool adapter. The machine-readable state contract is
`references/workflow-state.schema.json`.

## When to use

- The user asks to run, resume, automate, or supervise a multi-stage research
  project.
- Work spans at least three of topic scoping, discovery, synthesis, design,
  experiments, writing, and release.
- A persistent human-in-the-loop audit trail is required.

**Bukan untuk:** one isolated operation — route a single literature table to
`literature-triage-matrix`, one design conversation to
`research-design-helper`, one paper summary to `paper-summarize`, or project
orientation alone to `research-project-orienter`. Also not for generating the
workspace manifests (`research-context-compressor`).

## Shared research contract

Read `../research-hub/references/research-protocol.md` for the scope-to-query
map, literature roles, version/decision observations and bounded completion;
read `../research-hub/references/source-claim-audit.md` for source support.
Native research remains available when Hub runtime/actions are unavailable.
Do not infer substantive coverage from a candidate count or command exit.
If shared files are unavailable, preserve user constraints, actual source level,
load-bearing evidence gaps and planned/executed distinctions explicitly.

## Required inputs

1. Project root.
2. User objective and constraints.
3. Existing `.research/` manifests, if present.
4. Available tool capabilities. Discover them; never assume an MCP server,
   connector, credential, or browser session exists.

If the state file does not exist, propose a workflow ID and start at `orient`.
Creating the local state file is reversible, but present the initial plan before
executing later stages.

## Langkah kerja

1. **Initialize or resume.** Prefer the CLI:
   `research-hub workflow init --project-root . --json` then
   `research-hub workflow status --state .research/workflow_state.yml --json`.
   Validate with `research-hub workflow validate --state ... --json` before
   acting. `workflow migrate` is dry-run by default; `--apply` writes a
   byte-for-byte backup first.
2. **Read the current stage** and route to the matching reference
   (`references/stage-routing.md`). Do not skip a gate.
3. **Classify every proposed action** with the table below *before* invoking
   a tool. Unknown risk is gated.
4. **Prepare an exact action.** Record its hash and the preview/expected
   change; `workflow decide` requires `--action-hash <sha256>`.
5. **Ask for one structured decision** only at a gate. Use the packet in
   `references/human-decision-packet.md`. An `accept` is authoritative only
   from a signed public harness checkpoint or a local TTY where the researcher
   types `accept <exact-action-hash>`; MCP never gets the local-TTY bypass.
6. **Record the outcome** (accept / decline / revise / cancel) and resume.
   Recovery is fail-closed: a pending external action blocks with
   `reconcile_required` and is never replayed; a completed action hash rejects
   duplicate preparation; `revise` blocks until a new pending action exists.
7. **Report completion** only when the `release` exit criteria pass or the
   user explicitly ends the project.

## Automation policy

| Action class | Default behavior |
|---|---|
| Read-only discovery, validation, comparison | Run automatically |
| Local deterministic generation with a preview or rollback | Run automatically, preserve provenance |
| Local reversible metadata update | Run automatically when inside approved scope |
| External write, public communication, account change | Stop at `external_write` |
| Costly or long experiment/simulation | Stop at `experiment_authorization` |
| Semantic manuscript/rebuttal change | Stop at `semantic_revision` |
| Submission, publication, release, merge, destructive cleanup | Stop at `release_authorization` |

Tool availability never lowers the gate class.

## Failure behavior

- Bound retries per action; default maximum is two attempts unless the plan
  declares a smaller limit.
- On repeated failure, set status to `blocked`, preserve the last verified
  artifact, and report the exact recovery condition.
- Never silently switch data sources, models, research questions, or inclusion
  criteria.
- Never treat an unavailable MCP tool as permission to perform a broader browser
  or shell mutation.
- MCP callers may access only `<RESEARCH_HUB_WORKFLOW_ROOT>/**/.research/workflow_state.yml`;
  a caller-provided path cannot widen that boundary.

## Completion output

Return:

1. current stage and status;
2. completed stages and validated artifacts;
3. human decisions and their scope;
4. unresolved evidence gaps or blockers;
5. exact next action, or `none` when complete.

The workflow is complete only when the `release` exit criteria pass or the user
explicitly ends the project. A draft alone is not completion.

## Edge case

- **State file absent** — propose an id and start at `orient`; do not guess
  prior decisions.
- **Hash mismatch** — the pending action changed since approval; re-preview
  and request a new decision instead of reusing the old acceptance.
- **Interrupted external call** — block with `reconcile_required`; inspect
  the destination before retrying.
- **Schema upgrade** — run `workflow migrate` dry-run, keep the backup, then
  apply; never hand-edit a versioned state file.
- **MCP caller outside trusted root** — reject; do not fall back to shell
  reads/writes outside the root.
- **Harness configured but invalid** — fail closed and surface `misconfigured`
  in `doctor`; standalone mode is valid only when no policy is configured.

## Guardrail

The orchestrator records decisions; it does not authorize itself. Never
self-approve a gate, never widen a scope through a tool adapter, and never
treat a preview as an authorized change. Preserve provenance and the exact
action hash across retries.

## Kriteria selesai

- [ ] State file validates against `workflow-state.schema.json`.
- [ ] Every completed action has provenance and an authorized decision (or is
      classed automatic).
- [ ] No pending external action is left un-reconciled.
- [ ] Completion names release criteria or the user's explicit stop.
- [ ] Next action or `none` is stated.

## References

- `references/workflow-contract.md` — durable control contract.
- `references/run-loop.md`, `references/stage-routing.md` — loop and routing.
- `references/human-decision-packet.md` — gated decision packet.
- `references/executable-runtime.md`, `references/state-and-provenance.md`.
- `references/evidence-agent-harness.md`, `references/tool-adapters.md`.
- `references/workflow-state.schema.json` — state contract.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/research-workflow-orchestrator/SKILL.md
- https://github.com/WenyuChiou/research-hub/blob/master/docs/workflow-runtime.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
