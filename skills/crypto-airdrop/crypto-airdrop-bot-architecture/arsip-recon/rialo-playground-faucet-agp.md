# Rialo Playground faucet + AGP bot (thor of tmail temp-mail) — deploy notes

Rialo Playground (playground.rialo.io) faucet/points farm + Agent Grand Prix (AGP) betting. Verified Aug 2026. Bot lives `/root/rialo-bot` (sentinel.js faucet loop + AGP auto-bet + Predict monitor, lib.js API client, dashboard_server.js).

## Auth = session cookie (NOT Bearer JWT)
- `api.playground.rialo.io` accepts the NextAuth cookie `__Secure-authjs.session-token` DIRECTLY (no token exchange). Earlier assumption "need Bearer via interceptor" was WRONG — just send the cookie.
- Cookie is httpOnly (JS `document.cookie` can't read it — the `copy(...)` console trick fails). Operator grabs it manually: F12 → Application → Cookies → playground.rialo.io → `__Secure-authjs.session-token`. Expires ~30 days, NO auto-refresh.
- Bot filters raw pasted cookie automatically: regex `__Secure-authjs\.session-token=([^;]+)` strips the `Name=`, other cookies, and `Domain/Path/Expires/HttpOnly` trailer.

## Three APIs
- `api.playground.rialo.io` — `/faucet` (POST {}), `/points/me` ({balance,rank}), `/keys/load` (publicKey+balance). Auth: cookie.
- `api.agp.onlatch.com` — `/track/tracks`, `/track/tracks/{id}`, `/book/bet {marketId,outcomeId,stakeUsd}`. Auth: Bearer `pg_token`.
- `pg_token` obtained from `GET playground.rialo.io/api/return-token?return=https://agp.onlatch.com` → parse `pg_token=` from the 302 Location header (redirect:manual).

## Faucet RATE LIMIT (verified from response headers)
- `x-ratelimit-limit: 5` → MAX 5 claims per ~1h window PER ACCOUNT (`x-ratelimit-reset` ~3372s).
- On 429 the server returns `retry-after` (seconds = remaining window). Spamming (15s interval like the source bot) is USELESS — it just pushes retry-after up to ~52 minutes. You still only get 5/hour/account.
- Fix pattern in faucetLoop: read `retry-after` (surface it from the fetch wrapper — return `retryAfter` + `rlRemaining` alongside status), keep per-account `faucetCooldown[email]` and SKIP the account until its window resets. Don't blind-retry. Max realistic ≈ 5 × N_accounts per hour.
- INTER-ACCOUNT STAGGER (Aug 2026, operator request): the faucet CDN is SLOW (~30s per claim per a friend's timing). With many accounts, firing them back-to-back (old gap 0.4–0.8s) piles requests onto the slow CDN. Add a 2–3s randomized gap BETWEEN accounts in the faucet loop — `await sleep(gapMin + rand*(gapMax-gapMin))` — configurable via `config.faucetGapMinSec` (default 2) / `faucetGapMaxSec` (default 3). Random (not fixed) keeps the cadence natural. This is SEPARATE from and stacks with the 429 cooldown guard: stagger prevents CDN pile-up, cooldown prevents rate-limit spam.
- FAUCET ≠ POINTS. Faucet only tops up `$RIALO` betting capital; airdrop points come from AGP betting. Points stay at signup value (20) until you bet — and AGP races are often empty (`aktif=0`).

## Dashboard perf pitfall (matters for any multi-account status dashboard hitting a slow API)
- `/points/me` and `/keys/load` are SLOW (~27s each). Fetching all accounts in one `Promise.all` floods the API → every request times out → dashboard shows empty (`poin=-`).
- Fix: background refresh loop (setInterval) fills an in-memory CACHE; the HTTP endpoint serves the cache instantly (never blocks the request on the upstream fetch). Use a concurrency limiter (mapLimit, ~3 parallel), keep a `PREV` cache so a failed refresh RETAINS last-good data (mark `stale`) instead of blanking it, and fetch the slow `keys/load` only ONCE per account (skip if publicKey already known). First fill takes ~2 min for ~11 accounts; that's expected.
- Serve HTML via explicit route only; bind `0.0.0.0`; mask emails in the UI (`u.slice(0,ceil/2)+'***'+@domain`) when the operator will screenshot/share it.

## templatemo dashboards
Operator likes swapping templatemo.com themes into bot dashboards. Download `https://templatemo.com/download/templatemo_<NNN>_<name>`, lift the `:root` palette + Google Font links + section classes, rebrand the logo/title/footer strings (operator will ask to rename e.g. "MACHINA" → "AUTO FARM"). Keep the JS data-binding; only restyle. tm-631 Kinetic (Onyx/Acid-Violet) and tm-632 Machina (Hyper-Carbon/Neon-Cyan) used here.
