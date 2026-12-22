---
name: task-archive
description: "Use when saving task plans, decisions and verification."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Task archive (checkpoint-first, in-repo)

Simpan rencana, keputusan, sesi, dan bukti verifikasi per tugas ke `.agent-archive/` di root
repositori supaya sesi agen berikutnya mulai dari fakta, bukan ingatan.

## When to use

- A multi-session task needs durable handoff: goals, plan, progress, decisions, and evidence
  survive a context reset or a different agent.
- The user asks "simpan rencana/keputusan ini", "catat progres", or returns to a task started in
  an earlier session and asks what happened.
- You need to attach test reports, logs, or screenshots as evidence under a task folder and keep
  links valid.
- Bukan untuk: tanya-jawab sekali lewat, lookup read-only, tweak satu baris, atau obrolan
  eksplorasi yang berhenti sebelum ada rencana; merekonstruksi ringkasan dari transkrip sesi
  lama setelah kejadian (pakai `deja-handoff`).

## Alur

Isi `TASK.md` selalu mengikuti enam bagian ini:

- **Goals and Constraints**: Background, goal, in-scope and out-of-scope items, behavior contracts, and acceptance criteria.
- **Context and Findings**: Relevant modules, real call paths, entry points, and verified issues with evidence. Separate verified facts, guesses, and open questions.
- **Detailed Plan**: Actionable design, execution flow, interfaces, error handling, and trade-offs. Never write vague lines like "follow the earlier plan".
- **Approvals and Execution Plan**: Separate what the user already approved, what still needs approval, and agent suggestions, plus ordered steps and stage checks.
- **Progress and Verification**: Done, in-progress, and next-up items; touched files and VCS state; test results with scope; blockers and dead ends already ruled out.
- **Handoff Guide**: Next concrete step, prerequisites, gotchas, and exact commands to reproduce, run, and verify.

Langkah kerja:

1. Read `TASK.md` and `CHANGELOG.md` of the existing task, if any.
2. Check live workspace files, build/test results, and VCS state to see what actually landed before
   the last session stopped.
3. Prerequisites: Python 3.8+ standard library only; no network, no accounts.
4. Language Policy: choose `--lang` once and pass it consistently to every subcommand.
5. Archive Root and Scope: default `.agent-archive/` at repo root; override with `--root`.
6. Write milestones: plan approved/changed → update `TASK.md` + `CHANGELOG.md`; stage finishes or
   tests pass → update progress and copy reports/logs/screenshots into `evidence/` immediately.

## Aturan kerja

- Use an existing archive when prior project decisions are relevant and the user has authorized access to that task.
- Skip for quick one-off Q&A, simple read-only lookups, one-line tweaks, or short exploratory chats dropped before a real plan forms.
- Use `deja-handoff` instead when reconstructing a brief from past local agent session transcripts after the fact rather than maintaining an ongoing milestone archive inside the repository.
- **Runtime**: Python 3.8+ (standard library only; no third-party packages or `pip install` required). Use `python3` or `py -3` if needed on the host.
- **CLI path**: Run `<skill directory>/scripts/task_archive.py`, where `<skill directory>` is the folder containing this `SKILL.md`.
- **Network / accounts**: None. The CLI performs local filesystem reads and writes only.
- **Pass `--lang` consistently** (built-in: en, zh, zh-tw, ja, ko, es, fr, de, pt, ru).
- **Default root**: `.agent-archive/` at the repository root. If project instructions specify another path, pass it via `--root`.
- **What stays outside the archive**: scratch notes, temporary scripts, and one-off review patches or diff HTML files belong in the OS temp folder, not in `.agent-archive/`.
- Assistant chat artifact panes are only for in-chat display; write anything worth keeping back into the task folder.
- Do not copy raw conversation transcripts into the archive; record only short session pointers and milestone summaries in `SESSIONS.md`.
- Keep `.agent-archive/` out of version control unless the user explicitly asks to commit it.
- **If your client exposes a session/conversation ID**: Pass it with `--session-id`.

## Perintah kunci

```bash
S=/root/.hermes/skills/software-development/task-archive/scripts/task_archive.py

# buat tugas baru (folder YYYYMMDD_slug)
python3 -B "$S" init --root .agent-archive --lang en --slug "short-topic" \
  --title "Short descriptive task title" --module "Core" --status draft \
  --ref "PR#42" --summary "One-sentence goal and current state" --agent "Codex"

# kumpulkan bukti (laporan/screenshot) ke evidence/
python3 -B "$S" collect --root .agent-archive --task 20261221_short-topic \
  --from reports/pytest.txt --kind report

# satu panggilan: status + changelog + sesi + header + index
python3 -B "$S" checkpoint --root .agent-archive --task 20261221_short-topic \
  --status in_progress --change-title "Fix parser" \
  --change-summary "Handle empty input" --verification "pytest -q: 12 passed"

# cari arsip
python3 -B "$S" search "keyword" --root ".agent-archive"
python3 -B "$S" search --ref "PR#42" --root ".agent-archive"
python3 -B "$S" search --module "UI" --status in_progress --root ".agent-archive"

# audit + regenerasi index
python3 -B "$S" doctor --root .agent-archive --strict
python3 -B "$S" index --root .agent-archive
```

Subcommand lain: `log-session`, `log-change`, `set-status`, `setup-rules` (2 baris aturan recall di
`AGENTS.md` / `CLAUDE.md` / `.mdc`). Semua menerima `--root`, `--lang`, `--date`.

## Struktur arsip

```
.agent-archive/
├── config.json                 # Optional repo defaults (lang, stale_days, locale overrides)
├── INDEX.md                    # Auto-generated overview grouped by status
└── tasks/
    └── YYYYMMDD_<slug>/
        ├── meta.json           # Source of truth for indexing and session list
        ├── TASK.md             # Living handoff doc (auto-synced header + 6 sections)
        ├── CHANGELOG.md        # Revisions, review fixes, and key decisions
        ├── SESSIONS.md         # Session index (manual notes below end marker are kept)
        └── evidence/           # Saved verification files (referenced via relative links)
            ├── reports/        # Test reports, build/verification logs, JSON outputs
            └── screenshots/    # Verification screenshots and visual comparisons
```

## Jebakan

- **Archive notes are historical records, not live truth.** Never assume a task or fix is still
  valid without checking current workspace files, tests, and VCS status.
- **`--lang` harus konsisten.** Init `--lang en` lalu `checkpoint --lang zh` membuat dokumen
  mendua; tetapkan di `config.json`.
- **Link ke folder temp akan ditandai `doctor`.** Salin file ke `evidence/` lewat `collect`, jangan
  tempel path `/tmp/...` di `TASK.md`.
- **`--task` memakai nama folder, bukan slug bebas.** Ambil dari output `TASK_DIR` atau
  `ls .agent-archive/tasks`.
- **Jangan commit `.agent-archive/` tanpa diminta** — ini catatan kerja, bukan kode produk.
- **`doctor --strict` keluar 1 bila ada temuan.** Jangan pakai `set -e` di skrip yang memanggilnya
  tanpa menangani exit code itu.
- **`--overwrite` di `collect` menimpa bukti lama**; pakai `--name` bila dua laporan berbeda.

## Rujukan

- references/asli.md
- scripts/task_archive.py

## Sumber

- https://agentskills.io/specification
- https://github.com/NousResearch/hermes-agent
- https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills
- https://www.atlassian.com/agile/product-management/requirements

## Verifikasi

- Jalankan `init` di direktori uji, lalu `doctor --root .agent-archive --strict`; hasil nyata yang
  diharapkan: `SCANNED_TASKS=1` dan `FINDINGS=0`, exit 0.
- Jalankan `checkpoint` dan pastikan `HEADER_SYNCED=True`, `LINK_ISSUES=0`, dan file muncul di
  `evidence/reports/`.
- Uji kasus salah: `search --status in_progress` pada tugas `done` harus 0 match.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
