# Nuxaris Swap Bot Dashboard — Data Safety & Exposure (Aug 2026)

Session incident + fixes for the Nuxaris swap-bot dashboard. Three durable lessons:
(1) never let a `saveX()` overwrite real data with empty in-memory state, (2) never
`express.static(__dirname)` when the project dir contains secrets, (3) Cloudflare
quick tunnel is the fix when the cloud provider blocks ALL inbound ports.

## Incident 1: `saveRegistered()` wiped registered.json to `[]`

**What happened:** A "test token" script did `require('./swap-bot')` and called
`ensureValidToken(account)` — which internally calls `saveRegistered()` after a
refresh. Because the test process never called `init()`, the module-global
`registered` was still `[]`. `saveRegistered()` wrote `JSON.stringify(registered)`
= `[]` over the on-disk file that held 2 real accounts (private keys, mnemonics,
tokens).

**Root cause class:** Node bot modules that keep state in module-level globals
loaded by `init()`, then expose `saveX()` that writes the global to disk
unconditionally. Any caller that `require()`s the module and touches a save
function WITHOUT calling `init()` first will clobber real data with empty state.

**Fix (guard the save):**
```js
function saveRegistered() {
  let data = registered;
  if (!Array.isArray(data) || data.length === 0) {
    const existing = loadRegistered();   // read disk
    if (existing.length > 0) data = existing;  // never clobber real data
  }
  fs.writeFileSync(RESULTS_PATH, JSON.stringify(data, null, 2));
}
```
Rule: any `saveX()` that persists module state MUST refuse to overwrite non-empty
on-disk data with an empty in-memory array. Also: test scripts must call `init()`
(or load state) before calling any save path — or better, never call save from a
throwaway `node -e` test at all.

## Incident 2: `express.static(__dirname)` leaked secrets publicly

**What happened:** `dashboard_server.js` had
`app.use('/static', express.static(path.join(__dirname)))`, which served the whole
project directory — including `results/registered.json` (private keys, mnemonics,
access/refresh tokens) and `swap-bot.js`. The dashboard was public via a Cloudflare
tunnel, so anyone with the URL could fetch
`/static/results/registered.json` and get full credentials.

**Fix:** remove the `/static` route entirely; serve only `dashboard.html` via an
explicit `res.sendFile(...)`. Never `express.static` a directory that contains
secrets. If you must serve static assets, point at a dedicated public folder
(e.g. `/public`) that provably contains no credentials, and verify with
`curl -o /dev/null -w "%{http_code}" /static/results/registered.json` → expect 404.

## Incident 3: Dashboard unreachable — provider blocks all inbound ports

**Symptom:** dashboard runs on `0.0.0.0:3010`, `ss -tlnp` shows it listening,
but `curl http://<public-ip>:3010` → HTTP 000. Even ports 80, 443, and 22 are
blocked from outside. This is the cloud provider's network (not the VPS firewall,
which showed `ufw inactive`).

**Fix — Cloudflare quick tunnel (no account needed):**
```bash
# install
curl -sL -o /tmp/cloudflared.deb \
  https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
dpkg -i /tmp/cloudflared.deb
# run (background)
cloudflared tunnel --url http://localhost:3010 --no-autoupdate
```
Parse the `https://<random>.trycloudflare.com` URL from the process log, then
verify externally: `curl -s -m 15 -o /dev/null -w "%{http_code}" <url>/` → 200.
Caveat: quick-tunnel URLs are **ephemeral** — a new random URL is issued every
restart. For a stable URL, create a named tunnel with a Cloudflare account + domain.

## Dashboard per-account summary pattern (reusable)

To give each registered account its own summary card:
- Read the JSONL execution ledger (`readLedger()`), filter entries by
  `type === 'swap'` (submitted) and `type === 'swap_final'` (terminal status).
- Per account compute: swapCount, completed / failed / pending, totalFeesUsd,
  totalAmountIn/Out, unique routesUsed, lastSwap, lastActivity.
- Include `online` (has access+refresh token and status active) and
  `lastTokenRefresh` — recorded on every successful token refresh.
- Expose via `/api/status` as `accountSummaries`, render as cards.
- "Realtime" feel: poll every 10s (not 30s) — server is local, cost is trivial.
- Uptime in header: `fmtUptime(Date.now() - startTime)` → `Xj Ym Zs`.

## Token recovery boundary (honest)

- Private keys ARE recoverable from the mnemonic: derive Ed25519 key at
  SLIP-0010 `m/44'/6767'/0'/0'/0'` from `bip39.mnemonicToSeedSync(mnemonic)`,
  then verify `publicKeyHex` and `fingerprint = "1220"+sha256(pub)` match the
  stored values — if they match, wallet control is intact.
- Access/refresh tokens are NOT derivable from the mnemonic. If lost (e.g.
  masked in logs) there are TWO recovery paths — try key-based first, it needs
  no OTP and no user interaction:
  1. **Key-based login (VERIFIED working, prefer this):** `POST /api/auth/challenge`
     `{ email }` → returns `{ nonce, expiresAt }`; sign the nonce as UTF-8 with
     the account's Ed25519 private key; `POST /api/auth/login-key`
     `{ email, nonce, signature: <hex> }` → returns fresh `access_token` +
     `refresh_token` (and confirm with `GET /api/auth/me` → `canton_ready: true`).
     This works because the wallet is non-custodial and the private key IS the
     credential — no password, no OTP, no re-registration, wallet is never
     re-created. Verified Aug 2026: both accounts recovered this way.
  2. **OTP re-auth (fallback):** `POST /api/auth/resend-verification` → new OTP →
     new tokens. Wallet does not need to be re-created either.
- Recovery execution rule: always back up the current file before rewriting it
  (copy to a temp path, not a permanent `backups/` dir the operator may call
  junk), test the mechanism on ONE account with output only (no file write)
  before running it across all accounts.

## Session-per-account architecture (the "canggih" design, Aug 2026)

The operator's preferred design for any bot holding access/refresh tokens:
**split identity from dynamic session state.**

```
/root/nuxaris-bot/
├── results/registered.json       ← IDENTITY ONLY (username, email, accountId,
│                                    mnemonic, privateKey, publicKeyHex, fingerprint,
│                                    partyId, canton_ready, canton_status)
│                                    NO access_token / refresh_token / last_token_refresh
├── config/
│   ├── session-<username>.json   ← DYNAMIC (access_token, refresh_token,
│   └── session-<username>.json      last_token_refresh) mode 0600
└── swap-bot.js                    ← all logic (refresh ladder lives here)
```

Why this is better: on every auto-refresh the bot writes to the session file only,
so `registered.json` (identity) is never touched by refresh — making the Incident-1
wipe class impossible. Per-account session files isolate one bad account from the
rest.

### Implementation notes (verified Aug 2026)

- `SESSION_DIR = path.join(BOT_DIR, 'config')`; `sessionPathFor(acc)` =
  `config/session-<username lowercase>.json`.
- `saveSession(acc, {access_token, refresh_token, last_token_refresh})` — writes
  with `{ mode: 0o600 }` and `fs.mkdirSync(SESSION_DIR, { recursive: true })`.
- `saveRegistered()` MUST strip tokens before writing:
  ```js
  const stripped = data.map(a => { const c = {...a};
    delete c.access_token; delete c.refresh_token; delete c.last_token_refresh;
    return c; });
  fs.writeFileSync(RESULTS_PATH, JSON.stringify(stripped, null, 2));
  ```
  (otherwise `ensureValidToken` → `saveRegistered()` leaks tokens back into the
  identity file, defeating the split — this exact bug was caught during migration).
- `init()` merges session → in-memory account:
  ```js
  for (const acc of registered) {
    const sess = loadSession(acc);
    if (sess) {
      if (sess.access_token) acc.access_token = sess.access_token;
      if (sess.refresh_token) acc.refresh_token = sess.refresh_token;
      if (sess.last_token_refresh) acc.last_token_refresh = sess.last_token_refresh;
    }
  }
  ```
- `buildAccountSummaries()` must read `online` and `lastTokenRefresh` from the
  session file (`loadSession(acc)`), NOT from `registered.json` fields.
- One-time migration: read registered.json, write `config/session-<u>.json` per
  account with the token fields, strip tokens from registered.json. Use a scratch
  script, then DELETE it (and the empty `scripts/` folder) — the operator wants
  a tidy project and explicitly wants recovery logic folded into the bot, not
  left as standalone files.

### 3-tier self-healing token refresh ladder (in `ensureValidToken`)

Order of attack, so the bot never hangs on a dead token:

1. **Proactive refresh (before expiry):** decode `exp` from the JWT payload
   (`Buffer.from(token.split('.')[1], 'base64url')`), refresh when
   `(exp - now) < tokenRefreshBuffer*1000` (config default 300s). This avoids
   ever hitting a 401 in the first place.
2. **Reactive refresh (on 401):** `POST /api/auth/refresh { refresh_token }` →
   new access + refresh. Standard path.
3. **Login-key fallback (self-healing):** if refresh_token is missing/revoked/
   fails, use the private key: `POST /api/auth/challenge { email }` → sign
   `nonce` (UTF-8) with Ed25519 → `POST /api/auth/login-key
   { email, nonce, signature }` → fresh tokens. No OTP, no password, no
   re-registration — the non-custodial private key IS the credential.

Every successful refresh writes the session file + `saveRegistered()` (which
strips tokens). Verified Aug 2026: proactive refresh fired in test output
(`[AUTH] Token expiring soon, proactive refresh for ...`).

## Keep-the-folder-tidy rule (operator HARD preference)

- Recovery/migration scripts used during the work must be deleted once their
  function lives in the bot engine. The operator asked explicitly: "kenapa script
  recover-tokens itu gak dimasukan ke dalam logic bot utama swap aja?" — the
  expected answer is "it should be, done".
- No permanent `backups/` dir, no stray `/tmp` copies, no empty `scripts/`
  folders left behind.
