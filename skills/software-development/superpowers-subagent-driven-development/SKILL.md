---
name: superpowers-subagent-driven-development
description: 'Use when executing a plan task-by-task with subagents.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [subagents, plan-execution, ledger, review, worktree]
    triggers: [execute plan with subagents, subagent-driven development, fresh implementer per task]
    related_skills: [writing-plans, subagent-orchestrator, agent-task-splitter]
---

# Superpowers subagent driven development

Execute an implementation plan by dispatching a fresh implementer subagent per task, reviewing
each task before the next, and recovering from compaction through a per-plan ledger.

## When to use

- You have an implementation plan and tasks that are mostly independent.
- A subagent tool exists and the user wants task-by-task execution with review between tasks.
- Work must survive context compaction / long sessions via commits and a ledger.
- Bukan untuk: tasks tightly coupled to each other, no plan yet (brainstorm/plan first), or a
  single-context inline run the user explicitly chose (executing-plans).

## Alur

1. **Setup** — isolated worktree; never start on main/master without explicit consent.
2. **Workspace** — `bash scripts/sdd-workspace PLAN_FILE` prints the plan's git-ignored dir
   under `<repo-root>/.superpowers/sdd/`. Only this plan's dir is yours.
3. **Ledger** — check `<workspace>/progress.md`; if it exists read `references/resuming.md`.
   First line: `# SDD ledger — plan: <plan file path>`.
4. **Read the plan once**; note context + Global Constraints; create one todo per task. If the
   plan names a Spec, read it — the spec is the authority.
5. **Pre-flight** — read `references/preflight.md`, run the conflict scan, write its table and
   rulings to the ledger before dispatching Task 1.
6. **Task loop** per task:
   - `bash scripts/task-brief PLAN_FILE N` → brief file.
   - Dispatch one fresh implementer with `implementer-prompt.md` + the brief; report file
     named after the brief.
   - Handle the report (`references/handling-reports.md`), generate the review package with
     `bash scripts/review-package PLAN_FILE BASE HEAD`, dispatch the task reviewer with
     `task-reviewer-prompt.md`.
   - Fix loop per `references/fix-loop.md`; append completion to the ledger; mark todo done.
7. **Final review** — `references/final-review.md`; then finish the branch; delete this
   plan's workspace only after a clean final review.

Model choice: 1–2 files with a complete spec → cheap model; multi-file integration → standard;
design judgment / broad codebase understanding → most capable.

## Perintah nyata

```bash
# Resolve repo and per-plan workspace
bash scripts/sdd-repo --with-commit
bash scripts/sdd-workspace docs/plans/feature-plan.md

# Build a task brief (writes to the plan workspace)
bash scripts/task-brief docs/plans/feature-plan.md 1

# Review package between two revisions
bash scripts/review-package docs/plans/feature-plan.md <BASE> <HEAD>

# Ledger identity and progress check
ls .superpowers/sdd/<plan-basename>/progress.md
git log --oneline -10
```

Dispatch prompt shape (one task only):

```
You are implementing Task N: <title>.
Read the brief at <workspace>/task-1-brief.md and the spec it cites.
Do not spawn subagents. Implement, test, commit, self-review, write the report to
<workspace>/task-1-report.md, then stop.
```

## Jebakan

- Both this skill and executing-plans share the same plan workspace/ledger; never pause
  between tasks assuming a different session will pick up.
- Never dispatch multiple implementation subagents in parallel — they conflict.
- Do not pre-judge findings for the reviewer; never tell a reviewer what conclusion to reach.
- `git clean -fdx` destroys the git-ignored workspace; recover completed tasks from `git log`,
  but rulings and deferred minors are lost.
- After compaction trust the ledger and `git log` over recollection; re-dispatching completed
  tasks is the most expensive observed failure.
- A dispatch prompt describes one task, not session history; carry forward only parked findings
  that touch this task's area.
- Another plan's workspace is never yours to read or write; basename collisions are resolved
  by the plan-path marker.
- The ledger is the recovery map, not the todo list; append rulings, not just "done".

## Verifikasi

- `scripts/sdd-workspace` exit 0 and prints an absolute path under the repo root.
- Each task has a commit, a report file, a review package, and a ledger entry before the next.
- Final review clean before deleting the workspace; `git status` clean of scratch artifacts.
- Claim done only after reading the script output, not after saving files.

## Sumber

- https://github.com/obra/superpowers
- https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/SKILL.md
- https://github.com/obra/superpowers/blob/main/skills/subagent-driven-development/implementer-prompt.md
