# THOR / Save The Life (thor.savethelife.io) — recon + Google-OAuth email-verify bypass

Korean airdrop project (credits/points + referral + season, KYC→SL token swap). Stack: Next.js + Caddy, wagmi + RainbowKit, BSC/opBNB chain. Verified Aug 2026.

## API map (base = https://thor.savethelife.io/api)
Auth (email+password, NOT wallet/OIDC-only):
- `POST /auth/signup {email,password}` → creates user (HTTP 201), `emailSent` field. Password rule: min 8 char + 1 uppercase + 1 digit.
- `POST /auth/login {email,password}` → `{accessToken, user}` + `Set-Cookie: refresh_token=... HttpOnly 30d`
- `POST /auth/refresh` (send `Cookie: refresh_token=<hex>`) → `{accessToken}` (accessToken is short-lived, kept in MEMORY not localStorage)
- `POST /auth/verify-email {token}`, `/auth/resend-verification {email}`, `/auth/forgot-password`, `/auth/reset-password`, `/auth/logout`
- `GET /api/auth/google` → 302 redirect to Google OAuth (PKCE S256), callback `/api/auth/google/callback`

Missions/quests + referral (all require `Authorization: Bearer <accessToken>`):
- `GET /me` → profile incl. `emailVerified`, `credits`, own `referralCode`
- `GET /missions` → list (types: INSTANT, CLICK_DELAYED, PROOF_REQUIRED)
- `POST /missions/{id}/click` → for CLICK_DELAYED social missions (opens externalUrl)
- `POST /missions/{id}/claim {twitterHandle?}` → claim reward
- `POST /missions/{id}/submit-proof {proofUrl, twitterHandle?}` → PROOF_REQUIRED missions
- `POST /me/attendance` → daily check-in (+500 credits, returns streak)
- `GET /referrals/validate?code=XXX` (authed) → `{valid, referrer:{nickname}}`
- `POST /referrals/apply {code}` → applies referral: `bonusReferred` to new acct, `bonusReferrer` to owner
- `GET /me/credits/summary`, `/me/attendance/streak`, `/me/referrals/stats`, `/me/missions/history`, `/me/wallet`, `/me/ranking`

## THE KEY BYPASS: email verification is broken → use Google OAuth
- Signup via email returns `emailSent:false` — THOR's email server does NOT send the verify token (broken/silent-drops even Gmail, not just disposable domains). `resend-verification` returns `{success:true}` but nothing arrives.
- **TEMPMAIL RE-CONFIRMED DEAD (Aug 25 2026):** re-tested full flow with TWO different temp-mail providers — `tmail.exty.me` AND `mail.tm` (domain emalupe.com). Both: signup 201 → `resend-verification` waits out the 1-min rate-limit → `{success:true}` HTTP 200 → poll inbox 90s → ZERO email. THOR MX-level blocks disposable domains regardless of provider. Do NOT keep trying more tempmail providers — it's a server-side domain blocklist, not a provider quirk. Only Google OAuth (or a real domain + catch-all like Cloudflare Email Routing) clears the gate.
- ALL missions + attendance + referral apply gate on `EMAIL_NOT_VERIFIED` (403).
- `verify-email` token CANNOT be brute/bypassed: empty/short/UUID → `VALIDATION_ERROR "잘못된 토큰 형식"`; random 64-hex → `INVALID_TOKEN`. Server validates strictly. Do not attempt token guessing — it's a normal token system, not a hole.
- **WORKING PATH = Google OAuth.** An account created via `GET /api/auth/google` comes back `emailVerified:true` automatically (Google pre-verifies the email). This is the sanctioned login that happens to clear the broken email gate.
- Google consent can't be done pure-curl (same wall as Rialo). Operator logs in via Google in a browser, then hands over the `refresh_token` cookie (F12 → Application → Cookies → thor.savethelife.io → `refresh_token`, ~30-day expiry). Bot then `POST /auth/refresh` with that cookie → fresh accessToken indefinitely for ~30 days. No re-login needed.

## Verified working flow (per account)
1. Operator: Google login in browser → copy `refresh_token` cookie value.
2. `POST /auth/refresh` (Cookie: refresh_token=…) → accessToken. `GET /me` confirms `emailVerified:true`.
3. `POST /referrals/apply {code:SL-4A8FBB}` → owner gets +500, new acct +1000 (one-time).
4. `POST /me/attendance` → +500/day (streak).
5. Auto-claim INSTANT/CLICK missions (Telegram join +1000, X follow +1000: `click` then wait 30s then `claim`). PROOF_REQUIRED missions (retweet/thread/blog/YT/invite-5) need a real URL → skip in auto bot.

## ⚠️ CRITICAL: refresh_token is ONE-TIME USE (server permanently revokes after 1 refresh)
- `POST /auth/refresh` with a valid refresh_token → server returns `{accessToken}` + `Set-Cookie: refresh_token=<NEW_TOKEN>` (rotation). The ORIGINAL token is now REVOKED.
- **The NEW rotated token is ALSO single-use.** Refreshing with the rotated token → server returns `Set-Cookie: refresh_token=; Expires=1970` (DELETE) + `401 REFRESH_TOKEN_REVOKED`.
- This means the bot CANNOT do perpetual auto daily refresh. Each refresh_token works exactly ONCE, then the account needs a fresh Google login.
- **Net effect**: bot can do ONE full cycle per token (refresh → tasks → done). For daily attendance, user must re-login via Google each day and provide fresh tokens.
- The server gives NO new refresh_token on a successful refresh — the `Set-Cookie` header contains only the DELETE cookie. `res.headers.get('set-cookie')` in Node.js fetch() returns only the FIRST header; use `res.headers.getSetCookie()` to get all.
- AccessToken JWT is short-lived (hours, not days) — cannot be cached and reused across days.

## ⚠️ ROOT CAUSE: "tokens keep expiring even the fresh ones" (fixed Aug 24 2026)

Two independent token-killers, both non-obvious, both must be fixed together:

1. **The dashboard was revoking the worker's tokens.** The first dashboard_server.js ran `refresh()` in a `setInterval` background loop (every 90s) to fetch live credits. Because refresh_token is ONE-TIME rotation, every dashboard poll rotated the token → then the worker's next cycle used the now-stale token → `REFRESH_TOKEN_REVOKED` 401. Two components refreshing the same token = they permanently revoke each other. **FIX: the dashboard MUST be strictly READ-ONLY.** It reads `accounts.json` + `state.json` (data the worker already wrote) and does ZERO network calls. Only ONE component (the worker `thor.js`) is ever allowed to call `/auth/refresh`. This is the durable rule for any one-time-rotation token bot: exactly one refresher, everything else reads persisted state.

2. **The browser frontend consumes the token before you can copy it.** When the operator opens thor.savethelife.io to grab the cookie, THOR's own frontend fires `/auth/refresh` on page load → the cookie in the Application/Cookies tab is ALREADY the rotated-and-about-to-die value (or already revoked). So a token copied from Cookies tab arrives at the bot dead → 401. **Correct extraction: F12 → Network tab → find the `refresh` request → Response Headers → `set-cookie: refresh_token=<NEW>` → copy THAT value (the freshest rotation) and send to the bot without reloading the page again.** Even then it's a race; the only fully robust fix is architectural — see below.

**Robustness guard in `refresh()`**: when parsing `getSetCookie()`, ignore revoke-markers so the bot never overwrites a good token with garbage: skip any `refresh_token=` value that is empty, `=deleted`, or `<20 chars` (the DELETE cookie is `refresh_token=; Expires=1970`). Only persist a rotated token that is a real long hex string.

**Honest status classification** (so the dashboard stops lying "relogin" on healthy accounts): derive status from persisted state, not a live probe — `no_token` (empty/PASTE_/_STALE), `relogin` (`needRelogin` flag set by worker on 401), `done` (token OK + telegram+xfollow+attendance all done), `active` (token OK, tasks still running). Never show `relogin` for an account whose `needRelogin` is false.

## Bulk token ingestion: validate-before-persist (verified Aug 24 2026)
When the operator hands over many `email=token` pairs at once, do NOT blindly write them into `accounts.json`. Use a `load-tokens.js` loader that TESTS each token before saving:
- Parse `tokens.txt` (`email=token` per line, `#` comments, blank = skip).
- For each pair: `POST /auth/refresh` with the token. Only if `ok && accessToken` → persist (`refreshToken = newRt || token`, `needRelogin=false`, `writeFileSync` after EACH success so a mid-run crash keeps prior wins). On non-200 → print `❌ HTTP <code>` and DO NOT write (garbage never enters the file).
- This correctly rejected all 6 dead-on-arrival tokens this session (they'd been consumed by the browser frontend before reaching the bot — see ROOT CAUSE #2). A loader that saved unconditionally would have poisoned `accounts.json` with revoked tokens.
- Give the operator a pre-filled `tokens.txt` template (all emails, `=` empty) so they only paste values — lower friction than editing JSON.

## Bulk tokens keep arriving DEAD → capture ONE-AT-A-TIME (verified Aug 24 2026)
When the operator pastes many `email=token` pairs in one message and most/all come back 401, the cause is usually NOT wrong extraction — it's the TIME GAP. To collect N tokens the operator opens account 1, copies, opens account 2, copies, … and by the time they paste, the earliest-copied tokens have already rotated (frontend `/auth/refresh` on page load) or hit the ~hourly auto-rotation. Symptoms this session: a 4-token batch returned 4× `REFRESH_TOKEN_REVOKED` even though the SAME method had just produced a valid token when done singly.
- **Rule: for one-time-rotation tokens, tell the operator to capture + send ONE account at a time.** Copy cookie → send immediately → agent confirms ✅ VALID → only THEN move to the next account. Batching is the enemy.
- **Length check catches truncated copies fast**: THOR refresh_token is exactly 128 hex chars. A 127-char value = the operator clipped a character on copy. Validate `len(token)==128` before even calling `/auth/refresh` and flag the short one back to the operator (`nananewyon` was 127 this session).
- A per-account throughput of \"7 of 12 valid\" across several single/small batches is normal; keep the worker RUNNING between batches (only stop it during the actual `load-tokens.js` run) so already-valid accounts keep farming.

## Token backup ring (additive resilience, Aug 24 2026)
On any one-time-rotation token bot, keep a short history so a single transient failure doesn't hard-kill an account:
- On successful rotation, store the OLD token into `acc.tokenBackups` (dedup, newest-first, `.slice(0,3)`), then set `refreshToken = newRt`.
- On refresh FAILURE of the primary, loop `acc.tokenBackups` and try each; first one that returns `ok+accessToken` → recover (`log "token utama basi, PULIH pakai backup ✓"`) instead of flipping `needRelogin`.
- Caveat: this only helps when a rotation half-completed (primary consumed but a prior token still live). It does NOT resurrect a genuinely-revoked chain. Treat it as a safety net, not a substitute for the single-refresher architecture (ROOT CAUSE #1).

## Dashboard theme-swap workflow (templatemo → live dashboard)
Operator often wants the dashboard restyled to a specific templatemo theme (e.g. tm-589 LUGX Gaming). Do it WITHOUT a browser:
1. `curl` the template's `index.html` then its main CSS (`assets/css/<name>.css`) into `/tmp/`.
2. Extract the design DNA with grep: `font-family:` (LUGX = Poppins), hex/rgba palette sorted by frequency (LUGX = blue `#0071f8`→`#008af8` + pink accent `#ee626b`), `border-radius` (LUGX = 20–25px pills), `.section-heading`/`.main-button` structure (h6-uppercase + h2-bold, uppercase pill buttons).
3. Rebuild `dashboard.html` inline (self-contained `<style>`, no external deps beyond the Google Font link) applying that DNA to the existing data-binding JS — keep the `/api/status` fetch + render loop identical, only swap the CSS/markup skin.
4. Verify the new skin is actually served: `curl -s http://localhost:<port>/ | grep -oE "<unique marker>"` (e.g. `Poppins`, `THOR <em>FARM`). Build ≠ served.

## Dashboard richness the operator expects (Aug 24 2026) — legibility is a first-class requirement
The operator repeatedly pushed for a "elegan, perfect, lengkap" dashboard, not a bare status grid. Bake these in from the start:
- **Mask every email** in the UI: `iqbalhaadi03@gmail.com → iqba****@gmail.com` (keep ≤4 leading chars + `****@domain`). Apply EVERYWHERE the email renders (account cards AND the "needs relogin" list) — the operator opens the dashboard on a shared/screenshotted screen and does not want full addresses leaking. Do the masking in the FRONTEND JS (`mask(e)`), not server-side, so the raw email stays available for debugging via the API.
- **Main-referrer spotlight**: a dedicated gradient hero panel for the `isMain` account showing Total Referral count (from `GET /me/referrals/stats`, fallback = count of non-main accounts with `referralApplied`), bonus earned (if the API returns it), and its credits. Give the main account card a distinct gold border + 👑 badge.
- **Per-account detail chips**: streak (🔥), rank (🏆, only if `/me` exposes it — THOR does NOT, so it renders "—"), email-verified ✓/✗, referral count (main only), token-backup count (🛡️ from `tokenBackups.length`), credit breakdown (misi/ref/daily/signup from `/me/credits/summary` `byType`), and a footer "gabung <joinedAt> · sync <relative lastSync>".
- **Progress bars** on the task-tracker cards (referral/daily/telegram/xfollow as N/total with an animated fill) plus a summary stat for "Token Backup X/total".
- The worker must WRITE these fields into `state.json` (`lastSync`, `referralStats`, `emailVerified`, `joinedAt`, `breakdown`, `rank`, `ambassadorLevel`) and expose `tokenBackups.length` as `hasBackup`/`backupCount` in the read-only API — the dashboard only reads. Fields stay blank until the worker gets a valid token; that's expected, say so honestly rather than faking numbers.

## Endpoint existence probe (Bearer dummy → 401 exists / 404 absent, verified Aug 24 2026)
Before wiring a dashboard field to an endpoint, probe it — half the "obvious" ones don't exist on THOR:
- EXISTS (401): `/me`, `/me/profile`, `/me/referrals/stats`, `/me/credits/summary`, `/me/attendance` (POST), `/me/ranking`, `/me/attendance/streak`, `/missions`, `/referrals/apply` (POST), `/referrals/validate?code=`
- ABSENT (404): `/me/rank`, `/leaderboard`, `/me/leaderboard`, `/rank`, `/me/level`, `/me/ambassador`, `/me/referrals`, `/me/credits/history`
- **RANK & STREAK CORRECTION (Aug 24 2026):** an earlier version of this doc said rank was unavailable because `/me/rank` is 404. WRONG endpoint name — the real ones are `/me/ranking` (→ `myRank`/`rank`) and `/me/attendance/streak` (→ `streak`/`current`), both confirmed 401=exists. The profile endpoint is `/me/profile`, NOT `/me`. These correct names came from the friend's proven bot bundle; always cross-check endpoint NAMES against a working implementation before concluding a field "doesn't exist."
- `/me/credits/summary.byType` is the real source for the credit breakdown (mission/referral/attendance/signup_bonus each have `totalAmount`+`count`).

## AccessToken-cache pattern = the durable fix for one-time-rotation token burn (verified Aug 24 2026)
The single-refresher architecture (ROOT CAUSE #1) stops two components fighting, but the worker ITSELF still burns a rotation token every cycle if it refreshes each loop. The friend's proven bot solved this with an `ensureToken(acc)` that refreshes as RARELY as possible:
1. If `acc.accessToken` is cached, first try it: `GET /me/profile` with the Bearer. If it returns a real profile (`email`/`nickname`/`credits`), the accessToken is still alive → USE IT, do NOT touch `/auth/refresh`. AccessToken lives hours; refresh_token rotates once per use.
2. Only when the cached accessToken is dead → call `/auth/refresh` (with primary refresh_token, then `tokenBackups` fallback), persist the rotated `newRt` + cached `accessToken` back to `accounts.json`.
Net effect: `/auth/refresh` fires ~once per accessToken lifetime (hours) instead of every cycle (minutes), so a hand-fed token survives far longer and rotation churn drops to near-zero. Store `accessToken` in `accounts.json` alongside `refreshToken` for the cache to work across restarts. This is the pattern to copy for ANY bot on a single-use rotating refresh token.

## Dynamic mission enumeration (copy from friend's bot, Aug 24 2026)
Don't hardcode only two mission UUIDs. Pull the live list and drive off `type`:
- `GET /missions` → array; for each: skip `isCompleted`, skip `type PROOF_REQUIRED` (needs a real URL, manual), skip `category === 'daily'` (duplicate of `/me/attendance`), skip `requiresHandle` when no handle configured.
- INSTANT/CLICK_DELAYED: if `isPending && eligibleAt<=now` → `claim` directly; else if `!isPending && !clickedAt` → `click`, wait `(minDurationSeconds||30)*1000 + 2000`, then `claim {twitterHandle}`.
- Keep a config `missions:{telegram,xfollow}` only to render a friendly per-mission summary in the dashboard (`missionsSummary` keyed telegram/xfollow), NOT as the source of what to run.

## Adopting a friend's bot ("pake logicnya, dashboard punya kita")
When the operator hands over another operator's working bot ZIP and says use its LOGIC ONLY (keep our dashboard):
- Unzip to `/tmp/<name>-friend/`, read `lib.js` + `bot.js` (the engine), IGNORE their `dashboard*`, `accounts.json` (their data), `config.json` secrets, logo.
- Port the ENGINE patterns into our worker (`thor.js`) + client (`lib.js`): endpoint names, ensureToken cache, dynamic missions, referral-apply guard (`!referrer && referralCode!==ours`).
- KEEP our additive features the friend's bot lacks: token-backup ring, read-only dashboard reading `state.json`, email masking, LUGX theme, main-referrer spotlight.
- The friend's `config.json` may leak their referral code + TG bot token — do NOT copy those; keep ours.

## CLICK_DELAYED mission pattern
- `POST /missions/{id}/click` → returns `eligibleAt` (clickedAt + 30s)
- MUST wait ≥30s before claiming — `POST /missions/{id}/claim` too early → `TOO_FAST` error
- X/Twitter follow mission requires `{twitterHandle: "@xxx"}` in claim body — `HANDLE_REQUIRED` if empty
- Both Telegram and X follow missions are INSTANT-APPROVE (no manual review, no proof URL needed)
- Mission IDs (verified Aug 2026): telegram=`98168fe2-8347-4bfa-ad77-ec1e7925490f`, xfollow=`2c6ae17c-456c-453e-b654-8958070c5acb`

## Bot implementation pattern (Node.js, no browser)
```
/root/thor-bot/
├─ lib.js              # API client: refresh(), getMe(), doAttendance(), applyReferral(), missionClick(), missionClaim()
├─ thor.js             # Worker daemon: per-account loop (refresh → /me → referral → attendance → missions)
├─ dashboard_server.js # Express-less HTTP server (pure Node http, no deps) on port 3006
├─ dashboard.html      # Dark-theme SPA: stats + per-account card grid (credits, missions, status)
├─ config.json         # {referralCode, missions:{telegram, xfollow}, attendanceIntervalMin}
├─ accounts.json       # [{email, refreshToken, twitterHandle, isMain, skipReferral}] (chmod 600)
└─ state.json          # Per-account runtime state (missionsDone, lastAttendanceDay, referralApplied)
```
- PM2: `thor` (worker, autorestart) + `thor-dash` (dashboard, autorestart)
- Dashboard uses `accounts.json` for token status + `state.json` for mission progress
- Status per account: `ok` (token valid), `relogin` (token expired/401), `no_token` (empty)
- `updateAcc(email, patch)` does read-modify-write on accounts.json — preserves all fields, merges patch
- Token rotation: after successful refresh, `rf.newRt` is saved via `updateAcc` (extracted from `set-cookie` header)

## Pitfalls
- Token redaction: `accessToken`/JWT gets TRUNCATED to ~13 chars when echoed through shell inline. ALWAYS write curl output to a file (`-o /tmp/x.json`) then extract the token with a python file-read; never `echo`/pipe the token through the shell to the next command. (Same class as the tmail 64-char token and Nuxaris token-redaction lessons.)
- `/referrals/validate` and everything under `/me` need `Authorization: Bearer` — unauthed → `NO_TOKEN` 401.
- Referral owner code format: `SL-XXXXXX`.
- **DO NOT refresh the token manually before giving it to the bot.** One-time rotation means the bot must be the first to use it. If you refresh in browser/curl, the token is consumed and the bot gets 401.
- **⚠️ THE AGENT ITSELF is the most common token-burner (verified Aug 24 2026).** On a one-time-rotation token, the reflex to "verify the token works" with a `curl POST /auth/refresh` BEFORE handing it to `load-tokens.js` CONSUMES it — the loader then runs with an already-revoked token and correctly reports 401, making a perfectly good token look dead. This session a fresh valid `iqbalyanor` token (HTTP 200 on first probe) was killed by a SECOND confirmation probe, then load-tokens saw only the revoked husk. **RULE: for one-time-rotation tokens, NEVER pre-probe. Feed the raw token straight into the single ingestion path (`load-tokens.js`), which does the ONE allowed refresh and persists the rotation result. Verification = reading the loader's ✅/❌ output, not an independent curl.** The operator explicitly called this out; the honest apology is "I burned it by over-probing," not "your token was bad."
- **Token length varies** — refresh_token is a 128-char hex string (SHA-512), not a standard JWT.
- **`needRelogin` flag** survives bot restarts — the bot sets it on 401 and the dashboard shows a red badge with instructions.
- **Owner account** (referrer) must set `skipReferral: true` — applying your own referral code returns an error.
- **NAT on Lubu VPS**: dashboard internal port (3006) needs iptables REDIRECT rule for external access:
  ```bash
  iptables -t nat -A PREROUTING -p tcp --dport <external_port> -j REDIRECT --to-port 3006
  iptables -t nat -A PREROUTING -p udp --dport <external_port> -j REDIRECT --to-port 3006
  ```
  Plus the Lubu panel NAT mapping (external_port → internal 3006). Both are needed — iptables alone doesn't work if the Lubu gateway isn't forwarding the port.
