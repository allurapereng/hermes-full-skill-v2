# Cookie-Session Farming + Next.js Bundle Recon (Rialo, THOR patterns)

Class-level techniques for faucet/points farming apps that use **session-cookie** or
**email+password** auth (not mnemonic/wallet), and for reverse-engineering their API
base + endpoints out of a Next.js JS bundle. Verified on Rialo Playground + THOR
(savethelife.io), Aug 2026.

---

## 1. Extract API base + endpoints from a Next.js bundle (no browser)

Next.js ships an obfuscated fetch/axios wrapper. The base URL is a plain string
assigned to a local var, and endpoint paths are string literals at the call sites.

Recipe:
1. `curl` the page HTML, regex all `/_next/static/chunks/*.js` refs.
2. `curl` every chunk, concatenate into one blob.
3. Find endpoint literals: `re.findall(r'["\'`](/?(?:api|auth|v1|users?)/[\w/\-{}$.]+)["\'`]', js)`
   → e.g. `/auth/signup`, `/auth/verify-email`, `/faucet`, `/points/me`.
4. Find the base URL: locate the fetch wrapper with `await fetch(\`${s}${r}\`` then read
   ~800 chars *before* it — the base is `let s="https://host/api"` near the top of that
   module. (THOR: `s="https://thor.savethelife.io/api"`.)
5. Auth header pattern: grep `Authorization` / `Bearer` → confirms `Bearer <accessToken>`
   vs cookie (`credentials:"include"`). Grep `/auth/refresh` for the token-refresh flow.

Probe validation shape safely (no real signup): POST the endpoint with `{}` and with
bad values — the server returns the required-field list + rules in `error.details`
(THOR: password needs 8+ chars, 1 uppercase, 1 digit; signup emits an email-verify link).

## 2. Auth model decides automatability

| Auth model | Automatable via pure HTTP? | Bottleneck |
|---|---|---|
| Email + password (THOR) | YES, fully | email-verify link → need IMAP / temp-mail to read inbox; maybe captcha |
| Session cookie / Google OIDC (Rialo) | Partially | JWT only born from real Google login; user must hand over cookie. No auto-relogin once dead |
| Mnemonic / wallet key (Nuxaris, Rocky) | YES | key derivation done locally, no inbox needed |

For OIDC/cookie apps: user logs in manually in browser, hands you the cookie. Backend
often accepts the **session cookie directly** (no Bearer exchange needed) — send
`cookie: <NAME>=<value>` to the API host. Rialo: `__Secure-authjs.session-token`,
httpOnly (JS `document.cookie` CANNOT read it — must use F12 → Application → Cookies,
or Network tab request headers). Cookie ~30-day expiry, NO auto-refresh endpoint.

**Cookie ingestion helper**: accept the raw pasted cookie in ANY shape and filter with
`re.search(r'<NAME>=([^;]+)', raw).group(1).strip()` — strips `Domain=/Path=/Expires=/HttpOnly`
and other cookies automatically. Users paste the whole `Set-Cookie` line; don't make them trim it.

## 3. Rate-limit reverse-engineering (do this BEFORE tuning intervals)

Never trust a friend's config interval (`faucetIntervalSec:15`) or a Discord rumor.
Read the real headers:
- On success (201/200): `x-ratelimit-limit`, `x-ratelimit-remaining`, `x-ratelimit-reset`.
- On 429: `retry-after` (seconds = remaining window). Honor it literally.

Rialo faucet verified: `x-ratelimit-limit=5`, i.e. **5 claims per ~1h window per account**
(`x-ratelimit-reset` ~3372s). Spamming every 15s does NOT beat it — it pushes `retry-after`
up to ~52 min (throttle escalates). Real ceiling = 5/hour/account, immovable by spam.

Correct daemon shape (per-account cooldown, no blind spam):
```js
const faucetCooldown = {};   // email -> ms timestamp when allowed again
if (faucetCooldown[email] && Date.now() < faucetCooldown[email]) continue; // skip silently
const f = await faucet(cookie);
if (f.status === 429) faucetCooldown[email] = Date.now() + (f.retryAfter||90)*2000 ... +2s;
else if (f.ok && f.rlRemaining <= 1) faucetCooldown[email] = Date.now() + windowMs; // pre-empt next 429
```
Expose `retryAfter` + `rlRemaining` from the API client (read them off the Response headers).

**Faucet ≠ airdrop points.** On Rialo the faucet only tops up spendable test-token
(betting capital); points come from a *separate* action (AGP betting `api.agp.onlatch.com
/book/bet`). Points sat at 20 (signup bonus) no matter how many faucets. Always confirm
which action actually moves the airdrop metric before optimizing the wrong loop.

## 4. Dashboard for a SLOW upstream API (no empty-data flicker)

Rialo `/points/me` and `/keys/load` each take ~27s. Fetching 11 accounts in full parallel
floods the API → all time out → dashboard shows blank (`poin=-`). Fix pattern:
- **Background refresh loop** (`setInterval`), endpoint just serves `CACHE` instantly.
- **Concurrency limiter** (`mapLimit(accs, 3, fetchOne)`) — 3 at a time, not all-parallel.
- **PREV cache**: keep last-good row per account; on a failed/timed-out fetch, reuse PREV
  and mark `stale:true` instead of overwriting with empty (prevents "akun gak kedetect").
- **Fetch the slowest call once**: only call `/keys/load` (wallet) if `!prev.publicKey`;
  subsequent refreshes fetch only the cheap `/points`.
- First full build takes accounts÷concurrency × per-call latency (~2 min for 11); tell the
  user to wait, don't declare broken.
- Bind `0.0.0.0`, port must be mapped in the Lubu NAT panel (see nat-port-mapping.md);
  `curl` from inside the VPS to its own public IP can return 000 (hairpin NAT) even when it
  opens fine from the user's phone — confirm from an external device, not the VPS.
