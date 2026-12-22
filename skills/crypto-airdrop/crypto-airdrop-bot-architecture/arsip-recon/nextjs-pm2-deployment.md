# Next.js PM2 Deployment Patterns on VPS (Lubu.biz NAT)

## Context
9router is a Next.js 16 (App Router) app deployed alongside crypto bots on VPS with Lubu.biz NAT panel. These patterns apply to any Next.js app in this environment.

## Critical Rules

### 1. NEXT_PUBLIC_* Vars Require Rebuild
- Next.js embeds `NEXT_PUBLIC_*` env vars at **build time** into client bundle
- Changing `.env` alone does NOT update frontend — must `npm run build`
- PM2 standalone server (`server.js`) ignores `.env` file entirely
- **Fix**: Inject all env vars via `ecosystem.config.js` `env` block

### 2. Dual URL Pattern (Loopback/Hairpin NAT Fix)
```bash
# Internal URL for SSR (Next.js backend - no NAT loop)
BASE_URL=http://localhost:20127

# External URL for Client-Side (Browser - routes via Lubu.biz panel)
NEXT_PUBLIC_BASE_URL=http://ip.lubu.biz.id:38943
```
- Raw IP (`103.190.0.122`) causes Loopback/Hairpin NAT failure on same VPS
- Lubu.biz hostname (`ip.lubu.biz.id`) routes correctly through panel
- Port MUST be external port (38943), not internal (20127)

### 3. Hard Reset Ritual (Mandatory After Env Changes)
```bash
pm2 delete 9router        # Delete process - clears PM2 cache
npm run build             # Rebuild with new env vars baked in
pm2 start ecosystem.config.js  # Start fresh with new build
```
- `pm2 stop` + `pm2 restart` NOT enough — stale `.next/standalone` served
- `pm2 flush` optional but recommended to clear logs

### 4. PM2 Standalone Config Template
```javascript
{
  name: '9router',
  script: '/root/9router/.next/standalone/server.js',
  cwd: '/root/9router',
  interpreter: 'node',
  autorestart: true,
  env: {
    NODE_ENV: 'production',
    PORT: 20127,
    DATA_DIR: '/root/.9router/runtime',
    JWT_SECRET: '...',
    INITIAL_PASSWORD: 'admin123',
    API_KEY_SECRET: '...',
    MACHINE_ID_SALT: '...',
    BASE_URL: 'http://localhost:20127',
    NEXT_PUBLIC_BASE_URL: 'http://ip.lubu.biz.id:38943',
    CLOUD_URL: 'https://9router.com',
    NEXT_PUBLIC_CLOUD_URL: 'https://9router.com',
    AUTH_COOKIE_SECURE: 'false',
    REQUIRE_API_KEY: 'false',
    ENABLE_REQUEST_LOGS: 'true',
    OBSERVABILITY_ENABLED: 'true'
  }
}
```

## NAT Panel Mapping (Lubu.biz)
| Bot | Internal Port | External Port | Status |
|-----|---------------|---------------|--------|
| interlink-web | 3001 | 23291 | ✅ Active |
| orbition-dash | 3003 | 20809 | ✅ Active |
| **9router** | **20127** | **38943** | ✅ Active (was 3002 - WRONG) |
| cashback | 3004 | 34243 | 🔄 Free |
| cade | 3005 | 21464 | 🔄 Free |
| reserved | 3006 | 22307 | 🔄 Free |
| reserved | 3007 | 34753 | 🔄 Free |
| reserved | 3008 | 25921 | 🔄 Free |
| reserved | 3009 | 37119 | 🔄 Free |

## Verification Checklist
- [ ] `/landing` returns 200 with full HTML (not "Loading...")
- [ ] `/dashboard` returns 200 with sidebar after login
- [ ] `/_next/static/` assets load (no 404)
- [ ] Login POST returns JWT cookie
- [ ] Client-side API calls go to `NEXT_PUBLIC_BASE_URL`
- [ ] SSR works via `BASE_URL=localhost`

## Common Pitfalls
| Symptom | Cause | Fix |
|---------|-------|-----|
| Browser stuck "Loading..." | Stale build + NEXT_PUBLIC not baked | Hard reset ritual |
| 404 on `/_next/static/` | PM2 serving old `.next/standalone` | `pm2 delete` + rebuild |
| Hydration mismatch | BASE_URL != NEXT_PUBLIC_BASE_URL | Dual URL pattern |
| "Connection refused" external | NAT panel internal port wrong | Map External 38943 → Internal 20127 |
| Auth works but dashboard empty | Client calls wrong API URL | Verify NEXT_PUBLIC_BASE_URL baked |