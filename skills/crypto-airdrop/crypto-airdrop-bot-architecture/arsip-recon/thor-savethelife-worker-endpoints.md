# THOR (thor.savethelife.io) — Verified Worker Endpoints, Token Ingestion Discipline & Dashboard Conventions

Session: 2026-08-24. Supersedes my earlier wrong conclusion that "THOR has no rank/streak endpoint".

---

## 1. VERIFIED ENDPOINT MAP (source: a working third-party client, then probe-confirmed)

Base: `https://thor.savethelife.io/api`

| Purpose | Endpoint | Notes |
|---|---|---|
| Refresh session | `POST /auth/refresh` (cookie `refresh_token=<hex128>`) | ONE-TIME ROTATION: consumes+revokes on use, returns new token in `set-cookie` |
| Profile | `GET /me/profile` | **NOT `/me`** — returns `email, nickname, credits, referralCode, referrer, emailVerified, createdAt` |
| Rank | `GET /me/ranking` | field `myRank` |
| Streak | `GET /me/attendance/streak` | field `streak` / `current` |
| Credits breakdown | `GET /me/credits/summary` | `total` + `byType.{mission,referral,referral_2nd,attendance,signup_bonus}` each `{totalAmount,count}` |
| Referral stats (owner) | `GET /me/referrals/stats` | how many accounts used your code |
| Daily check-in | `POST /me/attendance` body `{}` | +500/day |
| Missions list | `GET /missions` | array with `id,title,type,category,isCompleted,isPending,clickedAt,eligibleAt,minDurationSeconds,requiresHandle,rewardCredits` |
| Mission click | `POST /missions/{id}/click` body `{}` | starts CLICK_DELAYED timer |
| Mission claim | `POST /missions/{id}/claim` body `{}` or `{twitterHandle}` | send handle only when non-empty |
| Apply referral | `POST /referrals/apply` body `{code}` | referred +1000, referrer +500 |
| Validate referral | `GET /referrals/validate?code=` | |

### Endpoint-discovery lesson (important)
Blind-probing plausible names (`/me/rank`, `/leaderboard`, `/me/level`, `/me/credits/history`) returned **404** and I concluded the features didn't exist. They DO exist under different paths. **404 on a guessed path proves nothing.** Get the real names from a working client (another operator's bot, the site's own JS bundle, or a browser Network capture) before telling the operator "the API doesn't provide this".

---

## 2. WORKER LOGIC (proven pattern)

### ensureToken — minimize rotation churn
```js
async function ensureToken(acc) {
  // 1. cached accessToken still alive? (hours-long TTL)
  if (acc.accessToken) {
    const p = await L.getProfile(acc.accessToken);
    if (p.ok && p.data && (p.data.email || p.data.credits != null))
      return { ok: true, token: acc.accessToken, profile: p.data };
  }
  // 2. only now spend a rotation: primary refreshToken, then backups newest-first
  const cands = [acc.refreshToken, ...(acc.tokenBackups || [])]
    .filter((v,i,a) => v && !v.endsWith('_STALE') && a.indexOf(v) === i);
  for (const rt of cands) {
    const rf = await L.refresh(rt);
    if (rf.ok && rf.accessToken) {
      const newRt = rf.newRt || rt;
      const backups = [acc.refreshToken, ...(acc.tokenBackups || [])]
        .filter((v,i,a) => v && v !== newRt && a.indexOf(v) === i).slice(0, 3);
      updateAcc(acc.email, { accessToken: rf.accessToken, refreshToken: newRt,
                             tokenBackups: backups, needRelogin: false });
      return { ok: true, token: rf.accessToken };
    }
  }
  updateAcc(acc.email, { needRelogin: true });
  return { ok: false };
}
```
Persisting `accessToken` in `accounts.json` makes the cache survive PM2 restarts — otherwise every restart spends a rotation per account.

### set-cookie capture must use getSetCookie()
`headers.get('set-cookie')` joins multiple cookies with `, ` and can truncate the value. Use `res.headers.getSetCookie()` (Node 18.14+/22) and iterate; guard against the revoke-marker (`refresh_token=;` → empty/short value) so a logout header never overwrites a good token.

### Dynamic mission loop (don't hardcode mission IDs)
```
for m of GET /missions:
  if m.isCompleted            -> mark done, skip
  if type not INSTANT|CLICK_DELAYED -> skip (PROOF_REQUIRED = manual)
  if m.category === 'daily'    -> skip (duplicate of /me/attendance)
  if m.requiresHandle && !handle -> skip with log
  if m.isPending && now >= m.eligibleAt -> claim
  else if !m.isPending && !m.clickedAt  -> click, sleep(minDurationSeconds*1000 + 2000), claim
```
Hardcoded IDs rot when the site adds/rotates missions; keep config IDs only for the dashboard's per-mission summary badges.

---

## 3. TOKEN INGESTION DISCIPLINE (one-time-rotation tokens)

Observed live: of 12 tokens handed over in one batch, **0 were still valid**; of 2 handed over immediately after capture, **2 were valid**. Rule set:

1. **Never pre-probe.** Any `/auth/refresh` consumes the single use. Feed the raw token into exactly one ingestion path (`load-tokens.js`) which does the single refresh and persists the rotated result.
2. **Stop the worker before ingesting** (`pm2 stop <worker>`), ingest, then start it again — no race between loader and worker.
3. **Capture one account at a time and hand it over immediately.** Batch capture across accounts fails because the earlier tokens rotate (site's own frontend refreshes on load / periodic refresh) while the operator is still logging into later accounts.
4. **Validate-before-persist in the loader:** only write the account when the refresh returns 200 + accessToken; a 401 token must NOT overwrite the stored one.
5. **Length sanity check** — THOR tokens are exactly 128 hex chars. A 127-char value = truncated copy/paste, reject early with a clear message.
6. Repeated failure on ONE account while others succeed usually means another live session for that account keeps rotating it → have the operator log out everywhere, log in fresh in a single tab, then copy.

### Where the operator actually copies from
`F12 → Application → Storage → Cookies → https://thor.savethelife.io → refresh_token → Value` — this is what worked in practice. Do **not** insist on a "Network tab → `refresh` request → Response Headers" path without checking it exists; on this site no `refresh` request appears on a plain page load, and asserting it drew a justified "jangan ngawur" from the operator. Describe the UI path you have evidence for, and offer the alternative only as a fallback.

---

## 4. DASHBOARD CONVENTIONS (operator preferences, apply to all farming dashboards)

- **Read-only server.** No `require('./lib')`, no `fetch`, zero outbound calls. It renders only what the worker persisted (`accounts.json` + `state.json`). Verify with: `grep -nE "fetch\(|require\(.*lib|http\.request" dashboard_server.js` → must be empty.
- **Mask emails**: keep 4 leading chars, then `****@domain` (`iqbalhaadi03@gmail.com` → `iqba****@gmail.com`). Apply everywhere, including the "needs relogin" list.
- **Four explicit statuses**, derived from persisted state only: `no_token` (empty/_STALE), `relogin` (worker set `needRelogin` after a real 401), `done` (referral+daily+all missions), `active`. Never live-probe to render a badge.
- **Per-account card must show**: credits, 🔥 streak, 🏆 rank, referral code, email-verified tick, credit breakdown (mission/referral/daily/signup), token-backup count, `gabung <date> · sync <relative>`.
- **Main/referrer spotlight**: a dedicated hero panel for the `isMain` account showing total referrals, referral bonus, credits; gold border + 👑 badge on its card.
- **Aggregate strip**: total credits, done/total, active, needs-relogin, accounts-with-backup; plus per-task progress bars (referral / daily / telegram / X-follow as `n/total`).
- Theme used: templatemo **tm-589 LUGX Gaming** — Poppins, primary `#0071f8`→`#008af8` gradient, accent pink `#ee626b`, gold `#f39c12`, radius 20–25px, white cards on light `#f7f7f7` body inside a rounded `32px` container under a gradient header.

---

## 5. ADOPTING ANOTHER OPERATOR'S BOT ("pake logicnya, dashboard-nya jangan")

1. Extract to a scratch dir (`/tmp/<name>-friend/`), never over the live project.
2. Read their `lib.js` + main loop first; the value is usually the **endpoint names and the auth-cache flow**, not the structure.
3. Probe-confirm each adopted endpoint (`401` = exists behind auth, `404` = wrong path) before wiring it in.
4. Port ONLY the logic files; keep your own dashboard, config shape, and safety features (token backup ring, read-only dashboard, masking).
5. Strip their data: referral code, twitter handle, telegram bot token/chat id, accounts.
6. `node -c` every touched file, restart, then verify with real log lines showing the new fields (`credits X → Y | rank #N | streak M`) — not just "process online".
