# Orbition Network Bot Pattern

## Platform Overview
- **Platform**: Orbition Network (https://airdrop.orbition.network/)
- **API Base**: https://api-airdrop.orbition.network
- **Type**: API-based airdrop with quest verification, mining, and referral system
- **Auth**: JWT tokens from Google/X OAuth (no email/password login)
- **Token Expiry**: ~8 hours (short-lived, requires proactive refresh or manual re-login)

## Key API Endpoints
| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/api/me` | GET | Bearer | Get user profile, points, mining status |
| `/api/quests` | GET | Bearer | List all available quests |
| `/api/quests/verify` | POST | Bearer | Verify/complete a quest |
| `/api/mining/start` | POST | Bearer | Start mining cycle (24h) |
| `/api/mining/claim` | POST | Bearer | Claim mining rewards |
| `/api/referrals/stats` | GET | Bearer | Get referral statistics |
| `/api/auth/refresh` | POST | Bearer/Cookie | Refresh expired token |
| `/api/auth/google/callback` | GET | — | Google OAuth callback (returns token) |
| `/api/auth/x/callback` | GET | — | X OAuth callback (returns token) |

## Token Management Pattern

### Problem
- Tokens expire in ~8 hours (short for 4-hour bot cycles)
- `/api/auth/refresh` only works if token is NOT fully expired
- No email/password login — only Google/X OAuth
- Once token expired, must manually login via browser to get new token

### Solution Implemented
1. **Proactive refresh** (30 min before expiry) in `ensureValidToken()`
2. **Dual refresh strategy**: Try Authorization header first, then cookie-only
3. **Dashboard manual update**: `/api/update-token` endpoint for pasting new token from browser
4. **Dashboard force refresh**: `/api/refresh-token` endpoint to attempt auto-refresh
5. **Token expiry display**: Dashboard shows countdown (🟢 valid, 🟡 expiring, 🔴 expired)

### Bot Configuration (`accounts.json`)
```json
{
  "tokens": {
    "akun1": "eyJhbGciOiJIUzI1NiJ9...",
    "akun2": "eyJhbGciOiJIUzI1NiJ9..."
  },
  "referral_code": "9567448086"
}
```

## Dashboard Features (Port 3003 internal)
- Real-time token expiry countdown per account
- Quest progress with completion status
- Mining cycle progress bar (24h cycle)
- Referral stats (total, rewards, pending)
- **Action buttons per account**:
  - "Update Token" — paste new JWT from browser DevTools
  - "Refresh Token" — attempt auto-refresh via API
- Global actions: Run Cycle Now, Restart Bot, Refresh Dashboard
- Auto-refresh every 60 seconds
- Mobile-responsive with sidebar navigation

## Bot Cycle (4 hours)
```javascript
const CYCLE_INTERVAL_MS = 4 * 60 * 60 * 1000; // 4 hours
// Each cycle:
// 1. Validate/refresh token proactively
// 2. GET /api/me — user data + mining status
// 3. GET /api/quests — auto-verify uncompleted quests
// 4. Start mining if not active
// 5. Try claim mining (fails if not ready, OK)
// 6. Send dashboard report
// 7. Sleep 5s between accounts
```

## Deployment on VPS (PM2 + systemd)
```bash
# Start bot (daemon mode, internal loop)
pm2 start ecosystem.config.js

# Start dashboard (Express.js on port 3003)
pm2 start ecosystem.config.js --only orbition-dashboard

# Persistence across Hermes gateway restarts
pm2 save
systemctl enable pm2-root.service
```

## NAT Exposure (Lubu.biz panel)
- Internal port: **3003**
- External port: Configure in Lubu.biz NAT panel (e.g., 30010)
- Access: `http://ip.lubu.biz.id:<external_port>/`

## Debugging Checklist
| Symptom | Check |
|---------|-------|
| Bot logs "Token expired" | Token in accounts.json expired — update manually via dashboard |
| Refresh token fails | Token fully expired — must login via browser (Google/X OAuth) |
| Mining claim fails 400 | Normal — mining not ready yet (24h cycle) |
| Quest verify fails | Check if quest already completed or requires manual action |
| Dashboard not loading | Check `pm2 logs orbition-dashboard`, verify port 3003 listening |

## Lessons Learned
1. **Short token TTL (8h) + 4h cycle** = token expires mid-cycle if not refreshed proactively
2. **No auto-login possible** = OAuth flow requires browser interaction — design for manual token injection
3. **Dashboard as control plane** = Not just monitoring — add write actions (update token, force refresh)
4. **PM2 isolation** = Bot and dashboard separate processes; dashboard survives bot restarts
5. **Token format validation** = Always validate JWT structure before saving (3 parts, has `exp` field)

## Related Files
- `/root/orbition-bot/bot.js` — Main bot daemon
- `/root/orbition-bot/dashboard-server.js` — Express dashboard with `/api/update-token`, `/api/refresh-token`
- `/root/orbition-bot/dashboard/index.html` — Frontend with token management UI
- `/root/orbition-bot/accounts.json` — Token storage
- `/root/orbition-bot/ecosystem.config.js` — PM2 config