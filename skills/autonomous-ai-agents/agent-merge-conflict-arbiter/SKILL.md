---
name: agent-merge-conflict-arbiter
description: "Use when arbitrating a merge conflict between two agents."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [agents, git, merge-conflict, arbitration, multi-agent]
triggers: ["merge conflict between two agents", "parallel agents collide", "reconcile branch-a branch-b", "agent overwrote peer change", "merge-queue arbiter"]
dependencies: ["git", "repo checkout dengan merge tertahan", "kanban/PR body untuk intent"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["hermes-agent", "parallel-cell-swarm", "claude-code"]
---

# Agent Merge-Conflict Arbiter

Resolve a git merge conflict between two AGENTS' branches as an impartial third
party. Agents resolving conflicts against a peer's work reliably either
overwrite the peer or abandon their own change — they lack the peer's context
and are biased toward their own side. This skill is the fix: a neutral
reconciler that receives both diffs plus both sides' stated intents and
produces a merged result, like a merge-queue arbiter.

## When to use

- Two agent branches/worktrees collide during a parallel campaign (kanban
  engineering pipeline, parallel-PR wave, multi-worktree refactor).
- `git merge` or `git rebase` halts on conflicts between two agents' work and
  neither original agent should self-adjudicate.
- Two `delegate_task` workers touched the same file and both claim success.
- **Bukan untuk:** conflicts within a single agent's own work, trivial
  lockfile/generated-file conflicts (regenerate those instead), or ordinary
  human PR review.

## Prerequisites

- A repo checkout containing the halted merge, or the two branch names plus
  permission to run the merge yourself.
- Both sides' intent sources: kanban completion summaries (`terminal` running
  `hermes kanban show <task-id>`), PR bodies, or at minimum each branch's
  commit messages.
- The project's build/test command, if one exists.

## How to Run

**Standalone** — a human (or agent) invokes this skill inside the conflicted
repo: load the skill, then follow the Procedure top to bottom.

**Spawned neutral agent** — the preferred shape in multi-agent campaigns:

- `delegate_task`: spawn a subagent whose task message contains the repo path,
  both branch names, and both sides' intent summaries verbatim, plus an
  instruction to follow this skill.
- Kanban-native: create a reconciliation card assigned to a **third profile**
  (not either worker's profile) with BOTH conflicted cards linked as parents —
  `kanban_create(title="reconcile branch-a x branch-b", assignee="reconciler",
  parents=["t_a", "t_b"])`. The parent links carry both sides' completion
  summaries into the reconciler's context automatically; the card body should
  name the repo path and the two branches.

## Quick Reference

| Hunk class | Definition | Resolution |
|---|---|---|
| disjoint-intent | The two changes serve different goals and can coexist | Combine both |
| same-question-different-answer | Both sides answered one design question differently | Pick ONE per stated intents; surface the decision |
| superseded | One side's premise no longer holds after the other's change | Keep the surviving side; note why |

Impartiality contract: never favor the side that spawned you; touch ONLY
conflicted regions (no drive-by edits); every design-question pick must appear
explicitly in the hand-back summary.

## Langkah kerja

1. Baca kedua intent (ringkasan kanban / PR body / commit message) dan tulis ulang satu baris per sisi sebelum menyentuh berkas.
2. `git status` + `git diff --name-only --diff-filter=U` untuk daftar berkas konflik; catat branch dan commit masing-masing.
3. Per berkas, per hunk: klasifikasikan `disjoint-intent` / `same-question-different-answer` / `superseded`.
4. Selesaikan hunk sesuai kelas; untuk `same-question-different-answer` pilih satu jawaban dan catat alasannya di ringkasan.
5. Jalankan build/test proyek; perbaiki hanya kerusakan akibat resolusi, bukan tambahan lain.
6. Pastikan tidak ada penanda konflik (`<<<<<<<`, `=======`, `>>>>>>>`).
7. Tulis ringkasan serah terima: peta hunk → kelas → alasan, keputusan desain yang diambil, dan intent sisi yang kalah (eksplisit).

## Contoh

```bash
git status --short
git diff --name-only --diff-filter=U
git log --oneline -3 branch-a
git log --oneline -3 branch-b
# setelah resolusi
grep -rn "<<<<<<<" . --exclude-dir=.git || echo "no markers"
npm test
```

Ringkasan serah terima:

```text
src/router.ts  hunk 2  disjoint-intent        → gabung kedua route
src/config.ts  hunk 1  same-question-diff-ans → pilih timeout 30s (intent branch-a), branch-b 60s dicatat
src/auth.ts    hunk 3  superseded             → simpan side B (side A premise pindah ke middleware)
```

## Pitfalls

- **Self-favoring**: if you were spawned by one of the conflicting agents,
  you are structurally biased — state this and weigh the other side's intent
  deliberately. Prefer the third-profile shape so this never arises.
- **Splitting the difference** on a design collision produces a hybrid nobody
  designed; pick one answer and surface it.
- **Per-file classification**: files usually mix hunk classes; classifying a
  whole file as one class silently drops a disjoint change.
- **Drive-by edits** make the merge unreviewable and steal decisions from the
  original agents.
- **Missing intents**: commit messages alone can be thin; prefer kanban
  completion summaries or PR bodies. If neither side's intent is recoverable,
  escalate instead of guessing.
- **Repeat offenders**: repeated conflicts on the SAME file across rounds are
  a hotspot signal, not routine reconciliation work — flag it (e.g. a
  `hotspot: <path> — <reason>` kanban comment) so the orchestrator decomposes
  that file, rather than serially reconciling every new collision on it.

## Edge case

- Konflik di berkas generated/lockfile → regenerasi (`npm install`, `make gen`), jangan digabung manual.
- Kedua sisi mengubah skema/DB migration dengan nomor sama → pilih satu urutan, beri catatan migrasi.
- Build gagal karena kedua sisi sama-sama benar tetapi saling bergantung → naikkan ke manusia, jangan tambal di luar hunk.
- Reconciler tidak bisa mengakses intent sisi lain → eskalasi, jangan menebak.
- Merge sudah commit sebagian sebelumnya → reset ke state pra-merge yang tercatat sebelum mengulang.

## Kriteria selesai

- `git status` shows a clean tree on the target branch with a merge commit.
- No conflict markers remain (`search_files` pattern `<<<<<<<`).
- Build/tests pass; both sides' intents are demonstrably present or the
  dropped one is explicitly named in the summary.
- The hand-back summary enumerates every hunk with class and rationale.

## Detail references

- `references/procedure.md` — Procedure

## Sumber

- https://raw.githubusercontent.com/NousResearch/hermes-agent/refs/heads/main/optional-skills/autonomous-ai-agents/agent-merge-conflict-arbiter/SKILL.md
- https://camelai.com/blog/merge-parallel-sub-agent-edits-without-conflicts
- https://www.forasoft.com/blog/article/git-worktrees-parallel-ai-agents
