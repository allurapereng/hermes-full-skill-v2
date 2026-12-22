---
name: blogwatcher
description: "Use when tracking blogs or RSS feeds for new posts."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, rss, atom, feeds, monitoring, cli]
triggers: ["watch a blog for new posts", "scan my rss feeds", "add blog to blogwatcher", "check feed updates cli", "monitor blog articles"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Blogwatcher

Track blog and RSS/Atom feeds with `blogwatcher-cli` (Go, SQLite). Detects new
posts, stores read/unread state, auto-discovers feeds, and falls back to HTML
scraping.

## When to use

- "Watch this blog / feed for new posts" — a persistent watchlist.
- "What's new from the blogs I track?" / digest of unread articles.
- Bulk-import subscriptions from an OPML export.

**Bukan untuk:** one-off page change detection (→ cronjob `monitor` with the URL
directly); company/competitor news with analysis (→ `competitor-news-monitor`,
which can sit on top of this); reading an article's content (→ `web_extract`);
news verification (→ `newsroom-desk` / `veritas-research`).

## Which binary

| Project | Binary | Notes |
|---|---|---|
| **JulienTant/blogwatcher-cli** (this skill) | `blogwatcher-cli` | Fork; DB `~/.blogwatcher-cli/blogwatcher-cli.db`; OPML import, categories, `--yes`; latest v0.2.1 (2026-12-21) |
| Hyaxia/blogwatcher (upstream) | `blogwatcher` | Original; `--store-descriptions` / `--store-keywords` flags; DB `~/.blogwatcher/blogwatcher.db` |

Pick one and stay consistent. Migrating from upstream:

```bash
mv ~/.blogwatcher/blogwatcher.db ~/.blogwatcher-cli/blogwatcher-cli.db
```

## Installation

```bash
# Go
go install github.com/JulienTant/blogwatcher-cli/cmd/blogwatcher-cli@latest

# Docker
docker run --rm -v blogwatcher-cli:/data ghcr.io/julientant/blogwatcher-cli scan

# Release binary, e.g. Linux amd64 (assets: linux/darwin amd64+arm64, windows zip)
curl -sL https://github.com/JulienTant/blogwatcher-cli/releases/latest/download/blogwatcher-cli_linux_amd64.tar.gz \
  | tar xz -C /usr/local/bin blogwatcher-cli
```

Docker loses the DB unless you mount a volume and set
`BLOGWATCHER_DB=/data/blogwatcher-cli.db` (or `--db`).

## Commands

```bash
blogwatcher-cli add "My Blog" https://example.com
blogwatcher-cli add "My Blog" https://example.com --feed-url https://example.com/feed.xml
blogwatcher-cli add "No-RSS" https://example.com --scrape-selector "article h2 a"
blogwatcher-cli blogs
blogwatcher-cli remove "My Blog" --yes

blogwatcher-cli scan                 # all blogs
blogwatcher-cli scan "My Blog"       # one blog
blogwatcher-cli articles             # unread
blogwatcher-cli articles --all
blogwatcher-cli articles --blog "My Blog"
blogwatcher-cli read 1
blogwatcher-cli unread 1
blogwatcher-cli read-all --yes
blogwatcher-cli import subscriptions.opml
```

Use `blogwatcher-cli <cmd> --help` for the installed version's flags.

## Env vars

`BLOGWATCHER_*` prefix maps to flags, notably `BLOGWATCHER_DB`,
`BLOGWATCHER_WORKERS` (default 8), `BLOGWATCHER_SILENT`, `BLOGWATCHER_YES`,
`BLOGWATCHER_CATEGORY`.

## Working with Hermes tools

- **Recurring watch**: cronjob `monitor` script
  `blogwatcher-cli scan >/dev/null 2>&1 && blogwatcher-cli articles` — stable
  output, agent wakes only on change.
- **Read an article**: `web_extract([url])` from `articles`, not a re-scrape.
- **One-off URL watch**: skip this skill; cronjob `monitor` accepts a URL.

## Edge case

- **No feed found** → add `--feed-url`; if still absent, add with
  `--scrape-selector` (fragile — recheck when the site changes layout).
- **Cloudflare/WAF blocks feed** → per-blog `--user-agent`; do not spoof broadly.
- **Docker restart loses state** → volume + `BLOGWATCHER_DB`.
- **Duplicate articles** → dedupe by URL is built in; if a feed changes URLs,
  expect repeats.
- **Empty `scan`** → check the blog's feed URL in a browser; some sites return
  200 with HTML instead of XML.
- **Huge feeds** → first scan imports many articles as unread; `read-all`
  after import if you want a clean baseline.

## Guardrail

- Respect robots.txt and rate limits; don't poll aggressively (hourly is plenty
  for most blogs).
- Do not present an unread headline as verified fact; open the article.
- Do not store or republish paywalled content wholesale; link to the source.

## Kriteria selesai

- [ ] Blog appears in `blogs` with the correct feed/scrape source.
- [ ] `scan` run; new article count reported.
- [ ] Digest lists title, blog, URL, date; unread state updated.

## Sumber

- Fork used by this skill (commands, install, migration, DB schema):
  https://github.com/JulienTant/blogwatcher-cli
- Upstream Hyaxia (metadata flags, Go 1.24 requirement):
  https://github.com/Hyaxia/blogwatcher
- Release assets (v0.2.1 confirmed): https://github.com/JulienTant/blogwatcher-cli/releases
- Hermes docs entry: https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/research/research-blogwatcher
