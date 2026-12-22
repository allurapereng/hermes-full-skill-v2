# X/Twitter Free Scraping — No API Key Required

Scrape tweet text and IDs from any public X profile without paid API access.
Tested August 2026 against @clockincoin (Robinhood Chain meme token project).

## Why Not GraphQL UserTweets?

The GraphQL `UserTweets` endpoint query IDs (`V7H0Ap3HhUkwC1TWzYnJjg`, etc.) rotate
frequently and return 404 on stale IDs. Guest tokens also expire. The HTML meta-tag
approach below is more stable for read-only monitoring.

## Working Method: Guest Token + HTML Meta-Tag Scrape

### Step 1: Get Guest Token

```python
import json, urllib.request

BEARER = 'AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA'

req = urllib.request.Request(
    'https://api.twitter.com/1.1/guest/activate.json',
    method='POST',
    headers={
        'Authorization': f'Bearer {BEARER}',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
)
with urllib.request.urlopen(req, timeout=15) as r:
    guest_token = json.loads(r.read())['guest_token']
# → e.g. "2084964771523412325"
```

### Step 2 (optional): Get User ID via UserByScreenName

The GraphQL `UserByScreenName` query ID (`xmU6X_CKVnQ5lSrCbAmJsg`) is more stable
than `UserTweets`. Returns user metadata including `rest_id`.

```python
import urllib.parse

variables = {"screen_name": "clockincoin", "withSafetyModeUserFields": True, "withSuperFollowsUserFields": True}
features = {
    "responsive_web_twitter_blue_verified_badge_is_enabled": True,
    "verified_phone_label_enabled": False,
    "responsive_web_graphql_timeline_navigation": True
}
var_str = urllib.parse.quote(json.dumps(variables, separators=(',',':')))
feat_str = urllib.parse.quote(json.dumps(features, separators=(',',':')))

url = f"https://api.twitter.com/graphql/xmU6X_CKVnQ5lSrCbAmJsg/UserByScreenName?variables={var_str}&features={feat_str}"

req = urllib.request.Request(url, headers={
    'Authorization': f'Bearer {BEARER}',
    'x-guest-token': guest_token,
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'x-twitter-active-user': 'yes',
    'x-twitter-client-language': 'en',
    'Referer': 'https://twitter.com/'
})
# → data.data.user.result.rest_id = "2081534002427461632"
# → data.data.user.result.legacy.description, followers_count, statuses_count, etc.
```

### Step 3: Scrape Tweets from HTML (MOST RELIABLE)

```python
import re

url = 'https://twitter.com/clockincoin'
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
})

with urllib.request.urlopen(req, timeout=15) as r:
    html = r.read().decode('utf-8', errors='replace')

# Tweet text: ALWAYS use articleBody (includes t.co URLs; "text" variant truncates)
# CRITICAL: attribute order is content="..." THEN itemProp="articleBody"
# Reversed order (itemProp first) returns 0 matches on current X HTML
body_pattern = r'content="([^"]*)"\s+itemProp="articleBody"'
bodies = re.findall(body_pattern, html)

# Tweet IDs: extract from canonical URLs in meta tags (x.com, not twitter.com)
tweet_ids = list(dict.fromkeys(
    re.findall(r'https://x\.com/clockincoin/status/(\d+)', html)
))

# Pair tweet IDs with bodies by index (both appear in render order)
tweets = list(zip(tweet_ids, bodies))

# Contract addresses (EVM): 0x + 40 hex chars — search tweet text, not full HTML
CA_RE = re.compile(r'0x[a-fA-F0-9]{40}')
for tid, text in tweets:
    cas = CA_RE.findall(text)  # search per-tweet, not global HTML
```

### Response Structure (what you get)

The HTML page embeds tweet data in `<meta>` tags for SEO/SSR:

```html
<meta content="https://x.com/clockincoin/status/2084731391292657682" .../>
<meta content="Systems ready. Shift start imminent. $CLOCKIN mandatory." itemProp="text"/>
<meta content="https://x.com/clockincoin/status/2083006313941103093" .../>
<meta content="Official CA will be posted from this account at launch..." itemProp="articleBody"/>
```

Typical yield: 2–5 recent tweets per page load (pinned + recent).
Dedup by tweet ID. Unescape HTML entities (`&#x27;` → `'`, `&amp;` → `&`).

## Which Meta Tag: articleBody vs text

X renders TWO meta tags per tweet:
- `itemProp="text"` — tweet text **without** t.co URLs expanded (truncated)
- `itemProp="articleBody"` — tweet text **with** t.co URLs (full content)

**Always prefer `articleBody`** for CA extraction — the `text` variant may strip URL
fragments that contain contract addresses in link text.

Working regex (attribute order matters — X renders `content` BEFORE `itemProp`):
```python
body_pattern = r'content="([^"]*)"\s+itemProp="articleBody"'
bodies = re.findall(body_pattern, html)
```

Pattern `itemProp="articleBody"\s+content="..."` (itemProp first) returns **0 matches**
on current X HTML — the attribute order is reversed.

1. Fetch HTML every 10–15 seconds
2. Parse tweet texts + IDs
3. Compare against last-seen tweet ID (stored in DB)
4. If new tweet ID found → extract CA via `0x[a-fA-F0-9]{40}` regex
5. If CA found → pass to safety check → buy pipeline
6. If guest token expires (403/401 on GraphQL) → re-activate

## Limitations

- **No real-time push**: 10–15s polling delay vs X API streaming
- **Guest token expiry**: tokens expire after ~30 min of use; re-activate on auth errors
- **HTML structure changes**: X may change their SSR meta-tag format; monitor for empty results
- **Rate limiting**: aggressive polling (<10s) may trigger Cloudflare/X bot detection
- **Only public profiles**: protected accounts cannot be scraped
- **Limited history**: only recent tweets on first page (2–5 typically)

## Sniper Bot Adapter Architecture

The hoodsniper codebase (adapted as clockin-sniper) demonstrates the adapter pattern:

```
bot.py (entry point)
  ├── listener_x.py    ← SOURCE-SPECIFIC (X scraper)
  ├── trader.py         ← SOURCE-AGNOSTIC (Uniswap buy/sell)
  ├── engine.py         ← SOURCE-AGNOSTIC (TP/SL/trailing monitor)
  ├── safety.py         ← SOURCE-AGNOSTIC (dev/holder check via Blockscout)
  ├── dexscreener.py    ← SOURCE-AGNOSTIC (price/mcap/liq data)
  ├── agent.py          ← SOURCE-AGNOSTIC (LLM entry/exit decisions)
  ├── db.py             ← SOURCE-AGNOSTIC (SQLite state)
  └── control_bot.py    ← SOURCE-AGNOSTIC (Telegram panel)
```

### Monitor-Only Mode (no wallet needed)
When `LIVE_TRADE=0`, the bot runs without a Trader instance (`_trader = None`):
- No RPC connection, no wallet, no private key needed
- X listener still polls tweets, extracts CA, checks Dexscreener
- Safety check (Blockscout/RPC) is SKIPPED (needs `trader.w3`)
- Notif sends CA + mcap + liq + Dexscreener chart link — operator buys manually
- To go live: set `LIVE_TRADE=1` + fill `PRIVATE_KEY` + `SWAP_ROUTER02` in `.env`, restart PM2

### Uniswap Address Fetching (Robinhood Chain 4663)
- `@uniswap/sdk-core` v7+ ESM imports are BROKEN (`ERR_MODULE_NOT_FOUND` for `./addresses`)
- **Workaround**: use CJS `require()` instead of ESM `import()`
  ```javascript
  const m = require('@uniswap/sdk-core');
  const a = m.CHAIN_TO_ADDRESSES_MAP[4663];
  // a.swapRouter02Address → "0xcaf681a66d020601342297493863e78c959e5cb2"
  ```
- V2 router (`v2RouterAddress`) is NOT in the SDK for chain 4663 — only V3 SwapRouter02 exists
- Blockscout search for "router" returns meme tokens, not contract addresses — don't rely on it for V2 lookup
- If only V3 SwapRouter02 is available, `trader.py` V2 code paths are dead code (pool_type defaults to "v3")

### DB Schema Changes (X vs Telegram)
- `sources` table: `screen_name TEXT` instead of `chat_id INTEGER, topic_id INTEGER`
- New `x_tweets` table: `tweet_id TEXT PRIMARY KEY, screen_name TEXT, text TEXT, ca TEXT, ts INTEGER`
- `calls` table: `sender_name` stores X screen_name (was Telegram caller name)
- Seed sources from `X_TARGETS` env var (comma-separated screen names) instead of `SEED_GROUP_ID`

## Bearer Token

The bearer token is X's public web client token, hardcoded in their frontend JavaScript.
It is not a secret — it's the same token the X web app uses for unauthenticated browsing.
It has been stable for years and is widely used in open-source X scraping libraries.

## Robinhood Chain V2 Router (Blockscout Discovery)

The Uniswap SDK does NOT include `v2RouterAddress` for chain 4663. However, a verified
`UniswapV2Router02Robinhood` contract EXISTS on-chain at `0x07E9002B1549bE8E5A4f94AD0c9CA586Cf7078a6`.

Discovery method:
1. Blockscout search API: `GET /api/v2/search?q=UniswapV2Router02` → returns ~13 results
2. Many are scam tokens named "UniswapV2Router02" — filter by `is_verified: true`
3. The real one is named `UniswapV2Router02Robinhood` (with "Robinhood" suffix)
4. Verify: `GET /api/v2/addresses/0x07E9002B...` → `is_contract: true, is_verified: true, name: "UniswapV2Router02Robinhood"`

This means `trader.py` V2 code paths are NOT dead code — both V2 and V3 routers are available
on Robinhood Chain. Dexscreener `labels` field determines which pool type each pair uses.

## xurl CLI Alternative

If `xurl` is installed and authenticated (OAuth 2.0), it provides a cleaner API:
```bash
xurl user @clockincoin          # user info
xurl search "from:clockincoin"  # recent tweets
```
Requires X developer app setup (free tier: 1 read per 15 min — too slow for sniper).
See `social-media/xurl` skill for full setup guide.
