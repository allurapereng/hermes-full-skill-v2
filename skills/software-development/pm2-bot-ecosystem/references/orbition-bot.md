# Orbition Bot — Reference

## Bot Overview
- **Type:** Daemon (one-shot with cron restart in PM2)
- **Path:** `/root/orbition-bot/`
- **Main script:** `bot.js`
- **Dashboard:** `dashboard-server.js` (Express, port 3003)
- **PM2 names:** `orbition` (bot), `orbition-dash` (dashboard)

## Config Format (`accounts.json`)
```json
{
  "tokens": {
    "akun1": "eyJhbG...FULL_JWT_HERE",
    "akun2": "eyJhbG...FULL_JWT_HERE"
  },
  "referral_code": "9567448086"
}
```
**Key points:**
- FLAT `tokens` object — NOT nested `accounts` with email/password
- No `telegram` section needed (web dashboard only)
- JWT must be valid 3-part format with `exp` claim in payload

## API Endpoints
- Base: `https://api-airdrop.orbition.network`
- `/api/me` — user info
- `/api/quests` — list quests
- `/api/quests/verify` — verify quest
- `/api/mining/start` — start mining
- `/api/mining/claim` — claim mining
- `/api/auth/refresh` — refresh token (POST, with Authorization header or cookie)

## Token Refresh Logic
- **Threshold:** 30 minutes (`REFRESH_THRESHOLD_MS = 30 * 60 * 1000`)
- **Proactive:** `ensureValidToken()` checks JWT `exp` before each cycle
- **On 401:** `refreshToken()` retries automatically, updates `config.tokens[name]`
- **Methods:** 1) Authorization header, 2) Cookie-only (fallback)

## Dashboard
- **File:** `dashboard-server.js:7` → `const PORT = 3003`
- **NAT mapping:** Internal 3003 → External 20809
- **Public URL:** `http://ip.lubu.biz.id:20809`
- **Verification:** `ss -tlnp | grep 3003`

## PM2 Config
```js
{
  name: 'orbition',
  script: 'bot.js',
  cwd: '/root/orbition-bot',
  autorestart: false,
  cron_restart: '*/5 * * * *'
},
{
  name: 'orbition-dash',
  script: 'dashboard-server.js',
  cwd: '/root/orbition-bot',
  autorestart: true
}
```

## Key Fixes Applied This Session
1. Changed dashboard port from 3109 → 3003 (match NAT mapping)
2. Removed `telegram` config section (not used)
3. Reverted `accounts.json` to flat `tokens` format
4. Updated all `config.tokens` references in `bot.js` (loadConfig, runCycle, runAccount, ensureValidToken, 401 handler, sendDashboardReport)
5. Removed `sendTelegram()` function and calls (was failing 404)
6. Restarted both `orbition` and `orbition-dash` via PM2

## Common Issues
| Issue | Fix |
|-------|-----|
| Token invalid format | JWT must be 3 parts base64 with `exp` claim |
| 401 on API calls | Token expired → refresh via `/api/auth/refresh` |
| Telegram 404 | Remove telegram config & sendTelegram calls |
| Dashboard not accessible | Check NAT mapping Internal 3003, verify with `ss -tlnp` |
| Token never refreshes | Check all `config.tokens` references in bot.js |