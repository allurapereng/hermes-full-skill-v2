# Core Workflows

## Core Workflows

### 1. Host-Native Search → Zotero & Obsidian Ingest

Have the host AI agent search and read accessible sources natively, prepare `papers` JSON when the user selects Hub persistence, preview with `--dry-run`, then run authorized ingest to update Zotero status and write Obsidian cluster notes:

```bash
research-hub ingest --input ./handoff.json --cluster project-topic --dry-run
research-hub ingest --input ./handoff.json --cluster project-topic
```

### 2. Per-Paper Summaries, Cluster Synthesis & NotebookLM Briefs

- **Single-paper body reading / 7-section summary:** use `paper-summarize` with host-native reading (`references/fulltext-summary.md`); in an authorized Hub SQLite project, optionally use `project native-summary-import` and `project native-summary-export` (emits generic Markdown to stdout).
- **Abstract-only note fill & synthesis:** use `paper-summarize` abstract-note mode or `research-hub synthesize --cluster project-topic`, then bundle/upload/generate with NotebookLM and audit with `notebooklm-brief-verifier`.
- **Compare & advance downstream:** pass verified clusters to `literature-triage-matrix` and `gap-to-topic`.

### 3. Secondary CLI, Maintenance & MCP Reference

See [cli-workflows.md](references/cli-workflows.md) for `auto`, `discover`/`fit-check`, `import-folder`, `crystal`, `memory`, `tidy`/`cleanup`, `research-hub open --demo`, `research-hub project bootstrap`, `research-hub source curate-batch` / `screen-batch`, `research-hub install --platform {claude-code,codex,cursor,gemini,antigravity}`, `research-hub install --mcp --platform {claude-desktop,claude-code,cursor,antigravity,codex} [--dry-run]`, STDIO MCP (`research-hub serve` or `research-hub-mcp --root <path>`), and One-Shot topic seeding (`workspace_project(..., operation="bootstrap")`).

