# Manual routes

## Manual routes

### 1. Wayback Machine (best provenance, try first)

```bash
# Discovery: returns closest snapshot URL + timestamp as JSON
curl -sL "https://archive.org/wayback/available?url={URL}"
# Then fetch archived_snapshots.closest.url
```

For enumerating many snapshots (or recovering deleted pages), the CDX index:

```bash
curl -sL "https://web.archive.org/cdx/search/cdx?url={URL}&output=json&limit=10"
```

CDX intermittently returns 503 under load — if it does, fall back to the
`available` API; don't retry-hammer it.

Works for: any publicly crawled URL. Fails for: robots-blocked sites,
never-crawled URLs, JS-only SPAs (snapshots don't render).

### 2. archive.today (paywalls, deleted content)

User-submitted archives — often has paywalled news articles Wayback lacks.
Rate-limits aggressively (429) and rotates domains, so iterate:

```bash
for d in archive.ph archive.md archive.li archive.is; do
  curl -sL --max-time 20 "https://$d/newest/{URL}" -o ~/.hermes/cache/scratch/page.html \
    -w "%{http_code}" && break
done
```

**Validate the body, not the status code** — a 429 still ships several KB of
rate-limit HTML that looks like a success to a size check alone.

### 3. Jina Reader (requires JINA_API_KEY)

`r.jina.ai` re-renders the live page in a real browser server-side and
returns markdown. Anonymous access is dead (401 → Turnstile); a key is
required:

```bash
curl -s -H "Authorization: Bearer $JINA_API_KEY" "https://r.jina.ai/{URL}"
```

Handles JS SPAs that archives can't. Skip this route entirely when the env
var is unset.

### 4. API-first pivot

WAFs protect the HTML surface far more aggressively than the data endpoints
behind it. After 2-3 blocked attempts on a site, stop fighting the HTML and
look for:

- `/api/...`, `/graphql`, or `.json` variants of the page URL
- An RSS/Atom feed (`/feed`, `/rss`, `<link rel="alternate">` in any copy
  you did recover)
- A sitemap (`/sitemap.xml`) revealing canonical URLs that may not be gated

### 4b. Whole zone challenged (even `robots.txt` 403) → go to SIBLING hosts

When the managed challenge covers every path on the host, same-host paths are
unreachable forever. The surface that stays open is usually on **other hosts of
the same organization**: `api.`, `qa.`, `socket.`, `bridge.`, `prod-*`,
`rpc-*`. Enumerate them from certificate transparency, then probe:

```bash
curl -s "https://crt.name/v1/search?apex=example.com" | sort -u   # one host per line
```

Probe each candidate with a browser UA and record `status`, byte size and
whether the body is JSON or HTML — JSON is a live API, HTML is either the real
app or a catch-all shell. Prefer hosts that answer `/health` or a bare
`{"error":...}` over 200s that return a page shell.

Report the primary UI as *unread (challenge), egress not clean* and hand the
sibling list as the tested surface. Do not call the site "clean" because the
storefront never opened, and do not spend more attempts on the challenged host
once three methods (curl, server-side renderer, browser) all returned the same
interstitial.

