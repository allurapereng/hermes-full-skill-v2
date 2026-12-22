---
name: qmd
description: "Use when searching local markdown notes with QMD."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, local-search, qmd, markdown, rag, cli]
triggers: ["search my local notes", "find in my docs with qmd", "qmd query notes", "set up qmd collection", "cari catatan markdown lokal"]
dependencies: [nodejs]
metadata:
  hermes:
    category: research
---

# QMD — Query Markup Documents

Local search engine for markdown notes, transcripts, docs, and knowledge bases.
Combines BM25 (SQLite FTS5), vector search, and LLM reranking via `node-llama-cpp`
with GGUF models — all on-device. Created by Tobi Lütke, MIT licensed.

## When to use

- "Search my notes / docs / transcripts for X" — exact words or a concept.
- "Find the note where we decided Y" across a large markdown corpus.
- "Set up QMD on this folder" / collection management.
- Retrieval for an agent that should cite local files by docid/path.

**Bukan untuk:** web search (→ `web_search`, `searxng-search`,
`duckduckgo-search`); Obsidian vault editing/CRUD (→ `obsidian`); building a
vector RAG service for apps (→ `chroma` / `qdrant`); searching a repo's code
symbols (→ `ast-grep` / `codegraph-mcp`).

## Install and setup

```bash
npm install -g @tobilu/qmd      # v2.9.0, Node >= 22; or: bun install -g @tobilu/qmd

qmd collection add ~/notes --name notes
qmd collection add ~/work/docs --name docs --mask "**/*.md"
qmd context add qmd://notes "Personal notes and ideas"   # returned with matches
qmd embed
qmd status
```

`qmd doctor` diagnoses runtime, sqlite-vec, embedding fingerprints, GPU probe.
Models download on first run and cache in `~/.cache/qmd/models/`; index lives at
`~/.cache/qmd/index.sqlite` (or a project-local index with `qmd init`). The
first run downloads models — budget time and disk, and do not mistake it for a
hang. `QMD_EMBED_MODEL` overrides the embedding model (e.g.
`hf:Qwen/Qwen3-Embedding-0.6B-GGUF/Qwen3-Embedding-0.6B-Q8_0.gguf`); re-run
`qmd embed` after changing it.

## Pick the search mode

| Need | Command |
|---|---|
| Exact titles, names, code symbols, rare phrases | `qmd search "cockpit OKR" -n 10` |
| Semantic / conceptual recall | `qmd vsearch "how to deploy"` |
| Hybrid + rerank (default for questions) | `qmd query $'...'` |
| Restrict to collection | add `-c notes` (repeatable) |
| Machine-readable / explain ranking | `--json`, `--explain` |

**Write structured `qmd query` fields yourself** — a bare sentence throws away
context and leans on the built-in expander:

```bash
qmd query $'intent: concept note on metrics as instruments, not OKR targets\nlex: cockpit instruments OKR Goodhart metrics judgment\nvec: data informed not metric driven product judgment\nhyde: A note says metrics are like cockpit instruments but leaders stay data-informed.'
```

`intent:` steers away from near-miss concepts; `lex:` feeds BM25; `vec:`/`hyde:`
feed vector search. Always give `intent:` plus at least one of `lex:`/`vec:`.
If you only have a rare verbatim token, use `qmd search`.

## Retrieve sources

```bash
qmd get "#abc123"
qmd get qmd://concepts/note.md:120:40      # 40 lines from 120
qmd get "#abc123:120"                      # from 120 to EOF
qmd multi-get "#abc123,#def432" --format md
qmd multi-get 'sources/podcast-2025-*.md' -l 80
```

`get`/`multi-get` are line-numbered and print the docid + `qmd://` path by
default; cite docid and line numbers. Do **not** pipe through `sed`/`head`/`tail`
— use the `:from:count` suffix or `--from`/`-l`, which keep docid resolution and
the header. `--no-line-numbers` for verbatim copies; `--full-path` to get the
on-disk path for another tool.

## How the pipeline works

1. Query expansion (fine-tuned small model) produces alternative queries; typed
   `lex`/`vec`/`hyde` fields skip expansion and route to their backend.
2. BM25 and vector retrieval run in parallel.
3. RRF fuses results; top-rank bonus protects #1 matches from the original query.
4. LLM reranker scores candidates (default candidate limit 40; `rerank: false`
   gives RRF-only).
5. Position-aware blending: ranks 1–3 keep 75% retrieval, 4–10 60%, 11+ 40%.

Chunking targets ~900 tokens with 15% overlap; `qmd embed --chunk-strategy auto`
adds tree-sitter chunking for code. Changing embedding model or chunk format
requires re-embedding — vectors are not comparable across spaces.

## MCP / HTTP

```bash
qmd mcp --http                 # localhost:8181
qmd mcp --http --port 8080
qmd mcp --http --daemon        # PID at ~/.cache/qmd/mcp.pid; qmd mcp stop
```

Bind to `localhost` by default; `--host 0.0.0.0` exposes it — add
`QMD_ALLOWED_ORIGINS` / `QMD_ALLOWED_HOSTS` deliberately if you do. Unknown MCP
parameters are silently ignored, so verify parameter names when results look
unscoped.

## Edge case

- **Cold start ~19 s** when models are not loaded → keep the HTTP daemon warm or
  use `qmd search` (BM25, no models).
- **"No collections found"** → `collection add` then `embed`; `status` shows
  what is indexed.
- **macOS "unable to load extension"** → `brew install sqlite` and put it ahead
  of system SQLite on PATH.
- **Empty/stale results** → run `qmd update`; if the collection has an update
  command (`git pull`) it runs first.
- **Snippets are leads, not answers** → `get`/`multi-get` before quoting facts,
  decisions, or numbers.
- **`qmd query` slow / GPU failure** → fall back to `qmd search` with better
  lexical terms, or `--no-gpu` / `QMD_FORCE_CPU=1`.
- **Separate index** → `qmd --index work ...` for another knowledge base.

## Guardrail

- Do not invent content from a search snippet; if the file was not retrieved,
  say so.
- Quote paths/docids the tool actually returned. `qmd://` is not a file path —
  use `--full-path` when handing a path to non-QMD tools.
- Re-embed after changing models; a mismatched index produces confidently wrong
  rankings.

## Kriteria selesai

- [ ] Answer cites retrieved docids/paths with line numbers.
- [ ] Query used the right mode (search vs. structured query) and collection.
- [ ] Commands ran; `qmd status` / `--explain` output inspected where relevant.

## Sumber

- tobi/qmd README (install, CLI, structured query, MCP, chunking, env vars):
  https://github.com/tobi/qmd
- Upstream skill (v2.3.0) — structured query fields and retrieval discipline:
  https://github.com/tobi/qmd/blob/main/skills/qmd/SKILL.md
- npm registry (`@tobilu/qmd` 2.9.0, Node >= 22):
  https://www.npmjs.com/package/@tobilu/qmd
