---
name: scrapling
description: "Use when Scrapling stealth fetchers beat a blocked page."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, scraping, scrapling, stealth, cloudflare, cli]
triggers: ["scrape a page with scrapling", "cloudflare blocks my fetcher", "use StealthyFetcher", "extract page as markdown with scrapling", "scraping JS page"]
dependencies: [python]
metadata:
  hermes:
    category: research
---

# Scrapling

Web scraping framework: HTTP fetch, JS-rendered browser fetch, stealth
(Cloudflare) fetch, spiders, and a CLI. Version checked 2026-12-21: **0.5.4**
(PyPI). Use it when built-in `web_extract` cannot get the content.

## When to use

- Site blocks the simple fetcher (403/503, Cloudflare) and you need the page.
- JS-rendered page needs a real browser with Playwright control.
- Repeatable extraction from CLI to markdown/html/text.
- Multi-page crawl with a spider.

**Bukan untuk:** sites you are not authorised to scrape / ToS that forbid it;
pages `web_extract` already returns correctly (cheaper, no browser);
browser login flows or form automation (→ `browser_exec`); proving SSRF/XSS
bugs (→ security skills); huge crawls without rate limits.

## Install

```bash
pip install "scrapling[fetchers]"   # fetchers + CLI parser deps
scrapling install                   # browser deps (--force to reinstall)
# extras: [ai] MCP server, [rag] markdown/RAG helpers, [shell] extract CLI
pip install "scrapling[all]"
```

Base `pip install scrapling` is **parser only** — importing
`scrapling.fetchers` raises `ModuleNotFoundError`. Install at least
`scrapling[fetchers]` before using any fetcher or spider.

## Fetcher choice

| Need | Class | Notes |
|---|---|---|
| Static HTML / APIs | `Fetcher` / `FetcherSession` | `curl_cffi` impersonation, fast |
| JS-rendered SPA | `DynamicFetcher` / `DynamicSession` | Playwright |
| Cloudflare / anti-bot | `StealthyFetcher` / `StealthySession` | Playwright + stealth patches |
| Remote browser (CDP) | `RemoteSession(cdp_url=…)` | session only; fetchers reject `cdp_url` |
| Multi-page crawl | `Spider` | link following |

## CLI: `scrapling extract`

Commands are `get`, `post`, `put`, `delete`, and `fetch`. There is **no**
`stealthy-fetch` subcommand in 0.5.x — `fetch` is the StealthyFetcher path.

```bash
scrapling extract get 'https://example.com' page.md --css-selector '.content'
scrapling extract post 'https://example.com/api' out.json --json '{"q":"x"}'
scrapling extract fetch 'https://protected.example' page.html --solve-cloudflare
```

Output format follows the file extension (`.md`, `.html`, `.txt`, `.json`).
`--ai-targeted` keeps main content, strips scripts/hidden elements and HTML
comments (useful before feeding an LLM). Check `scrapling extract --help` for
the exact flag set of the installed version.

## Python: StealthyFetcher

```python
from scrapling.fetchers import StealthyFetcher

page = StealthyFetcher.fetch(
    'https://protected.example',
    headless=True,
    solve_cloudflare=True,
    network_idle=True,
    wait_selector='.content',
    real_chrome=True,          # use installed Chrome instead of bundled Chromium
)
items = page.css('.item')
titles = items.css('h2::text').getall()
```

For a session (shared cookies/proxy): `with StealthySession(...) as s: s.fetch(url)`.
Proxy rotation uses `ProxyRotator`; each proxy opens its own context (browsers
cannot set a proxy per tab). `playwright install chrome` if `real_chrome=True`
and Chrome is missing.

## Pitfalls

- **`scrapling install` is required** after installing extras; otherwise
  `DynamicFetcher`/`StealthyFetcher` fail.
- **Timeouts**: fetchers take **milliseconds** (default 30000); `Fetcher`
  timeout is in seconds.
- **`solve_cloudflare=True` adds 5–15 s** — enable only when needed.
- **`StealthyFetcher.fetch(..., cdp_url=…)` is invalid** — use `RemoteSession`.
- **Resource use**: a real browser per stealth fetch; cap concurrency.
- **Python >= 3.10** (current package supports 3.10+; verify your env).
- **`--ai-targeted` changes output** — do not use it when you need raw markup.

## Edge case

- **Cloudflare solve still fails** → raise timeout, try `real_chrome=True`, or
  accept the block; do not loop indefinitely.
- **Empty selector** → confirm the HTML actually loaded (`page.status`) and the
  selector syntax; Playwright-rendered DOM differs from raw HTML.
- **Login-gated page** → this is not an auth tool; use a proper browser session.
- **Redirects / status 403** → check `page.status` before parsing.
- **Large pages** → extract with a selector instead of pulling full markdown.

## Guardrail

- Respect robots.txt, ToS, rate limits, and personal-data rules; never use this
  to bypass a captcha or paywall you have no right to access.
- Report the HTTP status and what you actually retrieved; do not present a
  block/challenge page as content.
- Keep extracted personal data out of logs and files you share.

## Kriteria selesai

- [ ] Page returned status 200 with expected selector content.
- [ ] Fetcher choice justified (static vs. JS vs. stealth).
- [ ] Output file saved and spot-checked; no challenge page.

## Sumber

- PyPI scrapling 0.5.4 (extras, deps, install notes):
  https://pypi.org/project/scrapling/
- StealthyFetcher docs (real_chrome, sessions, RemoteSession, proxy rotation):
  https://scrapling.readthedocs.io/en/latest/fetching/stealthy.html
- CLI extract commands (get/post/put/delete/fetch, --ai-targeted):
  https://scrapling.readthedocs.io/en/latest/cli/extract-commands.html
- Repo: https://github.com/D4Vinci/Scrapling
