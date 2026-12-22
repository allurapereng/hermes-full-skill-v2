# Update / Upgrade Workflow

## Update / Upgrade Workflow

9router lives at `/root/9router/` (git repo: `https://github.com/decolua/9router.git`, branch `master`). Run `pwd` first to verify you're in the right directory.

### Step-by-Step Update

1. **Check current vs latest version:**
   ```bash
   cat package.json | grep '"version"'
   curl -s https://registry.npmjs.org/9router-app/latest | python3 -c "import sys,json; print(json.load(sys.stdin)['version'])"
   ```
   > The npm package is `9router-app` (root `package.json` → `"name": "9router-app"`), NOT just `9router`.

2. **Pull latest from git:**
   ```bash
   git stash          # avoid conflicts with local changes
   git pull origin master
   ```
   Branch is `master`, NOT `main`.

3. **Install dependencies:**
   ```bash
   npm install
   ```

4. **Build:**
   ```bash
   npm run build
   ```
   Postbuild script auto-copies static assets to standalone output.

5. **Restart PM2:**
   ```bash
   pm2 restart 9router
   ```

6. **Verify version + health:**
   ```bash
   pm2 list | grep 9router
   curl -s -o /dev/null -w "%{http_code}" http://localhost:20127/v1/models
   ```
   Dashboard redirects to `/login` (308), `/v1/models` returns 200.

### npm Global Install (w2e-server8c / UpCloud VPS, v0.5.91+)

On the new VPS, 9router is installed via `npm i -g 9router` (NOT a git repo at `/root/9router/`); PM2 runs the standalone binary with the process name `9router`, port 20128 internal. Binary package.json lives under `/usr/lib/node_modules/9router/`.

- **"Sudah npm update tapi belum berubah" = PM2 process still holds the old build in memory.** `npm i -g 9router@latest` only replaces files on disk; the running Next.js process keeps serving the old version until restarted. Fix sequence:
  1. `npm ls -g 9router` → compare disk version with `curl -s http://127.0.0.1:20128/api/version` (the RUNNING version)
  2. If disk > running: `pm2 restart 9router --update-env` → re-check `/api/version` → `hasUpdate:false` and `pm2 save`
  3. Verify against npm latest: `curl -s https://registry.npmjs.org/9router/latest | python3 -c "import sys,json; print(json.load(sys.stdin)['version'])"`
- Global npm install does NOT run the repo's build/static-copy steps; if the dashboard serves broken assets after a restart, the git-repo build workflow below still applies to this VPS as a fallback.
- Never restart by killing PM2 — single `pm2 restart <name>` only (see NEVER DO).

### 🔴 NEVER DO
- **Never use `npm audit fix --force`** — can break dependency tree
- **Never restart without building first** — `pm2 restart` uses the built `.next/standalone/` artifacts
- **Never pull from `main`** — this repo uses `master` as default branch
- **Never `pm2 kill` / `pm2 delete` the whole list** — user was furious (2026-08-18) when a `pm2 kill` took down 9router + 7 other bots. When fixing ONE bot, only `pm2 restart <name>`. Full restore: `pm2 start ecosystem.config.js` per project dir + `pm2 save --force`.

### CodeBuddy CN/INTL Troubleshooting (verified 2026-08-18)
- **CodeBuddy CN** 429 `额度已用尽` = quota exhausted → Tencent account needs paid pack (codebuddy.cn/pro). 9router auto-locks via `backoffLevel`. Nothing server-side to fix.
- **CodeBuddy INTL** keys stored in SQLite `providerConnections.data.apiKey` (JWT ~1323 chars). `testStatus: error` / "Provider test not supported" is NORMAL — 9router can't self-test INTL.
- **Real INTL failure mode**: from VPS IP (103.190.0.122 / Lubu.biz) `api.codebuddy.ai` → HTTP 000 (unreachable; Tencent Cloud 43.163.17.187 blocked/geo-blocked). Even via flashproxy = 000. So 9router's "API key required" is a SYMPTOM of upstream unreachable, NOT a bad key.
- Delete dead provider: `curl -b cookie -X DELETE http://localhost:20127/api/providers/<id>`.
- Inspect keys read-only: `sqlite3 /root/.9router/runtime/db/data.sqlite "SELECT json_extract(data,'$.apiKey') FROM providerConnections WHERE name='Key 1' AND provider='codebuddy-intl';"`

---

