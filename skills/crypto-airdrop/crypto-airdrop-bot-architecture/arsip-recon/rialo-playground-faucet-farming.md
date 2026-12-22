# Rialo Playground — Faucet Farming & AGP Betting (VERIFIED Aug 23 2026)

Rialo Playground (`playground.rialo.io`) — L1 testnet by Subzero Labs/CBOE, POINTS system (pre-airdrop signal). This reference CORRECTS earlier recon assumptions that were WRONG.

## Corrected findings (earlier recon was wrong)

### 1. AUTH = COOKIE, not Bearer JWT (CRITICAL correction)
Earlier recon claimed you need a console interceptor to grab a `Authorization: Bearer <JWT>`. **WRONG.** The backend `api.playground.rialo.io` **accepts the NextAuth session cookie directly**:
```
headers: { cookie: '__Secure-authjs.session-token=<value>' }
```
No token exchange needed for Playground endpoints. Just forward the cookie. (The Bearer/`pg_token` path is ONLY for the separate AGP betting API — see below.)

### 2. Faucet has NO tight cooldown — spam WORKS
Proven from a working bot's logs: `/faucet` succeeds every **~12–15 seconds**, no 429, no cooldown error. Each call returns `{amount:1, txSignature}` = +1 $RIALO. Config used: `faucetIntervalSec: 15`. Rate-limit is NOT enforced on faucet (unlike Nuxaris).

### 3. Faucet ≠ POINTS (the key distinction)
- `/faucet` → gives **$RIALO test token** (spend/betting capital). Does NOT raise airdrop points.
- Points stay flat (e.g. `poin=20`) no matter how many faucet calls.
- **Points come from AGP (Agent Grand Prix) betting**, a separate app: `api.agp.onlatch.com`. Bet on races → points move.

### 4. Cookie is httpOnly — JS cannot read it
`document.cookie` returns nothing for `__Secure-authjs.session-token` (httpOnly flag). Console auto-copy scripts FAIL. Operator MUST extract manually:
- **Application tab** → Cookies → `https://playground.rialo.io` → double-click Value of `__Secure-authjs.session-token` → Ctrl+C.
- If split into `.0` and `.1` rows → concatenate `.0`+`.1` (no space).
- Fallback: **Network tab** → refresh → filter `session` → any request → Request Headers → `cookie:` line → copy after `__Secure-authjs.session-token=`.

## API map (3 APIs)

| API | Auth | Endpoints |
|---|---|---|
| `playground.rialo.io` (NextAuth) | Google OIDC session | `GET /api/auth/session` (verify), `GET /api/return-token?return=<url>` (→ pg_token in redirect Location) |
| `api.playground.rialo.io` | session cookie | `POST /faucet` (body `{}`), `GET /points/me` (→ `{balance,rank,totalAccounts,claimable}`), `POST /keys/generate`, `GET /keys/load` |
| `api.agp.onlatch.com` | Bearer `pg_token` | `GET /track/tracks`, `GET /track/tracks/{id}`, `POST /book/bet` (body `{marketId,outcomeId,stakeUsd}`), fallback `POST /track/tracks/{id}/bet` |

### pg_token derivation (for AGP only)
```
GET playground.rialo.io/api/return-token?return=https%3A%2F%2Fagp.onlatch.com  (redirect:manual)
→ read Location header → regex /pg_token=([^&\s]+)/ → use as Bearer for api.agp.onlatch.com
```

## Bot architecture (proven, deployed at /root/rialo-bot)
- `sentinel.js` — main daemon: verify session → read points (alert on rise) → AGP watch + auto-bet, PLUS a fast separate `faucetLoop()` every `faucetIntervalSec` (15s). Monitors Rialo Predict launch.
- `lib.js` — API client for all 3 APIs (`session`, `points`, `faucet`, `getPgToken`, `agpTracks`, `agpPlaceBet`).
- `bot.js` — simpler faucet-only daemon (60min interval), legacy.
- `accounts.json` — `[{email, cookie, needRelogin, lastPoints, rank}]`, chmod 600.
- `config.json` — `{faucetIntervalSec:15, sentinelIntervalMin:5, autoBet:{enabled,stakeUsd:1,strategy:'favorite'}, telegram}`.
- Auto-bet strategy: `favorite` (lowest odds), `random`, or `longshot` (highest odds).
- 401 on faucet/session → mark `needRelogin`, TG alert, **stay alive** (don't crash). Cookie session expiry ~30 days (`expires` field in `/api/auth/session`).
- PM2: `rialo-sentinel` + `rialo-dash` (dashboard port 8091), `autorestart:true`, `max_memory_restart:150M`.

## Deploy checklist
1. `cp` bot to `/root/rialo-bot`, wipe previous operator's `logs/*` + `sentinel-state.json` + `accounts.json`.
2. Write operator's emails into `accounts.json` with `cookie:"PASTE_..."` placeholder, chmod 600. Dedup emails.
3. Operator extracts cookie per account (httpOnly manual method above).
4. Test ONE account first: verify `session().ok`, faucet returns `txSignature`, `points()` reads balance — before `pm2 start`.
5. `pm2 start ecosystem.config.js && pm2 save`.

## Dashboard pattern — CRITICAL: background refresh, never fetch-on-request

Rialo API is SLOW: `/points/me` and `/keys/load` each take **~27s** per account (measured); `/api/auth/session` is fast (~400ms). Naive fetch-on-request → `/api/status` blocks 90s+ and page shows nothing.

Fix (dashboard_server.js background-cache design):
1. Module-global `CACHE={updated,accounts,building}` refreshed by a **background `setInterval(refresh,60000)`** loop kicked once on `server.listen`.
2. `/api/status` reads CACHE and returns **instantly** (adds faucet/bet counts parsed from sentinel log on the fly).
3. `refresh()` fetches ALL accounts in **parallel** (`Promise.all(accs.map(fetchOne))`), and within each account runs the two slow calls (`points`+`keysLoad`) in parallel too. Total ≈ one slow-call (~35s) once, not N×55s serialized.
4. Wrap every upstream call in `withTimeout(promise,ms,fallback)` race so one hung account can't stall the batch.
5. `server.listen(PORT,'0.0.0.0',...)` — bind 0.0.0.0 for NAT reachability.
6. Faucet/bet totals parsed from `logs/sentinel-out.log` regex on emoji lines (`💧 email: FAUCET +N $RIALO (tx...)`, `💸 email: BET`).

## Operator UI/workflow preferences (captured Aug 23 2026)
- **Mask emails in dashboards**: show ~half then `****@domain` (e.g. `iqbal****@gmail.com`). Never full email in UI. Client-side: `u.slice(0,ceil(u.len/2)) + '*'.repeat(max(3,...)) + '@' + domain`.
- Operator supplies a **specific HTML template** (e.g. templatemo-631-kinetic) and wants the dashboard built ON that aesthetic. Download it (`curl -sL templatemo.com/download/templatemo_631_kinetic -o k.zip`), lift its CSS palette + fonts (Syne + JetBrains Mono; Onyx #08080A + Acid-Yellow #D0FF00 + Soft-Orange), reskin the live dashboard. Deliver visibly "beda dari punya temen".
- Operator banks many Gmail accounts and pastes cookies raw/messy — dedup emails, accept any cookie paste format (regex-extract), verify ONE account live (session 200 + faucet 201 + points) before declaring success, then `pm2 start` all.
- NAT on Lubu.biz: internal listen port must be mapped external in the web panel (operator does it in panel, gives external port e.g. 21464→3005). **HTTP 000 when curling the VPS's OWN public IP from inside the VPS = hairpin-NAT, NOT a failure** — dashboard is fine; confirm reachability from operator's phone instead.

## Pitfalls
- Don't promise Bearer-token interception for Playground — cookie forwarding is the real auth (only AGP needs pg_token).
- Don't assume faucet cooldown from Discord rumor — measure from live response; faucet had none.
- Faucet farming alone does NOT move airdrop points — must bet on AGP for points.
- httpOnly cookie can't be auto-copied via JS — always give the operator the manual Application/Network tab method.
