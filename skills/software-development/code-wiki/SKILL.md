---
name: code-wiki
description: "Use when a repo needs wiki docs plus Mermaid diagrams."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [documentation, wiki, mermaid, architecture, codebase]
triggers: ["bikin wiki repo", "docs arsitektur + diagram Mermaid", "peta modul codebase", "code-wiki / .codewiki-state.json"]
dependencies: ["git", "read_file/search_files/write_file", "pygount opsional"]
metadata:
  hermes:
    category: software-development
    related_skills: [codebase-inspection, architecture-diagram]
---

# code-wiki

Generate a full wiki for any codebase — overview, architecture, per-module deep-dives, Mermaid class and sequence diagrams. Inspired by Google CodeWiki, but works on local repos, private repos, and any language. Uses only existing Hermes tools (`terminal`, `read_file`, `search_files`, `write_file`); no Docker, no external services, no extra dependencies.

## When to use

- Operator minta "wiki untuk repo ini", dokumentasi arsitektur, atau diagram Mermaid dari codebase (lokal maupun URL GitHub).
- Codebase asing perlu dipetakan: entry point, module map, alur data, dependensi antar modul.
- Perlu regenerasi wiki setelah commit baru (`.codewiki-state.json` sudah ada, SHA berubah).

Bukan untuk: narasi strategis "kenapa" (bukan dokumentasi referensi); wiki notes pribadi (pakai `obsidian`/`llm-wiki`); sekadar menghitung LOC (pakai `codebase-inspection`).

## Perintah nyata

```bash
# target + SHA
REPO_SHA=$(git rev-parse HEAD 2>/dev/null || echo "uncommitted")
REPO_NAME=$(basename "$PWD")
OUTPUT_DIR="$HOME/.hermes/wikis/$REPO_NAME"
mkdir -p "$OUTPUT_DIR/modules" "$OUTPUT_DIR/diagrams"

# inventaris cepat (entry point, jumlah berkas, bahasa)
git ls-files | wc -l
git ls-files | head -50
pygount --format=summary . 2>/dev/null | head -20

# regenerasi hanya modul yang berubah
git diff --name-only <old-sha> HEAD
```


## Prerequisites

- No env vars required.
- `git` on PATH for repo SHA tracking and remote clones.
- Optional: `pygount` for language-breakdown stats (see the `codebase-inspection` skill).

## How to Run

Invoke through the `terminal` tool from the target repo's root, then use `read_file` / `search_files` / `write_file` to produce the wiki. Default output location is `~/.hermes/wikis/<repo-name>/`. Only write into the repo (`docs/wiki/`) when the user explicitly requests it.

## Key Concepts

- **<Concept 1>** — <one line>
- **<Concept 2>** — <one line>

## Entry Points

- [`path/to/main.py`](<link>) — <what runs when you start it>
- [`path/to/cli.py`](<link>) — <CLI surface>

## High-Level Architecture

<2-3 sentences. Detail goes in architecture.md.>

See [architecture.md](architecture.md).

## Module Map

| Module | Purpose |
|---|---|
| [`<module>`](modules/<module>.md) | <one-line purpose> |

## Getting Started

See [getting-started.md](getting-started.md).
````

For link targets in local mode use relative paths. For cloned repos use `https://github.com/<owner>/<repo>/blob/<sha>/<path>` so links survive future commits.

### 5. Write `architecture.md`

````markdown
# Architecture

<2-3 paragraphs: shape of the system. What talks to what. Where data enters,
where it exits, where state lives.>

## Components

- **<Component>** — <1-2 sentences>. See [`modules/<module>.md`](modules/<module>.md).

## System Diagram

```mermaid
flowchart TD
    User([User]) --> Entry[Entry Point]
    Entry --> Core[Core Engine]
    Core --> StorageA[(Database)]
    Core --> ExternalAPI{{External API}}
```

## Data Flow

1. **<Step>** — [`<file>`](<link>)
2. **<Step>** — [`<file>`](<link>)

## Responsibilities

- <bullet>

## Key Files

- [`<module>/<file>`](<link>) — <what it does>

## Public API

<Functions/classes/constants other code uses. Group related items. Show
signatures, not full implementations.>

## Internal Structure

<How the module is organized internally. State management.>

## Dependencies

- **Used by:** <other modules>
- **Uses:** <other modules + external libs>

## Notable Patterns / Gotchas

- <Anything non-obvious>
````

### 7. Write `diagrams/class-diagram.md`

Pick the 5–10 most important classes/types. `read_file` them, then write:

````markdown
# Class Diagram

## Core Types

```mermaid
classDiagram
    class Agent {
        +string name
        +list~Tool~ tools
        +chat(message) string
    }
    class Tool {
        <<interface>>
        +name string
        +execute(args) any
    }
    Agent --> Tool : uses
    Tool <|-- TerminalTool
    Tool <|-- WebTool
```

## Notes

<Anything the diagram can't express — lifecycle, threading, etc.>
````

For languages without classes (Go, C, Rust): use the diagram for struct relationships, or skip class-diagram.md and explain it in prose in architecture.md. Don't force-fit.

### 8. Write `diagrams/sequences.md`

Pick 2–4 of the most important workflows. Trace each call path through the code (read entry point, follow function calls), then:

````markdown
# Sequence Diagrams

## Prerequisites

<From manifest files + README. Be specific — versions if pinned.>

## Installation

```bash
<exact commands>
```

## First Run

```bash
<minimum command to see the system do something useful>
```

## Common Workflows

### <Workflow 1>
<commands>

## Configuration

- `<config-file>` — <what it controls>
- Env var `<VAR>` — <what it controls>

## Re-Run / Update

If `.codewiki-state.json` already exists at the target path:

- Read it for previous SHA and module list
- If source SHA matches: ask user if they want to regenerate or skip
- If SHA differs: offer to regenerate only modules with changed files (`git diff --name-only <old-sha> HEAD`)

Full incremental-regeneration is a future enhancement — for now, regenerating the whole thing is acceptable.

## Detail references
- `references/procedure.md` — Procedure

## Indeks berkas pendukung

- `templates/module.md` — Module: `{{MODULE_NAME}}`

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Cek berkas wajib ada: `ls "$OUTPUT_DIR"/{README.md,architecture.md,getting-started.md,.codewiki-state.json}`.
- `grep -rn "<" "$OUTPUT_DIR" | grep -E "<[A-Za-z ]+>"` tidak menemukan placeholder.
- Setiap tautan relatif di README menunjuk berkas yang benar-benar ada (`test -f`).

## Jebakan

- Jangan menulis ke dalam repo (`docs/wiki/`) kecuali user meminta eksplisit; default `~/.hermes/wikis/<repo>/`.
- Untuk repo hasil clone, tautan berkas pakai `https://github.com/<owner>/<repo>/blob/<sha>/<path>` agar tidak basi; untuk lokal pakai path relatif.
- Bahasa tanpa class (Go, C, Rust): jangan paksa `class-diagram.md`; ganti dengan relasi struct di `architecture.md`.
- Template berisi placeholder `<...>` — wiki yang masih memuat placeholder berarti belum selesai.
- `.codewiki-state.json` menentukan mode inkremental; kalau SHA sama, tanya dulu sebelum menimpa.
- `git rev-parse HEAD` gagal di direktori non-git → catat `uncommitted` dan jangan mengarang SHA.


## Sumber

- https://codewiki.google/
- https://mermaid.js.org/intro/
- https://git-scm.com/docs/git-rev-parse

## Rujukan lanjutan

- `references/where-to-go-next.md`
- `references/pitfalls.md`
- `references/verification.md`
- `references/key-design-decisions.md`
- `references/workflow-name.md`
- `references/quick-reference.md`
- `references/when-to-use.md`
- `references/scope-control.md`
- `references/ode-wiki-skill.md`
