# Combo LLM Feature

Dashboard feature: auto-detects models from any OpenAI-compatible endpoint and assigns them to workflow roles (brainstorm, planning, execution, review, polish, deploy, daily) via keyword-based scoring.

## File Layout

| File | Path | Type |
|------|------|------|
| Detect API route | `src/app/api/combo-llm/detect/route.js` | POST (detect) + GET (health) |
| Save config API route | `src/app/api/combo-llm/save/route.js` | POST (save) + GET (load) |
| Dashboard page | `src/app/(dashboard)/dashboard/combo-llm/page.js` | React client component |
| CLI script | `auto-detect.py` | Standalone Python |
| Sidebar entry | `src/shared/components/Sidebar.js` | navItems array |

> **CRITICAL — Route Group Path Trap**: `(dashboard)` is a Next.js **route group** (parentheses = does NOT appear in URL). A page at `src/app/(dashboard)/combo-llm/page.js` produces route `/combo-llm`, NOT `/dashboard/combo-llm`. If the sidebar links to `/dashboard/combo-llm`, this causes a 404. The page MUST live at `src/app/(dashboard)/dashboard/combo-llm/page.js` to get the correct route `/dashboard/combo-llm`.

## API Endpoints

### POST /api/combo-llm/detect
Body: `{ base_url, api_key }`
- Fetches `/models` from the provided OpenAI-compatible endpoint
- Scores each model by keyword matching (claude→brainstorm, flash→execution, etc.)
- Returns `{ success, endpoint, models_count, models[], workflow{roleId:{model,icon,description}}, roles[] }`

### GET /api/combo-llm/detect
Health check → `{ status: "ok", roles: [...] }`

### POST /api/combo-llm/save
Body: `{ endpoint, api_key, workflow }`
- Saves config to `data/combo-llm-config.json`

### GET /api/combo-llm/save
- Returns saved config WITHOUT api_key (stripped before sending to client)

## Key Technical Details

### 9router uses JavaScript, NOT TypeScript
- Project has NO `tsconfig.json`
- All source files are `.js`/`.jsx` (App Router)
- **MUST convert `.tsx` → `.js` and `.ts` → `.js`** before placing into project
- Remove all TypeScript syntax: `interface`, `type`, `: string`, generics, `as Type`

### Build + Deploy Workflow
```bash
cd /root/9router && npm run build
# CRITICAL: standalone output does NOT copy .next/static/ — must copy manually
cp -r .next/static .next/standalone/.next/static
pm2 restart 9router --update-env
```

### Sidebar Menu Addition
```js
// In Sidebar.js navItems array
{ href: "/dashboard/combo-llm", label: "Combo LLM", icon: "auto_awesome" },
```
Icon uses Material Symbols.

### Scoring Keywords (keyword → role affinity)
| Keyword | Strong roles |
|---------|-------------|
| claude/opus/sonnet | brainstorm, planning, polish, review |
| gpt-4 | brainstorm, planning, review |
| deepseek | execution, review, daily |
| flash/haiku/mini/turbo | execution, daily |
| mimo/minimax | deploy, daily |
| glm/qwen/kimi | execution, daily |
| llama/mistral | execution, deploy |

### Source Files Location
Original TypeScript source files stored at `/tmp/9router-files/files9router/`:
- `combo-llm-api-route.ts` (detect route)
- `combo-llm-save-route.ts` (save route)
- `combo-llm-page.tsx` (dashboard page)
- `auto-detect.py` (CLI script)

## Verification

**NEVER declare a 9router dashboard feature "done" without an actual HTTP 200 from the route URL.** Build success does NOT mean the route is correct — a page can build as `/combo-llm` while the sidebar links to `/dashboard/combo-llm`, causing a silent 404 in the browser. Always verify the actual route path in the build output and curl the final URL.

```bash
# 1. Check build output for correct route path
cd /root/9router && npm run build 2>&1 | grep combo-llm
# MUST show: /dashboard/combo-llm (NOT /combo-llm)

# 2. Copy static assets (standalone skips .next/static/)
cp -r .next/static .next/standalone/.next/static

# 3. Restart
pm2 restart 9router

# 4. Wait + verify actual HTTP status (NOT just build success)
sleep 5
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:20127/dashboard/combo-llm -b /tmp/9r_cookies.txt
# MUST return: 200

# 5. API health
curl -s http://127.0.0.1:20127/api/combo-llm/detect -b /tmp/9r_cookies.txt
# → {"status":"ok","roles":[7 roles]}
```

### Detect endpoint — base_url MUST include /v1
The detect route calls `base_url + "/models"`. 9router's OpenAI-compatible models endpoint is at `/v1/models`, so `base_url` must be `http://127.0.0.1:20127/v1` (with `/v1` suffix). Passing `http://127.0.0.1:20127` without `/v1` returns `HTTP 404: Not Found`.
