# InterLink Bot Reference

## API Endpoints (from reverse-engineering)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/auth/send-otp-email-verify-login` | POST | Send OTP to email |
| `/api/v1/auth/check-otp-email-verify-login?v=2` | POST | Verify OTP, get token |
| `/api/v1/token/claim-airdrop` | POST | Claim airdrop |
| `/api/v1/group-mining/get-list-group-mining` | GET | Get group mining list |
| `/api/v1/group-mining/claim-group-mining` | POST | Claim group mining |
| `/api/v1/auth/token` | GET | Refresh/validate token |

## Required Headers (ALL requests)

```http
Device-Id: <unique-per-device>
Device-Model: <real Android model, e.g. RMX1851, 24090RA29G, SM-A546B>
Device-Brand: <real Android brand, e.g. Realme, Xiaomi, Samsung>
```

**Token refresh juga butuh device headers.**

## Account Configuration

3 accounts configured:
- **Sagara** (loginId: 4283009)
- **Baihaki** / Agus (loginId: 030698)
- **Agustaufik** (loginId: 317545563)

OTP **HANYA dari HP fisik** — API-triggered OTP email never arrives.

## Bot Architecture

- **Python threading model** — 1 screen, N threads per account (bot.py from github.com/feb-frmn/itlg-claim)
- **Daemon mode** — internal while-true loop, NOT one-shot + wrapper
- **Auto-recovery claim** setiap routine check
- **Recovery tickets per tier:**
  - Tier 1 (16 sessions) → 8/16 tickets
  - Tier 2 (24-28 sessions) → 32 tickets
  - Tier 3+ (32+ sessions) → 64 tickets

## API Null Coalescing Pattern

```python
# BENAR untuk nullable fields
value = data.get('key') or default_value

# SALAH — .get() default tidak handle null dari API
value = data.get('key', default_value)
```

## Web Dashboard

- **Internal port:** 3001
- **External port (NAT VPS):** 23291
- **Public URL:** http://ip.lubu.biz.id:23291
- **PM2 app name:** `interlink-web`
- **Script:** `server.js` (Express)
- **Dependencies:** `npm install express` in `/root/interlink-bot`

### API Endpoints (server.js)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/status` | GET | All accounts status via `get-status.py` |
| `/api/process` | GET | Process/screen status |
| `/api/logs` | GET | Filtered logs (max lines param) |
| `/api/claim` | POST | Force claim (body: `{account: 0}`) |
| `/api/verify-otp` | POST | Verify OTP for account 2 |

### Dashboard Startup Log (updated for NAT)

```javascript
app.listen(PORT, '0.0.0.0', () => {
  console.log(`InterLink Dashboard running at http://0.0.0.0:${PORT}`);
  console.log(`Dashboard siap diakses dari luar di: http://ip.lubu.biz.id:23291`);
});
```

## PM2 Config (from ecosystem.config.js)

```javascript
{
  name: 'interlink',
  script: 'bot.py',
  cwd: '/root/interlink-bot',
  interpreter: 'python3',
  autorestart: true,
  max_restarts: 10,
  min_uptime: '30s',
  env: { PYTHONUNBUFFERED: '1' },
  error_file: '/root/interlink-bot/pm2-error.log',
  out_file: '/root/interlink-bot/pm2-out.log'
},
{
  name: 'interlink-web',
  script: 'server.js',
  cwd: '/root/interlink-bot',
  autorestart: true,
  max_restarts: 10,
  min_uptime: '30s',
  env: { NODE_ENV: 'production', PORT: 3001 },
  error_file: '/root/interlink-bot/pm2-web-error.log',
  out_file: '/root/interlink-bot/pm2-web-out.log'
}
```

## Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| `express` module not found | `cd /root/interlink-bot && npm install express` |
| OTP never arrives via API | Use physical phone only |
| Dashboard not accessible externally | Open provider firewall / NAT port forwarding (External 23291 → Internal 3001) |
| Token refresh fails | Ensure Device-Id, Device-Model, Device-Brand headers on ALL requests |

## Pre-flight Checklist

- [ ] `npm install express` in `/root/interlink-bot`
- [ ] `config.json` exists & valid
- [ ] `token.json` exists (or will be created on first login)
- [ ] Provider firewall: External port 23291 open → Internal 3001
- [ ] Device headers configured per account