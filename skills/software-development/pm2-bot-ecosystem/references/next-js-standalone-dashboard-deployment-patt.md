# Next.js Standalone Dashboard Deployment Pattern

## Next.js Standalone Dashboard Deployment Pattern

**When to use:** Any Next.js web dashboard (InterLink-web, Orbition-dash, Grofty-dash, 9router, etc.)

### 1. Add `next.config.mjs` with standalone output

```mjs
/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  webpack: true,
}

export default nextConfig
```

### 2. Build production

```bash
cd /root/<bot-name>
npm install          # ensure deps (especially after VPS migration)
npm run build        # generates .next/standalone/server.js
```

### 3. PM2 config for standalone server — USE ECOSYSTEM CONFIG FILE (NOT CLI ARGS)

```js
{
  name: '<bot-name>-dash',
  script: '.next/standalone/server.js',
  cwd: '/root/<bot-name>',
  autorestart: true,
  max_restarts: 10,
  min_uptime: '30s',
  env: {
    NODE_ENV: 'production',
    PORT: <internal-port>,  // e.g., 3001, 3003, 20127
    PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
    // ADD ALL REQUIRED ENV VARS HERE — Next.js standalone ignores .env at runtime!
    JWT_SECRET: '...',
    INITIAL_PASSWORD: '...',
    BASE_URL: 'http://<external-ip>:<external-port>',
    NEXT_PUBLIC_BASE_URL: 'http://<external-ip>:<external-port>',
    DATA_DIR: '/root/.<bot-name>/runtime'
  },
  error_file: '/root/<bot-name>/pm2-dash-error.log',
  out_file: '/root/<bot-name>/pm2-dash-out.log',
  log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
  merge_logs: true,
  kill_timeout: 5000
}
```

### 4. Start & persist

```bash
# Use ecosystem config file (not pm2 start script.js --name)
pm2 start /root/ecosystem.config.js --only <bot-name>-dash
pm2 save --force
```

### 5. Verify

```bash
ss -tlnp | grep <internal-port>
# Should show: LISTEN 0 511 0.0.0.0:<port> 0.0.0.0:* users:(("next-server",pid=...,fd=...))
curl -s http://localhost:<port> | head -5
```

### 🔴 CRITICAL GOTCHAS — Next.js Standalone + PM2

| Issue | Cause | Fix |
|-------|-------|-----|
| **Server listens on 3000 instead of PORT** | Standalone server reads `process.env.PORT` at startup. If PM2 process doesn't have `PORT` in its env, defaults to 3000. | **Define ALL env vars in PM2 `env:` object** in ecosystem.config.js. Do NOT rely on `.env` file. |
| **`.env` file ignored at runtime** | `next build` bakes config into `.next/standalone/server.js`. Runtime reads from `process.env` only. | Pass all secrets (JWT_SECRET, INITIAL_PASSWORD, API_KEY_SECRET, etc.) via PM2 `env:`. |
| **`pm2 restart` doesn't pick up new env vars** | PM2 caches env on first start. Restart uses cached env. | Use `pm2 restart <name> --update-env` OR delete + recreate with `pm2 start ecosystem.config.js`. |
| **`pm2 start script.js -- PORT=20127` doesn't work** | CLI args after `--` are passed as script args, not env vars. | Use ecosystem.config.js with `env: { PORT: '20127' }`. |
| **EADDRINUSE on port 3000** | Multiple Next.js standalone servers default to 3000 when PORT not set. | Set unique `PORT` in each app's PM2 `env:` object. |
| **Auth/login fails silently** | JWT_SECRET, INITIAL_PASSWORD not in PM2 env → auth init fails → login returns 401. | Include ALL auth-related env vars in PM2 `env:`. |
| **Static assets 404 in browser (`/_next/static/*`)** | `output: 'standalone'` copies server.js + deps but **NOT `.next/static/` folder**. Client HTML references `/_next/static/chunks/...` which don't exist in standalone dir. | After `npm run build`: `cp -r .next/static .next/standalone/.next/static` then `pm2 restart <name> --update-env`. Verify with `curl -I http://localhost:PORT/_next/static/chunks/main-app-*.js` → must return 200. |
| **Loopback/Hairpin NAT on VPS** | Raw IP in `NEXT_PUBLIC_BASE_URL` causes client-side API calls to fail when browser accesses via domain/port mapping. | Use provider's provided hostname (e.g., `ip.lubu.biz.id`) in `NEXT_PUBLIC_BASE_URL`. Split config: `BASE_URL=http://localhost:PORT` (SSR internal) + `NEXT_PUBLIC_BASE_URL=http://ip.lubu.biz.id:EXTERNAL_PORT` (client external). |
| **Stale build cache after env change** | `NEXT_PUBLIC_*` vars baked at build time. Changing `.env` alone doesn't update client JS. | **MANDATORY**: After any `NEXT_PUBLIC_*` change → `npm run build` → copy static → `pm2 restart --update-env`. |

### Correct PM2 Workflow for Env Changes

```bash
# 1. Update ecosystem.config.js with new env vars
# 2. Delete old process (clears cached env)
pm2 delete <name>

# 3. Start fresh from ecosystem config (picks up all env)
pm2 start /root/ecosystem.config.js --only <name>

# 4. Verify env in process
pm2 env <pm2-id> | grep -E 'PORT|JWT|INITIAL_PASSWORD'

# 5. Save
pm2 save --force
```

### Complete 9router Example (Working Config)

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
      JWT_SECRET: 'D4Y7CdQ+cBGGXtCJktDp0jTy2tdbVksThJqaUdtJ3ak=',
      INITIAL_PASSWORD: 'admin123',
      API_KEY_SECRET: '0h43TR2vTTVGbOx/33PGPz4k/HE5QC9nClOm6CW9kng=',
      MACHINE_ID_SALT: 'hUfPTRzPfyA30gx9rfBOBQ==',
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

