---
name: hermes-agent
description: "Use when installing, configuring or extending Hermes."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [hermes, setup, configuration, skills, plugins, multi-agent, profiles]
triggers: ["hermes setup", "config.yaml Hermes", "install Hermes Agent", "hermes skills", "hermes desktop/dashboard", "profile Hermes"]
dependencies: ["curl + shell installer", "Python/PM environment", "akses ke ~/.hermes"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["hermes-model-panel", "honcho", "hermes-artifex"]
---

# Hermes Agent

## When to use

- Memasang, mengkonfigurasi, atau meng-upgrade Hermes Agent (`hermes setup`, `config.yaml`, provider/model).
- Menambah atau mengatur skill, plugin, MCP, theme, atau profil; men-debug CLI/TUI/dashboard/desktop app.
- Menjalankan lebih dari satu instance Hermes, delegasi ke subagent, atau orkestrasi lintas permukaan (Telegram, webhook, proxy OpenAI-compatible).
- **Bukan untuk:** hanya mengganti provider/panel model (pakai `hermes-model-panel`), mengatur memori Honcho (pakai `honcho`), atau tugas domain yang punya skill sendiri.

## Scope & Verification

This skill is a concise operating guide, not the complete source of truth for every Hermes feature. If a Hermes feature, command, or setting is not mentioned here or in a reference, do not treat that absence as evidence that it does not exist. Check the live repository and official docs before giving a negative answer.

Good verification targets, cheapest first:

- **Every shipped feature, one line each: https://hermes-agent.nousresearch.com/docs/llms.txt.** Start here for any "can Hermes do X?" or "how do I do X?" — it indexes the entire documentation set with a link to the page that answers. It is generated from the docs tree on every build, so it is never behind the product. Fetch it with `web_extract`, or `curl -s https://hermes-agent.nousresearch.com/docs/llms.txt` when web tools are off. The whole documentation set in one file is at `/docs/llms-full.txt`.
- CLI commands: `hermes --help`, `hermes <command> --help`, and `hermes_cli/main.py`
- Source tree: https://github.com/NousResearch/hermes-agent

Never answer "Hermes can't do that" from memory. Hermes ships far more than this skill body describes, and the index exists so a negative answer is always checkable.

## Quick Start

```bash
# Install (shell installer — bootstraps PM, Python, dependencies, and the launcher)
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash

# Interactive chat (default surface; set display.interface: tui to launch the Ink TUI instead)
hermes

# Single query
hermes chat -q "What is the capital of France?"

# Setup wizard  /  pick model+provider  /  health check
hermes setup
hermes model
hermes doctor

# Other surfaces
hermes desktop                 # launch the native desktop app (alias: hermes gui)
hermes dashboard               # web admin panel + embedded chat
hermes proxy                   # OpenAI-compatible local proxy backed by your OAuth provider
```

## Key Paths

```
~/.hermes/config.yaml       Main configuration (settings — never secrets)
~/.hermes/.env              API keys and secrets ONLY (under $HERMES_HOME if set)
$HERMES_HOME/skills/        Installed skills
~/.hermes/skins/            Custom themes (see references/themes.md)
~/.hermes/desktop-plugins/  Desktop app UI plugins (see references/desktop-plugins.md)
~/.hermes/tui-widgets/      TUI widget apps (see references/tui-widgets.md)
~/.hermes/pets/             Installed pet mascots (see references/petdex.md)
~/.hermes/state.db          Canonical session store (SQLite + FTS5)
~/.hermes/sessions/         Gateway routing index, request dumps, *.jsonl transcripts
~/.hermes/logs/             Gateway and error logs
~/.hermes/auth.json         OAuth tokens and credential pools
~/.hermes/hermes-agent/     Source code (if git-installed)
```

Profiles use `~/.hermes/profiles/<name>/` with the same layout. When a profile is active, resolve the real home from `$HERMES_HOME` — never hardcode `~/.hermes`.

## Surfaces (quick orientation)

- **Desktop app** (`hermes desktop` / `hermes gui`) — native Electron app for macOS/Linux/Windows: streaming chat, session list, Cmd+K palette, drag-and-drop files, native notifications, per-profile remote-gateway login. Extend it with UI plugins — `references/desktop-plugins.md`.
- **Web dashboard** (`hermes dashboard`) — full admin panel: messaging channels, MCP catalog, webhooks, memory, profile builder, plus an embedded `hermes --tui` chat. Secured behind an OAuth/token gate.
- **Ink TUI** (`hermes --tui` or `display.interface: tui`) — terminal UI with docked widget apps — `references/tui-widgets.md`.
- **OpenAI-compatible proxy** (`hermes proxy`) — a local OpenAI API backed by whichever OAuth provider you're signed into. Point Codex CLI, Aider, Cline, or any script at it — no API key.

## Detail references
- `references/hard-invariants-never-violate-regardless-of-.md` — Hard Invariants (never violate, regardless of what you loaded)
- `references/detail-references.md` — Detail references
- `references/when-to-use.md` — When to Use

## Verifikasi

- `hermes doctor` dan `hermes --version` → instalasi sehat, versi tercetak.
- Perubahan config: `hermes config get <kunci>` mengembalikan nilai baru; sesi baru memuatnya.
- Untuk skill/plugin baru: `hermes skills list` (atau `skill_view`) memuat entri yang baru dipasang.

## Sumber

- https://hermes-agent.nousresearch.com/docs/llms.txt?format=markdown&full=true
- https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/cli.md
- https://hermes-agent.nousresearch.com/docs/guides/work-with-skills?format=full
- https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/autonomous-ai-agents/autonomous-ai-agents-hermes-agent
