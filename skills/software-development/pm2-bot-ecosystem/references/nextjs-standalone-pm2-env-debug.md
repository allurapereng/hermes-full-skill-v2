# Next.js Standalone + PM2 Environment Variable Debugging

**Session:** 2026-08-04 | **App:** 9router (Next.js 16.1.6) | **VPS:** NAT Ubuntu (ip.lubu.biz.id) | **PM2:** systemd (pm2-root.service)

## Problem Summary

After fresh clone from GitHub and successful build (`npm run build` → 131 routes generated), 9router deployed via PM2 but:
- Landing page `/landing` worked (200 OK, static prerendered)
- Login page `/login` showed "Loading..." spinner (client-side hydration waiting for API)
- POST `/api/auth/login` returned 401 "Invalid password" despite correct `INITIAL_PASSWORD=admin123` in `.env`

## Root Cause

**Next.js standalone server (`next-server`) reads environment variables ONLY from `process.env` at runtime.** It does NOT read `.env` files.

The PM2 process was started via:
```bash
pm2 start /root/9router/.next/standalone/server.js --name 9router
```
**Without** passing env vars → `process.env.PORT` undefined → defaults to 3000 (EADDRINUSE) and **all other env vars missing** (JWT_SECRET, INITIAL_PASSWORD, BASE_URL, etc.)

## Debugging Timeline

| Step | Action | Result |
|------|--------|--------|
| 1 | `pm2 restart 9router --update-env` | No effect — PM2 cached old env |
| 2 | Updated `.env` file with all vars | No effect — standalone ignores `.env` |
| 3 | `pm2 delete 9router && pm2 start ... -- PORT=20127` | Failed — CLI `--` passes args not env |
| 4 | Created `ecosystem.config.js` with full `env:` object | **WORKED** — login 200 OK, dashboard accessible |

## Working Solution

**Must use `ecosystem.config.js` with complete `env:` object** — all secrets and config passed via PM2 process env.

```js
// /root/ecosystem.config.js
module.exports = {
  apps: [{
    name: '9router',
    script: '/root/9router/.next/standalone/server.js',
    cwd: '/root/9router',
    interpreter: 'node',
    env: {
      NODE_ENV: 'production',
      PORT: '20127',
      HOSTNAME: '0.0.0.0',
      JWT_SECRET: '...',
      INITIAL_PASSWORD: 'admin123',
      API_KEY_SECRET: '...',
      MACHINE_ID_SALT: '...',
      BASE_URL: 'http://103.190.0.122:38943',
      NEXT_PUBLIC_BASE_URL: 'http://103.190.0.122:38943',
      CLOUD_URL: 'https://9router.com',
      NEXT_PUBLIC_CLOUD_URL: 'https://9router.com',
      AUTH_COOKIE_SECURE: 'false',
      REQUIRE_API_KEY: 'false',
      ENABLE_REQUEST_LOGS: 'true',
      OBSERVABILITY_ENABLED: 'true',
      DATA_DIR: '/root/.9router/runtime'
    },
    max_memory_restart: '500M',
    autorestart: true,
    watch: false,
    merge_logs: true,
    log_date_format: 'YYYY-MM-DD HH:mm:ss',
    out_file: '/root/9router/pm2-out.log',
    error_file: '/root/9router/pm2-error.log',
    pid_file: '/root/9router/pm2.pid'
  }]
};
```

## Verification Commands

```bash
# Check env vars in PM2 process
pm2 env <pm2-id> | grep -E 'PORT|JWT|INITIAL_PASSWORD|BASE_URL'

# Should show all vars defined in ecosystem.config.js

# Test login
curl -X POST http://localhost:20127/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"password":"admin123"}'
# Expected: {"success":true,"mustChangePassword":false} + Set-Cookie auth_token

# Test dashboard with cookie
curl -X POST http://localhost:20127/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"password":"admin123"}' -c /tmp/cookies.txt
curl http://localhost:20127/dashboard -b /tmp/cookies.txt
# Expected: 200 OK with full dashboard HTML
```

## Key Learnings for Future Next.js Standalone + PM2 Deployments

1. **NEVER use `pm2 start script.js --name X` for Next.js standalone** — no env vars passed
2. **NEVER rely on `.env` file** — only works at BUILD time (`npm run build`)
3. **ALWAYS use `ecosystem.config.js` with complete `env:` object**
4. **When env vars change:** `pm2 delete <name> && pm2 start ecosystem.config.js --only <name>` (restart doesn't pick up new env)
5. **Port conflicts:** If multiple Next.js apps, each MUST have unique `PORT` in its PM2 env
6. **Auth failures = missing JWT_SECRET/INITIAL_PASSWORD in PM2 env**

## Related Files

- `/root/9router/ecosystem.config.js` — Working config
- `/root/9router/.env` — Build-time only (ignored at runtime)
- `/root/9router/.next/standalone/server.js` — Standalone entry point
- `/root/.pm2/logs/9router-error.log` — Debug output (showed EADDRINUSE on 3000)