---
name: claude-code
description: "Use when delegating feature work to the Claude Code CLI."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [claude-code, cli, coding-agent, delegation, anthropic]
triggers: ["Claude Code CLI", "claude -p headless", "delegate feature to Claude Code", "CLAUDE.md settings permissions", "claude auth login", "spawn subagent claude code"]
dependencies: ["npm @anthropic-ai/claude-code", "auth (OAuth atau ANTHROPIC_API_KEY)", "git"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["codex", "openhands", "blackbox", "grok"]
---

# Claude Code — Hermes Orchestration Guide

Delegate coding tasks to [Claude Code](https://code.claude.com/docs/en/cli-reference) (Anthropic's autonomous coding agent CLI) via the Hermes terminal. Claude Code v2.x can read files, write code, run shell commands, spawn subagents, and manage git workflows autonomously.

## When to use

- Fitur/perbaikan multi-berkas yang cocok didelegasikan ke CLI coding agent dengan sesi terminal sendiri.
- Butuh mode headless (`claude -p`) untuk skrip/CI, atau sesi interaktif dengan `--resume`/`-c`.
- Mengerjakan PR: cabang, commit, push, review — dengan izin yang diatur di `settings.json`.
- **Bukan untuk:** tugas satu baris yang selesai di shell Hermes, riset/penulisan dokumen tanpa kode, atau delegasi ke model lain (pakai `codex`, `grok`, `openhands`, `blackbox`).

## Prerequisites

- **Install:** `npm install -g @anthropic-ai/claude-code`
- **Auth:** run `claude` once to log in (browser OAuth for Pro/Max, or set `ANTHROPIC_API_KEY`)
- **Console auth:** `claude auth login --console` for API key billing
- **SSO auth:** `claude auth login --sso` for Enterprise
- **Check status:** `claude auth status` (JSON) or `claude auth status --text` (human-readable)
- **Health check:** `claude doctor` — checks auto-updater and installation health
- **Version check:** `claude --version` (requires v2.x+)
- **Update:** `claude update` or `claude upgrade`

## Settings & Configuration

### Settings Hierarchy (highest to lowest priority)

1. **CLI flags** — override everything
2. **Local project:** `.claude/settings.local.json` (personal, gitignored)
3. **Project:** `.claude/settings.json` (shared, git-tracked)
4. **User:** `~/.claude/settings.json` (global)

### Permissions in Settings

```json
{
  "permissions": {
    "allow": ["Bash(npm run lint:*)", "WebSearch", "Read"],
    "ask": ["Write(*.ts)", "Bash(git push*)"],
    "deny": ["Read(.env)", "Bash(rm -rf *)"]
  }
}
```

### Memory Files (CLAUDE.md) Hierarchy

1. **Global:** `~/.claude/CLAUDE.md` — applies to all projects
2. **Project:** `./CLAUDE.md` — project-specific context (git-tracked)
3. **Local:** `.claude/CLAUDE.local.md` — personal project overrides (gitignored)

Use the `#` prefix in interactive mode to quickly add to memory: `# Always use 2-space indentation`.

## CLAUDE.md — Project Context File

Claude Code auto-loads `CLAUDE.md` from the project root. Use it to persist project context:

```markdown
# Project: My API

## Architecture
- FastAPI backend with SQLAlchemy ORM
- PostgreSQL database, Redis cache
- pytest for testing with 90% coverage target

## Key Commands
- `make test` — run full test suite
- `make lint` — ruff + mypy
- `make dev` — start dev server on :8000

## Environment Variables
```

| Variable | Effect |
|----------|--------|
| `ANTHROPIC_API_KEY` | API key for authentication (alternative to OAuth) |
| `CLAUDE_CODE_EFFORT_LEVEL` | Default effort: `low`, `medium`, `high`, `max`, or `auto` |
| `MAX_THINKING_TOKENS` | Cap thinking tokens (set to `0` to disable thinking entirely) |
| `MAX_MCP_OUTPUT_TOKENS` | Cap output from MCP servers (default varies; set e.g., `50000`) |
| `CLAUDE_CODE_NO_FLICKER=1` | Enable alt-screen rendering to eliminate terminal flicker |
| `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` | Strip credentials from sub-processes for security |

## Langkah kerja

1. Cek pemasangan dan auth: `claude --version` (v2+), `claude auth status`, `claude doctor`.
2. Tulis `CLAUDE.md` minimal: arsitektur, perintah kunci (`make test`/`lint`), aturan gaya. Ini menghemat banyak bolak-balik.
3. Atur izin di `.claude/settings.json` proyek: `allow` untuk perintah aman, `ask` untuk push, `deny` untuk `.env`/`rm -rf`.
4. Pilih mode:
   - headless/CI: `claude -p "..." --allowedTools "Read,Edit,Bash"` (opsional `--output-format stream-json`);
   - interaktif: `claude` lalu kerja dalam sesi, atau `claude "query"`.
5. Untuk sesi panjang: `-c` (lanjutkan percakapan terakhir) atau `-r` (resume sesi tertentu).
6. Batasi lingkup: satu tugas per panggilan, sebutkan berkas/perintah uji yang wajib dijalankan.
7. Verifikasi hasil di repo Hermes: `git diff`, jalankan test, baca keluaran — jangan percaya klaim selesai dari CLI.
8. Untuk sesi interaktif yang butuh dialog TUI, baca `references/pty-dialog-handling-critical-for-interactive.md` sebelum memakai PTY.

## Contoh

```bash
# headless, izin dibatasi
claude -p "Fix the failing test in tests/test_auth.py; run pytest -q" \
  --allowedTools "Read,Edit,Bash"

# pipa konten
cat logs.txt | claude -p "summarize errors"

# lanjutkan sesi terakhir di direktori ini
claude -c -p "check for type errors"

# cek auth + versi
claude auth status --text && claude --version
```

## Edge case

- Auth gagal di server tanpa browser → `claude auth login --console` atau set `ANTHROPIC_API_KEY` di env.
- `claude doctor` melaporkan auto-updater rusak → `claude update`; bila tetap gagal, pasang ulang via npm.
- Mode headless mengabaikan prompt izin → `--allowedTools` wajib eksplisit; jangan longgarkan `permissions.deny`.
- Sesi interaktif menggantung di dialog → perlu penanganan PTY (lihat referensi), jangan kirim newline buta.
- Repo dengan `CLAUDE.md` besar → ringkas; konteks berlebih menaikkan biaya dan menurunkan fokus.
- Dua instance di repo yang sama → pakai worktree terpisah (`references/parallel-claude-instances.md`).

## Kriteria selesai

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Perubahan diverifikasi lewat `git diff` + test, bukan klaim CLI.
- Izin tertulis di settings; tidak ada akses ke `.env`/rahasia.

## Detail references

- `references/complete-cli-flags-reference.md` — Complete CLI Flags Reference
- `references/print-mode-deep-dive.md` — Print Mode Deep Dive
- `references/interactive-session-slash-commands.md` — Interactive Session: Slash Commands
- `references/two-orchestration-modes.md` — Two Orchestration Modes
- `references/pty-dialog-handling-critical-for-interactive.md` — PTY Dialog Handling (CRITICAL for Interactive Mode)
- `references/hooks-automation-on-events.md` — Hooks — Automation on Events
- `references/pitfalls-gotchas.md` — Pitfalls & Gotchas
- `references/mcp-integration.md` — MCP Integration

## Rujukan lanjutan

- `references/interactive-session-keyboard-shortcuts.md`
- `references/cli-subcommands.md`
- `references/pr-review-pattern.md`
- `references/custom-subagents.md`
- `references/cost-performance-tips.md`
- `references/code-standards.md`
- `references/parallel-claude-instances.md`
- `references/rules-for-hermes-agents.md`
- `references/monitoring-interactive-sessions.md`

## Sumber

- https://code.claude.com/docs/en/cli-reference
- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/settings-reference
