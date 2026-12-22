---
name: grok
description: "Use when delegating coding to xAI Grok Build CLI."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [grok, xai, cli, coding-agent, headless, acp]
triggers: ["Grok Build CLI", "grok -p", "xAI coding agent", "grok ACP", "GROK_HOME", "grok permissions"]
dependencies: ["grok CLI (instalasi resmi)", "auth xAI / XAI_API_KEY", "git", "pty untuk mode interaktif"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["codex", "claude-code", "blackbox", "openhands"]
---

# Grok Build CLI — Hermes Orchestration Guide

Delegate coding tasks to [Grok Build](https://docs.x.ai/build/overview) (xAI's
autonomous coding agent CLI, the `grok` command) via the Hermes terminal. Grok
can read files, write code, run shell commands, spawn subagents, and manage git
workflows. It runs three ways: an interactive TUI, **headless** (`-p`), and as
an **ACP agent** over JSON-RPC.

This is the third sibling to `codex` and `claude-code`. The orchestration
pattern is nearly identical — **prefer headless `-p` for one-shots**, use a PTY
for interactive sessions.

## When to use

- Delegasi tugas koding ke Grok Build CLI: fitur, refactor, perbaikan issue, review PR.
- Butuh mode headless `grok -p` untuk skrip/CI, atau sesi TUI dengan PTY saat butuh dialog interaktif.
- Menjalankan Grok sebagai agen ACP lewat JSON-RPC (stdio) dari harness lain.
- **Bukan untuk:** tugas satu baris yang selesai di shell Hermes, atau delegasi ke CLI lain (`codex`, `claude-code`, `blackbox`, `openhands`).

## Ringkas dari sumber

- `grok -p "<prompt>"` = mode headless untuk skrip/bot; flag `-p/--single` menerima prompt langsung.
- Izin dan sandbox dua hal terpisah: permission memutuskan tool call mana yang boleh jalan; sandbox membatasi apa yang boleh dilakukan call yang sudah disetujui (filesystem/jaringan).
- `GROK_HOME` (default `~/.grok`) menampung config, auth, sesi, skill, plugin, log; `XAI_API_KEY` dipakai bila tidak memakai login.

## PR Review Patterns

### Quick Review (Headless)

```
terminal(command="cd /path/to/repo && git diff main...feature-branch | grok --no-auto-update -p 'Review this diff for bugs, security issues, and style problems. Be thorough.'", timeout=120)
```

### Clone-to-temp Review (safe, no repo mutation)

```
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && gh pr checkout 42 && grok --no-auto-update -p 'Review the changes vs origin/main. Check bugs, security, race conditions, missing tests.'", pty=true, timeout=300)
```

### Post the review

```
terminal(command="gh pr comment 42 --body '<review text>'", workdir="/path/to/repo")
```

## Useful Subcommands & TUI Commands

| Command | Purpose |
|---------|---------|
| `grok` | Start the interactive TUI |
| `grok -p "query"` | Headless one-shot |
| `grok login` / `grok logout` | Sign in / out (SuperGrok / X Premium+ OAuth) |
| `grok inspect` | Show what Grok discovered in cwd: config sources, instructions, skills, plugins, hooks, MCP servers |
| `grok agent stdio` | Run as an ACP agent over JSON-RPC (for IDE/tool integration) |
| `grok update` | Update the CLI (needs the `x.ai` host; skip in automation) |

TUI slash commands (interactive only): `/model <name>`, `/always-approve`,
`/plan`, `/context`, `/compact`, `/resume`, `/sessions`, `/fork`, `/usage`,
`/quit`. `Shift+Tab` cycles session modes (including Plan mode, which blocks
write tools except the session plan file).

## Config (`~/.grok/config.toml`)

```toml
[cli]
auto_update = false          # skip background update checks persistently

[ui]
permission_mode = "ask"      # or "always-approve" to skip tool prompts by default

[models]
default = "grok-build-0.1"
```

Put global preferences in `~/.grok/config.toml` (not project-scoped
`.grok/config.toml`). `permission_mode` supersedes the legacy `approval_mode` /
`yolo = true` keys.

## Rules for Hermes Agents

1. **Prefer headless `-p`** for single tasks — cleanest integration, structured
   output via `--output-format json`.
2. **Always set `workdir`** (or `--cwd`) so Grok targets the right project.
3. **Pass `--no-auto-update`** in every automated invocation.
4. **Use `--always-approve` only when Grok should write autonomously**; omit it
   for read-only reviews and audits.
5. **Background long tasks** with `background=true, notify_on_complete=true` and
   monitor via the `process` tool.
6. **Use tmux for multi-turn interactive work** and monitor with
   `tmux capture-pane -t <session> -p -S -50`.
7. **Verify auth before relying on it** — check `~/.grok/auth.json` or run a
   cheap `grok -p "Say ok."` smoke test; don't assume Hermes' xAI auth carries
   over.
8. **Report results to the user** — summarize what Grok changed and what's left.

## Detail references
- `references/headless-deep-dive.md` — Headless Deep Dive
- `references/two-orchestration-modes.md` — Two Orchestration Modes

## Rujukan lanjutan

- `references/pitfalls-gotchas.md`
- `references/prerequisites.md`
- `references/read-only-audit-markdown-note-pattern.md`
- `references/parallel-issue-fixing-with-worktrees.md`

## Verifikasi

- `grok --version` lalu `grok -p "Say ok."` → balasan nyata, bukan error auth.
- `~/.grok/auth.json` ada (atau `XAI_API_KEY` terisi); `GROK_HOME` mengarah ke direktori yang benar bila dipindah.
- Setelah tugas koding: `git diff` memuat perubahan yang diminta dan test/build proyek lulus.

## Sumber

- https://docs.x.ai/build/features/permissions
- https://docs.x.ai/build/cli/headless-scripting
- https://docs.grok.com/build/settings/reference
- https://github.com/OpenCoven/coven/blob/main/docs/harnesses/grok-build.md
