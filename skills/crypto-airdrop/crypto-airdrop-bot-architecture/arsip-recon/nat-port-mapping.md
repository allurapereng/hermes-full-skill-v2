# NAT Port Mapping (Lubu.biz Panel)

## Rule Zero
**Edit bot source code, NOT Lubu.biz NAT panel.** Panel config is fixed.

## Current Mappings (Internal → External)

| Internal Port | External Port | Bot | Status |
|---------------|---------------|-----|--------|
| 3001 | 23291 | InterLink Dashboard | ✅ Active |
| 3002 | 38943 | GXT Dashboard | ❌ No HTTP server (CLI only) — **FREE FOR 9ROUTER** |
| 3003 | 20809 | Orbition Dashboard | ✅ Active |
| 3004 | 34243 | Cashback Dashboard | ❌ Directory missing |
| 3005 | 21464 | CADE Dashboard | ❌ Directory missing |
| 3006 | 22307 | Reserved | — |
| 3007 | 34753 | Reserved | — |
| 3008 | 25921 | Reserved | — |
| 3009 | 37119 | Reserved | — |
| **20127** | **38943** | **9router (Next.js)** | ✅ **WORKING - Full UI deployed** |
| 3100 | — | Grofty Dashboard | ⚠️ Stopped, no mapping |
| 3109 | — | (old Orbition) | ❌ Fixed to 3003 |

## Bot Port Config Locations

| Bot | File | Port Variable |
|-----|------|---------------|
| Orbition | `/root/orbition-bot/dashboard-server.js` | `const PORT = 3003` |
| InterLink | `/root/interlink-bot/server.js` | `const PORT = 3001` |
| Grofty | `/root/grofty-bot/dashboard-server.js` | `const PORT = 3100` |
| GXT | `/root/gxt-bot/live-dashboard-api.js` | CLI only - no HTTP listen |
| Gram | `/root/gram-bot/live-dashboard-api.js` | CLI only - no HTTP listen |
| 9router | `/root/9router/ecosystem.config.js` (PM2 env) | `PORT=20127` |

## Active Bot Processes (PM2)

| Bot | PM2 Name | Internal Port | NAT External | Type |
|-----|----------|---------------|--------------|------|
| InterLink Dashboard | interlink-web | 3001 | 23291 | Express |
| Orbition Dashboard | orbition-dash | 3003 | 20809 | Express |
| 9router | 9router | 20127 | **38943** | Next.js standalone |
| GXT | gxt | — | 38943 | CLI only (no web) |
| InterLink (bot) | interlink | — | — | Python threading |
| Yessah | yessah | — | — | Telethon userbot |
| Yessah-claim | yessah-claim | — | — | Telethon userbot |
| Orbition (bot) | orbition | — | — | Daemon API polling |

## Bots Without Web Servers (No Port Listen)
- **GXT** — daemon mode, internal loop only (no Express/Fastify)
- **InterLink (bot)** — Python threading, no HTTP server
- **Yessah / Yessah-claim** — Telethon userbots, no HTTP server
- **Orbition (bot)** — daemon, API polling only

## NAT Panel Edit Instructions for 9router (COMPLETED)

**Action taken:** Edit External 38943 row → Internal Port 3002 → **20127**

1. Open Lubu.biz NAT panel
2. Click **Edit** on row External 38943
3. Change Internal Port from **3002** → **20127**
4. Save

**Result:** `External 38943 → Internal 20127 → 9router`

**Public URL:** `http://103.190.0.122:38943`

## Verification Commands

```bash
# Check all listening ports
ss -tlnp | grep -E '300[1-9]|310[0-9]|2012[0-9]'

# Verify 9router internal
curl -s http://localhost:20127/landing   # 200 OK - landing page
curl -s http://localhost:20127/login     # 200 OK - login page

# Verify external (after NAT edit)
curl -s http://103.190.0.122:38943/landing  # 200 OK - landing page
curl -s http://103.190.0.122:38943/login    # 200 OK - login page

# Test auth flow
curl -X POST http://103.190.0.122:38943/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"password":"admin123"}'
# Expected: {"success":true} + Set-Cookie auth_token
```

## Key Rules

1. **Internal port in code MUST match NAT panel internal port** — edit bot source, not Lubu.biz panel
2. **Only bots with Express/Fastify servers listen on ports** — CLI-only bots don't need NAT mapping
3. **GXT port 3002 is free for reuse** — GXT has no web server
4. **9router requires PM2 env vars** — standalone Next.js ignores `.env` at runtime; all vars (JWT_SECRET, INITIAL_PASSWORD, BASE_URL, etc.) MUST be in PM2 `env:` object in `ecosystem.config.js`
5. **9router login credentials:** Password `admin123` (set via INITIAL_PASSWORD in PM2 env)