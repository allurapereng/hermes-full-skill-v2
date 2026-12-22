---
name: boring-marketing-site-audit
description: 'Use when auditing a site for crawl, index and AI access.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [seo, technical-audit, robots.txt, ai-crawlers, core-web-vitals]
    triggers: [technical seo audit, is GPTBot blocked, site crawl audit, re-audit after fixes]
    related_skills: [geo-llmstxt, seo-schema, boring-marketing-first-screen-check]
---

# Boring marketing site audit

Technical half of a marketing site review: crawl a site politely, find what blocks Google or
AI crawlers, which money pages are broken or thin, and rank fixes by business impact.

## When to use

- The user gives a URL and asks for a technical SEO / AI-visibility audit.
- "Is anything blocking Google?", "Are AI crawlers blocked?", "What changed after the fixes?"
- You need crawlability, indexability, metadata, broken links, Core Web Vitals on money pages.
- Bukan untuk: the broader marketing review ("review my site" → `boring-marketing-first-screen-check`),
  content strategy, or paid-ads incrementality.

## Modes

| User says | Mode | What runs |
|---|---|---|
| URL, "technical SEO audit" | **Full** (default) | up to 200 pages (`--max-pages`, hard cap 1,000), AI-crawler checks, PageSpeed on homepage + 3 key templates |
| "quick", "is Google blocked", "are AI crawlers blocked" | **Quick** | homepage + ~20 pages, robots and AI crawler access, PageSpeed homepage |
| "re-audit", "what changed" | **Re-audit** | full or quick, compared with the last findings file (`--compare auto`) |

A narrow question ("is GPTBot blocked?") gets quick mode and a few lines, with findings saved.

## Alur

1. **Phase 1 — Set up.** Confirm homepage URL + money pages (service/location/product/pricing/
   booking); whether the business wants AI visibility (default yes); time/politeness budget.
   Ask only what you cannot infer, in one message. PageSpeed key (optional): enable PageSpeed
   Insights API and Chrome UX Report API in Google Cloud, set `PAGESPEED_API_KEY` / `CRUX_API_KEY`.
2. **Phase 2 — Run the crawl.** Script reads robots.txt + sitemaps, fetches homepage, BFS same-site
   links (default 200 pages), checks unfetched internal links, compares homepage answers for a
   browser vs each AI crawler, probes a made-up URL for soft 404s, looks for `llms.txt`/`ai.txt`,
   runs PageSpeed. Writes `findings.json` + `pages.jsonl` under
   `./campaigns/site-audit-<domain>-<YYYY-MM-DD>/` (second run same day gets `-2`).
3. **Phase 3 — Read findings.** Load `references/checks.md`; each finding has `id`, `severity`,
   `count`, `key_pages_affected`, `examples`, `urls`, `observation`, `fix`, `effort`,
   `confidence`. Anything not checked is under `not_checked`, never reported as fine.
4. **Phase 4 — Rank fixes.** Severity is business impact, not page count. Merge findings with
   one cause. Pick five to ten; a healthy site may have three — say so and stop.
5. **Phase 5 — Write the report.** Plain words for the owner: no check ids, script paths, or
   severity labels. "Fix first" carries item 1 in full; numbered list holds the rest; each item
   says what's wrong, why it matters, affected pages (count + 2–3 examples), fix, rough effort.
   Most audits 600–1,200 words.

## Perintah nyata

```bash
python3 scripts/crawl_audit.py <url>                  # full
python3 scripts/crawl_audit.py <url> --mode quick     # quick
python3 scripts/crawl_audit.py <url> --compare auto   # re-audit vs last run for this site

# Limits and skips
python3 scripts/crawl_audit.py <url> --max-pages 300 --no-psi
python3 scripts/crawl_audit.py <url> --no-bot-check --max-minutes 5

# JS-rendered sites: rendered HTML via file or Firecrawl
python3 scripts/crawl_audit.py <url> --rendered rendered.jsonl
python3 scripts/crawl_audit.py <url> --render firecrawl --render-limit 25

python3 scripts/crawl_audit.py --help
```

Output layout:

```
campaigns/site-audit-<domain>-<YYYY-MM-DD>/
  findings.json    # findings, site facts, Core Web Vitals, changes since last run
  pages.jsonl      # one record per fetched page
```

Sample report skeleton:

```
## SITE AUDIT: example.com
<date> · N pages crawled

**Fix first:** <biggest blocker, with the affected URLs and the proof>
1. <item> — affected: N pages (examples), fix, effort
```

## Jebakan

- Severity is business impact, not how many pages a warning touches (300 images is not critical).
- One `Disallow` or `noindex` on a money page outranks everything else; crawl/index first.
- `crawl.truncated` true means counts are "at least N among the pages fetched", not the whole site.
- The CDN check sends the crawlers' names from this machine, not their networks; say so.
- Field beats lab: PageSpeed returns real-visitor data (CrUX, 28 days); lab-only checks are weaker.
- `not_checked` items (e.g. Google-indexed pages need Search Console) go in Sources & assumptions.
- Blocking AI **training** crawlers can be a business choice; report once, never as a fix.
- JS-rendered content is flagged `js_rendered_content` and left out of content checks; audit what
  visitors see with `--render firecrawl` or `--rendered`, or list skipped checks and stop.
- Don't pad the list: five to ten findings, or fewer with a note.
- No python3? Do a sample audit by hand (robots, sitemap, homepage, 5–10 money pages) and state
  "sample of N pages".

## Verifikasi

- `findings.json` exists and the summary printed; exit code 0.
- Open one `examples` URL yourself and find the proof line in the response before reporting it.
- Re-run with `--compare auto`; changes since the last run are listed, not invented.
- State what was not checked; claim done only after reading findings.json.

## Sumber

- https://github.com/boringmarketer/boring-marketing-skills
- https://developers.google.com/search/docs/crawling-indexing/robots/intro
- https://developers.google.com/search/docs/appearance/core-web-vitals
- https://platform.openai.com/docs/bots
