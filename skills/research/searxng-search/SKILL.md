---
name: searxng-search
description: "Use when querying a SearXNG instance for web results."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, search, searxng, metasearch, self-hosted, json-api]
triggers: ["search with searxng", "searxng json api", "public searxng instance", "meta-search 70 engines", "self-host searxng"]
dependencies: [curl]
metadata:
  hermes:
    category: research
---

# SearXNG Search

Free meta-search over 70+ engines via SearXNG. A public instance needs no key;
self-hosting gives control. Results are JSON only if the instance enables it.

## When to use

- `SEARXNG_URL` is configured and you need keyless web results.
- The user wants SearXNG specifically, or a privacy-respecting aggregator.
- `web_search` is unavailable and a configured SearXNG instance is reachable.

**Bukan untuk:** general web research when native `web_search` works;
DuckDuckGo-only queries (→ `duckduckgo-search`); page content (→ `web_extract`
after search); paid search APIs (→ `parallel-cli`); image/video/media search
with strict licensing needs.

## Configuration

```bash
export SEARXNG_URL=https://searx.example.org   # your instance, no trailing slash
curl -s --max-time 5 "$SEARXNG_URL/search?q=test&format=json" | head -c 200
```

If `SEARXNG_URL` is unset, the skill is unavailable — fall back to other search
tools. **JSON is opt-in**: `format` must be enabled under `search.formats` in
`settings.yml`; requesting a disabled format returns **403 Forbidden**, and many
public instances disable it. A 403 here usually means "JSON disabled", not "not
found".

## Detection flow

1. `SEARXNG_URL` set and `/search?q=test&format=json` returns JSON → use it.
2. 403 → try `format=rss` (if enabled) or another instance; do not loop.
3. Unset/unreachable → use `web_search`, `duckduckgo-search`, or browser.

## API call

Endpoints `/` and `/search` accept GET and POST. Parameters (2026.12 docs):

| Param | Values |
|---|---|
| `q` | required query (engine syntax like `site:` passes through) |
| `categories` | comma-separated categories |
| `language` | e.g. `en-US` |
| `pageno` | page number, default 1 |
| `time_range` | `day`, `month`, `year` (engine-dependent) |
| `format` | `json`, `csv`, `rss` (must be enabled) |
| `safesearch` | `0`, `1`, `2` |
| `theme` | `simple` (instance-dependent) |

There is **no documented `limit` or `engines` parameter** — page size is the
instance's choice, so slice locally.

```bash
curl -s --max-time 10 --get "$SEARXNG_URL/search" \
  --data-urlencode "q=fastapi deployment guide" \
  --data-urlencode "format=json" \
  --data-urlencode "language=en-US" \
  --data-urlencode "pageno=1"
```

```python
import os, requests

base = os.environ["SEARXNG_URL"].rstrip("/")
r = requests.get(f"{base}/search",
                 params={"q": "fastapi deployment guide", "format": "json"},
                 timeout=10)
r.raise_for_status()
for item in r.json().get("results", [])[:5]:
    print(item["title"], "->", item.get("url"), "-", item.get("content", "")[:160])
```

`scripts/searxng.sh <query> [max_results]`: fetches JSON and slices the top N
(no `limit`/`engines` params sent). Requires `SEARXNG_URL`.

## Self-hosting

Docker is the supported path:

```bash
docker run -d --name searxng -p 8888:8080 \
  -v "$(pwd)/searxng:/etc/searxng" searxng/searxng:latest
export SEARXNG_URL=http://localhost:8888
```

Then ensure `settings.yml` has `search.formats: [html, json]`. Do **not** use
`pip install searxng` — SearXNG is not distributed that way; use Docker or the
source install from the official repo. Public instances are listed at
**https://searx.space/** (not searxng.org, which is the project site).

## Workflow: search then extract

SearXNG returns titles, URLs, and snippets only. Search first, then fetch the
best URL with `web_extract`, `scrapling`, or `curl`.

## Limitations and troubleshooting

| Problem | Cause | Action |
|---|---|---|
| 403 on `format=json` | JSON disabled on instance | another instance, `format=rss`, or self-host |
| 429 | limiter / rate limit | wait; public instances throttle; self-host with limiter tuned |
| Empty results | engine blocked query / instance issue | retry different terms or instance |
| Connection refused | wrong URL / down | verify `SEARXNG_URL`, trailing slash, port |
| `pip install searxng` fails | not a pip package | use Docker/source |

- **Limiter needs Valkey/Redis** on self-hosted instances; misconfigured limiter
  is a common source of 429s.
- **Coverage varies** per instance's enabled engines; no engine list is
  guaranteed.
- **Freshness** depends on the engines SearXNG queries.

## Guardrail

- Do not hammer public instances; a handful of requests with a pause.
- Report the instance used and any 403/429 honestly.
- Snippets are not evidence — open the URL before quoting facts.

## Kriteria selesai

- [ ] JSON parsed; top N results with URLs shown.
- [ ] Instance and any format/limiter errors recorded.
- [ ] Best URL extracted or queued for extraction.

## Sumber

- SearXNG Search API (endpoints, params, format 403 behavior):
  https://docs.searxng.org/dev/search_api.html
- SearXNG instances list: https://searx.space/
- Project site: https://searxng.org/
- `scripts/searxng.sh` rewritten 2026-12-21 to drop undocumented `limit`/`engines`.

## Rujukan lanjutan

- `references/method-1-cli-via-curl-preferred.md`
