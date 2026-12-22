# Core Parameters

## Core Parameters

### `web_search_exa`

- `query` required: semantically rich natural-language query. Can include `category:company` or `category:people`.
- `objective` required on hosted schema (1-4096 chars): the goal of this search turn — which documents should rank first, which to exclude, and which facts or figures to pull.
- `numResults` optional: default `10`.
- No `type`, `livecrawl`, `contextMaxCharacters`, or `tokensNum` on current hosted schema.

```json
{"query":"latest AI safety research June 2026","objective":"Rank recent papers and lab posts first; skip news aggregators; pull titles, dates, and key findings.","numResults":10}
```

### `web_search_advanced_exa`

- `query` required.
- Common optional filters: `numResults`, `type` (`auto` | `lite` | `fast` | `instant`), `category`, `includeDomains`, `excludeDomains`, `startPublishedDate`, `endPublishedDate`, `startCrawlDate`, `endCrawlDate`, `includeText`, `excludeText`, `userLocation`, `moderation`, `additionalQueries`, and hosted-only `decisions`.
- `auto` is the recommended default and supports every parameter. `lite` uses cached content for lower cost and latency; it supports only `query`, `numResults`, `category`, domain and publication-date filters, `userLocation`, `moderation`, `textMaxCharacters`, and highlights parameters. Use `auto` for summaries, crawl-date or text filters, additional queries, context output, freshness controls, or subpages. `fast` and `instant` are legacy types; prefer `lite`, or `auto` when a needed parameter is unsupported by `lite`.
- Content controls: `textMaxCharacters`, `contextMaxCharacters`, `enableSummary`, `summaryQuery`, `enableHighlights`, `highlightsMaxCharacters`, `highlightsQuery`, `maxAgeHours`, `livecrawlTimeout`, `subpages`, `subpageTarget`.
- Deprecated highlight controls: `highlightsNumSentences`, `highlightsPerUrl` (ignored); prefer `highlightsMaxCharacters`.
- `maxAgeHours:0` returns live content fetched within the last 60 seconds; omit it to use cached content with fresh-fetch fallback.
- Optional beta: add `dynamicHighlights=true` to the MCP URL to share one highlight budget across all results. On such a server, leave `highlightsMaxCharacters` unset.
- Categories include `company`, `publication`, `news`, `pdf`, `github`, `personal site`, `people`, `financial report`.

```json
{
  "query":"Anthropic funding valuation 2026",
  "category":"news",
  "includeDomains":["techcrunch.com","bloomberg.com"],
  "startPublishedDate":"2026-01-01",
  "numResults":10,
  "type":"auto",
  "enableHighlights":true
}
```

Hosted `decisions` accepts one or more named questions, each using `type:"noul"` for a true/false judgment, `type:"choice"` for a choice among named options, or `type:"score"` for a rating across ordered levels. Answers appear under `decisions.answers` and are judged from up to the first 20 results. Treat weak evidence or low confidence as unsettled, then inspect the supporting results before relying on the answer. This parameter is not available in npm `3.5.1`.

### `web_fetch_exa`

- `urls` required: array of URLs. Batch multiple URLs in one call.
- `maxCharacters` optional: current hosted default `20000` characters per page; a response returns at most 40,000 bytes split across URLs.
- `offset` optional on the hosted service: integer character position used to continue reading each page after a partial response. The package still defaults to 3,000 characters and does not expose `offset`.

```json
{"urls":["https://docs.exa.ai/reference"],"maxCharacters":5000}
```

### Deprecated But Still Available

- `get_code_context_exa`: use `web_search_exa` instead. Current schema is `query`, `numResults`; old `tokensNum` is obsolete.
- `company_research_exa`: use `web_search_advanced_exa` with `category:"company"` instead. Schema is `companyName`, `numResults`; default `3`.
- `people_search_exa`: use `web_search_advanced_exa` with `category:"people"` instead.
- `crawling_exa`: use `web_fetch_exa` instead.
- `deep_search_exa`: use `web_search_advanced_exa` instead; current hosted MCP requires OAuth or an API key when this tool is requested.
- `deep_researcher_start` / `deep_researcher_check`: deprecated; use Exa Research API directly when needed.
- Official hosted docs list `agent_run` and `agent_run_status` for authenticated research; an explicit tools list must include `agent_tools`. These tools require OAuth or an API key. Inspect the authenticated live schema before use; no agent run was executed for this snapshot.

