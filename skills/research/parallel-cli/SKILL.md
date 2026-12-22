---
name: parallel-cli
description: "Use when running Parallel search, extract or monitor."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, search, parallel, cli, deep-research, monitor]
triggers: ["use parallel-cli", "parallel search API", "async deep research job", "monitor a page for changes with parallel", "parallel extract url"]
dependencies: [parallel-web-tools]
metadata:
  hermes:
    category: research
---

## When to use it

- The user names Parallel or `parallel-cli`.
- You need async deep-research jobs, enrichment, FindAll entity discovery, or
  recurring monitor events — not a one-shot lookup.
- You need structured JSON from search/extract with domain and date filters.

**Bukan untuk:** ordinary lookups (→ native `web_search` / `web_extract`);
keyless fallback search (→ `searxng-search` / `duckduckgo-search`); single-page
extraction (→ `web_extract`, `scrapling`); academic paper search (→ `arxiv`);
free/unpaid research that must not depend on a paid API.

## Install

Recommended isolated install:

```bash
pipx install "parallel-web-tools[cli]" && pipx ensurepath
# minimal CLI without YAML configs / interactive planner: pipx install parallel-web-tools
```

Other paths: `uv tool install`, Homebrew tap
(`brew install parallel-web/tap/parallel-cli`), npm `parallel-web-cli`,
standalone installer `curl -fsSL https://parallel.ai/install.sh | bash`.
`parallel-cli update` for standalone binaries, or the package manager.

## Authentication

```bash
parallel-cli login              # device OAuth, opens browser
parallel-cli login --no-browser # SSH/containers/CI (auto-detected, flag is explicit)
export PARALLEL_API_KEY="***"
parallel-cli auth               # verify current state
```

Keys come from https://platform.parallel.ai. If a login needs a TTY, run with
`pty=true`.

## Core rules

1. `--json` for anything parsed or scripted; non-interactive flags otherwise.
2. Long jobs: `--no-wait`, then `status`/`poll`.
3. Cite only URLs returned in the output.
4. Save large JSON to a file when follow-ups are likely.
5. Search takes **short keyword queries** plus a goal-style objective: use
   `-q` (repeatable) and put the goal in natural language in the positional
   argument — do not send the raw question as the only query.
6. Prefer Hermes-native tools unless Parallel is specifically wanted.

## Quick reference

```text
parallel-cli
├── auth | login | logout
├── search
├── extract | fetch
├── research run|status|poll|processors
├── enrich run|status|poll|plan|suggest|deploy
├── findall run|ingest|status|poll|result|enrich|extend|schema|cancel
└── monitor create|list|get|update|delete|events|event-group|simulate
```

## Search

```bash
parallel-cli search "What is Anthropic's latest AI model?" --json
parallel-cli search -q "bitcoin price" --after-date 2026-01-01 --json
parallel-cli search "SEC filings for Apple" --include-domains sec.gov --json
parallel-cli search "latest AI research" --mode turbo --json
echo "question" | parallel-cli search - --json
```

## Extract

```bash
parallel-cli extract https://example.com --json
parallel-cli extract https://company.com --objective "Find pricing info" --json
parallel-cli extract https://example.com --full-content --json
parallel-cli fetch https://example.com --json
```

## API versioning gotcha (v1)

Current docs: use `/v1/search` and `/v1/extract` for new integrations;
`/v1beta/*` only for existing ones. The bodies changed:

- `/v1/search` requires `search_queries` (at least one short keyword query);
  `max_results`, `source_policy`, `fetch_policy` go inside `advanced_settings`.
  Sending only `objective`, or those fields at top level, returns **422**.
- `/v1/extract` puts `full_content`, `fetch_policy`, `excerpt_settings` inside
  `advanced_settings`; top-level `excerpts`/`full_content`/`fetch_policy`
  returns **422**.
- Do not substitute `/v1` into FindAll or Ingest endpoint paths.

## Monitor

```bash
parallel-cli monitor list --json                 # default: active only
parallel-cli monitor get <id> --json
parallel-cli monitor events <id> --json
parallel-cli monitor delete <id> --json
parallel-cli monitor create --help               # cadence + delivery matter
```

`monitor list --status active --status cancelled` includes both; `--event-group-id`
filters events to one execution. Use Monitor for recurring tracking, not a
one-time fetch.

## Exit codes

`0` success · `2` bad input · `3` auth error · `4` API error · `5` timeout.

On auth errors: `parallel-cli auth` → confirm `PARALLEL_API_KEY` or log in →
verify `parallel-cli` on PATH.

## Maintenance

```bash
parallel-cli update --check
parallel-cli config auto-update-check off
```

## Edge case

- **422 on search/extract** → check the v1 body shape above (most common bug).
- **Empty results** → broaden keywords, drop over-narrow date/domain filters;
  a single long question as the query performs badly.
- **Auth in container** → `login --no-browser`; avoid pasting keys into logs.
- **Long research** → `--no-wait`, store the interaction id, poll later.
- **Monitor noise** → define cadence and diff basis before creating; delete
  monitors you no longer need.
- **Paid tier limits** → this is a commercial API; check quota before bulk runs.

## Guardrail

- Report the actual exit code and error body; do not retry a 4xx as if it were a
  transient failure.
- Do not cite URLs not present in the CLI output.
- Do not present Parallel's enriched answers as primary sources — link the
  underlying URLs.

## Kriteria selesai

- [ ] Command exited 0 (or the error is reported verbatim).
- [ ] JSON saved/parsed; cited URLs come from output.
- [ ] Long jobs polled to a terminal state; monitors documented with id.

## Sumber

- Parallel CLI docs (install, auth, commands, exit codes, v1 notes):
  https://docs.parallel.ai/integrations/cli
- Search API quickstart: https://docs.parallel.ai/search/search-quickstart
- Monitor API quickstart: https://docs.parallel.ai/monitor-api/monitor-quickstart
- Source/README: https://github.com/parallel-web/parallel-web-tools

## Rujukan lanjutan

- `references/parallel-cli.md`
- `references/search.md`
- `references/deep-research.md`
- `references/enrichment.md`
- `references/findall.md`
- `references/common-flags-and-patterns.md`
- `references/pitfalls.md`
- `references/recommended-hermes-usage-patterns.md`
