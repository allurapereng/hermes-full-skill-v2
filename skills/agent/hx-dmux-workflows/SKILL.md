---
name: dmux-workflows
description: "Use when running parallel agent panes in dmux."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-ecc
tags: [agent, dmux, tmux, parallel, worktree, orchestration]
triggers: ["dmux", "parallel agent panes", "tmux agent session", "multi-agent split work", "git worktree per agent", "merge pane output"]
dependencies: ["tmux>=3.0", "node>=18", "git>=2.20", "dmux", "agent CLI (claude/codex/opencode)"]
metadata:
  hermes:
    category: agent
    related_skills: ["hx-agent-suite", "hx-agent-sort"]
---

# dmux-workflows

> Badan ECC dipertahankan; ditambah pengenalan CLI dmux terbaru (worktree per pane, shortcut, syarat) dari README upstream.

## When to use

- Memecah tugas besar menjadi beberapa sesi agen paralel di pane tmux.
- Butuh isolasi branch/worktree per tugas sebelum merge atau buka PR.
- Permintaan berbunyi "jalankan paralel", "pakai dmux", "multi-agent", atau "split this work".
- **Bukan untuk:** subagent dalam satu sesi (pakai `delegate_task` Hermes atau Task tool Claude Code), orkestrasi berurutan tanpa isolasi file, atau server fleet (pakai skill orkestrator/parallel cell).

## Langkah kerja

1. Cek prasyarat: `tmux -V` (≥3.0), `node -v` (≥18), `git --version` (≥2.20), dan satu CLI agen yang dikenal.
2. Pasang: `npm install -g dmux`; jalankan `dmux` dari root repo (atau `dmux` lalu `p` untuk proyek lain).
3. Tekan `n`: tulis prompt, pilih satu/lebih agen; dmux membuat pane + git worktree + branch sendiri.
4. Pantau: `j`/`Enter` untuk lompat pane, `m` untuk menu (Merge / Create GitHub PR), `f` untuk file browser worktree, `s` untuk provider.
5. Pecah tugas hanya untuk file/concern yang independen; untuk file yang beririsan, siapkan branch dasar terpisah.
6. Setelah pane selesai: review diff di worktree, merge/PR satu per satu, jalankan ulang test di main setelah merge.
7. Tutup pane (`x`) dan bersihkan worktree yang sudah di-merge (`git worktree prune`).

## dmux Workflows

Orchestrate parallel AI agent sessions using dmux, a tmux pane manager for agent harnesses.

### When to Activate

- Running multiple agent sessions in parallel
- Coordinating work across Claude Code, Codex, and other harnesses
- Complex tasks that benefit from divide-and-conquer parallelism
- User says "run in parallel", "split this work", "use dmux", or "multi-agent"

### What is dmux

dmux is a tmux-based orchestration tool that manages AI agent panes:
- Press `n` to create a new pane with a prompt
- Press `m` to merge pane output back to the main session
- Supports: Claude Code, Codex, OpenCode, Cline, Gemini, Qwen

**Install:** `npm install -g dmux` or see [github.com/standardagents/dmux](https://github.com/standardagents/dmux)

### Quick Start

```bash
# Start dmux session
dmux

# Create agent panes (press 'n' in dmux, then type prompt)
# Pane 1: "Implement the auth middleware in src/auth/"
# Pane 2: "Write tests for the user service"
# Pane 3: "Update API documentation"

# Each pane runs its own agent session
# Press 'm' to merge results back
```

### Workflow Patterns

#### Pattern 1: Research + Implement

Split research and implementation into parallel tracks:

```
Pane 1 (Research): "Research best practices for rate limiting in Node.js.
  Check current libraries, compare approaches, and write findings to
  /tmp/rate-limit-research.md"

Pane 2 (Implement): "Implement rate limiting middleware for our Express API.
  Start with a basic token bucket, we'll refine after research completes."

# After Pane 1 completes, merge findings into Pane 2's context
```

#### Pattern 2: Multi-File Feature

Parallelize work across independent files:

```
Pane 1: "Create the database schema and migrations for the billing feature"
Pane 2: "Build the billing API endpoints in src/api/billing/"
Pane 3: "Create the billing dashboard UI components"

# Merge all, then do integration in main pane
```

#### Pattern 3: Test + Fix Loop

Run tests in one pane, fix in another:

```
Pane 1 (Watcher): "Run the test suite in watch mode. When tests fail,
  summarize the failures."

Pane 2 (Fixer): "Fix failing tests based on the error output from pane 1"
```

#### Pattern 4: Cross-Harness

Use different AI tools for different tasks:

```
Pane 1 (Claude Code): "Review the security of the auth module"
Pane 2 (Codex): "Refactor the utility functions for performance"
Pane 3 (Claude Code): "Write E2E tests for the checkout flow"
```

#### Pattern 5: Code Review Pipeline

Parallel review perspectives:

```
Pane 1: "Review src/api/ for security vulnerabilities"
Pane 2: "Review src/api/ for performance issues"
Pane 3: "Review src/api/ for test coverage gaps"

# Merge all reviews into a single report
```

### Best Practices

1. **Independent tasks only.** Don't parallelize tasks that depend on each other's output.
2. **Clear boundaries.** Each pane should work on distinct files or concerns.
3. **Merge strategically.** Review pane output before merging to avoid conflicts.
4. **Use git worktrees.** For file-conflict-prone work, use separate worktrees per pane.
5. **Resource awareness.** Each pane uses API tokens — keep total panes under 5-6.

### Git Worktree Integration

For tasks that touch overlapping files:

```bash
# Create worktrees for isolation
git worktree add ../feature-auth feat/auth
git worktree add ../feature-billing feat/billing

# Run agents in separate worktrees
# Pane 1: cd ../feature-auth && claude
# Pane 2: cd ../feature-billing && claude

# Merge branches when done
git merge feat/auth
git merge feat/billing
```

### Complementary Tools

| Tool | What It Does | When to Use |
|------|-------------|-------------|
| **dmux** | tmux pane management for agents | Parallel agent sessions |
| **Superset** | Terminal IDE for 10+ parallel agents | Large-scale orchestration |
| **Claude Code Task tool** | In-process subagent spawning | Programmatic parallelism within a session |
| **Codex multi-agent** | Built-in agent roles | Codex-specific parallel work |

### Troubleshooting

- **Pane not responding:** Check if the agent session is waiting for input. Use `m` to read output.
- **Merge conflicts:** Use git worktrees to isolate file changes per pane.
- **High token usage:** Reduce number of parallel panes. Each pane is a full agent session.
- **tmux not found:** Install with `brew install tmux` (macOS) or `apt install tmux` (Linux).

## Contoh

```bash
npm install -g dmux
cd ~/proj && dmux
# n -> "Implement auth middleware di src/auth/"   (agen: claude)
# n -> "Tulis test user service"                  (agen: codex)
# m -> Merge atau Create GitHub PR
```

Isolasi manual bila tidak memakai dmux: `git worktree add ../feature-auth -b feat/auth` lalu jalankan agen di tiap direktori.

## Edge case

| Gejala | Penanganan |
|---|---|
| `tmux: command not found` | `apt install tmux` (Linux) / `brew install tmux` (macOS); cek versi ≥3.0. |
| Pane tidak merespons | Sesi agen menunggu input/approval; buka pane (`j`) dan baca output, jangan kirim prompt ulang. |
| Merge conflict | Worktree per pane seharusnya mencegahnya; kalau tetap terjadi, merge berurutan dan selesaikan di main. |
| Token tinggi | Tiap pane = sesi agen penuh; batasi total pane 5–6 dan matikan pane yang selesai. |
| npmjs 403/registry internal | Pakai mirror/registry yang diizinkan atau pasang dari repo; jangan salin paket acak. |
| Pane hilang setelah sesi tutup | dmux menyimpan state terminal; jalankan `dmux` lagi di repo yang sama untuk memulihkan. |

## Guardrail

- Hanya paralelkan tugas yang independen — jangan bagi tugas yang saling menunggu output.
- Batas 5–6 pane aktif; ini bukan gratisan token.
- Review diff tiap worktree sebelum merge; auto-commit bukan pengganti review.
- Jangan menjalankan dua agen di file yang sama tanpa worktree terpisah.

## Kriteria selesai

- [ ] Setiap pane punya branch/worktree terpisah yang terlihat di `git worktree list`.
- [ ] Hasil tiap pane di-merge atau di-PR, dan test di main tetap lolos.
- [ ] Worktree yang selesai sudah dibersihkan/di-prune.

## Sumber

- https://raw.githubusercontent.com/affaan-m/ECC/main/.agents/skills/dmux-workflows/SKILL.md — SKILL.md ECC asal
- https://raw.githubusercontent.com/standardagents/dmux/main/README.md — README dmux — worktree, shortcut, prasyarat
- https://www.npmjs.com/package/dmux — Halaman npm (diakses, HTTP 403 — tidak dipakai sebagai isi)
