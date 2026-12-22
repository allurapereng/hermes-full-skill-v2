# 9router Deployment on Lubu.biz NAT VPS — Complete Working Config

## Context
Deployed Next.js 16.1.6 standalone app on NAT VPS (ip.lubu.biz.id) with PM2 + systemd persistence.

## Problem Solved
- **Loopback/Hairpin NAT**: Raw IP `103.190.0.122:38943` in `NEXT_PUBLIC_BASE_URL` → client API calls fail
- **Static assets 404**: `output: 'standalone'` doesn't copy `.next/static/` folder
- **Stale build cache**: `NEXT_PUBLIC_*` vars not updated in client bundle without rebuild

## Solution: Dual URL Strategy + Static Copy + Domain Hostname

### 1. Environment Variables (in ecosystem.config.js — NOT .env)
```bash
# Internal SSR (Next.js backend)
BASE_URL=http://localhost:20127

# External Client-Side (Browser) — USE PROVIDER HOSTNAME
NEXT_PUBLIC_BASE_URL=http://ip.lubu.biz.id:38943
```

### 2. Build & Deploy Ritual (MANDATORY SEQUENCE)
```bash
# 1. Delete PM2 process (clears cached env)
pm2 delete 9router

# 2. Fresh build (bakes NEXT_PUBLIC_BASE_URL into static JS)
cd /root/9router && npm run build

# 3. Copy static assets to standalone (CRITICAL — standalone doesn't include static/)
cp -r /root/9router/.next/static /root/9router/.next/standalone/.next/static

# 4. Start fresh from ecosystem config (picks up all env)
pm2 start /root/ecosystem.config.js --only 9router

# 5. Verify static assets served
curl -I http://localhost:20127/_next/static/chunks/main-app-*.js
# Must return: HTTP/1.1 200 OK + Cache-Control: public, max-age=31536000, immutable

# 6. Save PM2 state
pm2 save --force
```

### 3. NAT Panel Mapping (Lubu.biz)
| External | Internal | Notes |
|----------|----------|-------|
| 38943 | 20127 | 9router dashboard |

### 4. Login Credentials
```
URL: http://ip.lubu.biz.id:38943/login
Password: admin123
```

## Key Learnings
1. **Never rely on `.env` for Next.js standalone runtime** — all env vars MUST be in PM2 `env:` object
2. **Static assets must be manually copied** — `cp -r .next/static .next/standalone/.next/static` after every build
3. **Domain hostname over raw IP** — fixes Loopback NAT on VPS provider NAT panels
4. **Build bakes client env** — any `NEXT_PUBLIC_*` change requires full rebuild + static copy
5. **pm2 delete + start ecosystem > pm2 restart** — ensures fresh env pickup

## File Locations
- App: `/root/9router/`
- Build: `/root/9router/.next/standalone/server.js`
- Static assets: `/root/9router/.next/standalone/.next/static/`
- Database: `/root/.9router/runtime/db/data.sqlite`
- PM2 config: `/root/ecosystem.config.js` (9router app entry)
- PM2 logs: `/root/9router/pm2-out.log`, `/root/9router/pm2-error.log`

## Verification Checklist
- [ ] `curl http://localhost:20127/landing` → 200 OK + full HTML
- [ ] `curl -I http://localhost:20127/_next/static/chunks/main-app-*.js` → 200 OK
- [ ] `curl -X POST http://localhost:20127/api/auth/login` → JWT cookie
- [ ] `curl -b cookies.txt http://localhost:20127/dashboard` → 200 OK + dashboard HTML
- [ ] Browser: `http://ip.lubu.biz.id:38943/landing` → loads without "Loading..." stuck