# 9router Combo LLM Feature Development

**Session:** 2026-08-04 | **App:** 9router (Next.js 16.1.6) | **VPS:** NAT Ubuntu (ip.lubu.biz.id) | **PM2:** systemd

## Feature Overview

Added "Combo LLM" feature to 9router dashboard — auto-detects models from any OpenAI-compatible endpoint and assigns them to workflow roles (brainstorm, planning, execution, review, polish, deploy, daily).

## Files Created/Modified

| File | Path | Type |
|------|------|------|
| Auto-detect CLI script | `/root/9router/auto-detect.py` | New (standalone Python) |
| Detect API route | `/root/9router/src/app/api/combo-llm/detect/route.js` | New (POST/GET) |
| Save config API route | `/root/9router/src/app/api/combo-llm/save/route.js` | New (POST/GET) |
| Dashboard page | `/root/9router/src/app/(dashboard)/combo-llm/page.js` | New (React client) |
| Sidebar menu | `/root/9router/src/shared/components/Sidebar.js` | Modified (added menu item) |

## Key Technical Learnings

### 1. Next.js 16.1.6 Uses JavaScript (NOT TypeScript)
- Project has NO `tsconfig.json` after cleanup
- All source files are `.js`/`.jsx` (App Router)
- **MUST rename `.tsx` → `.js` and `.ts` → `.js`** before build
- Remove all TypeScript syntax: `interface`, `type`, `: string`, generics, `as Type`

### 2. Sidebar Menu Addition Pattern
```js
// In Sidebar.js navItems array
{ href: "/dashboard/combo-llm", label: "Combo LLM", icon: "auto_awesome" },
```
Icon uses Material Symbols (`auto_awesome`)

### 3. API Route Structure (App Router)
```js
// src/app/api/combo-llm/detect/route.js
export async function POST(req) { ... }
export async function GET() { ... }
```

### 4. Client Component Pattern
```js
"use client";
import { useState } from "react";
export default function Page() { ... }
```

### 5. Build + Deploy Workflow (CRITICAL)
```bash
# 1. Convert TS → JS if needed
mv page.tsx page.js
mv route.ts route.js

# 2. Build (embeds NEXT_PUBLIC_* vars)
cd /root/9router && npm run build

# 3. Copy static assets (standalone DOES NOT copy .next/static/)
cp -r .next/static .next/standalone/.next/static

# 4. Restart PM2 with updated env
pm2 restart 9router --update-env
```

### 6. Static Assets Gotcha (REPEATED)
**Every build requires manual static copy:**
```bash
cp -r /root/9router/.next/static /root/9router/.next/standalone/.next/static
```
Verify: `curl -I http://localhost:20127/_next/static/chunks/main-app-*.js` → 200 OK

### 7. Auth-Protected API Routes
API routes require valid `auth_token` cookie (set via `/api/auth/login`):
```bash
# Login
curl -X POST http://localhost:20127/api/auth/login -H "Content-Type: application/json" -d '{"password":"admin123"}' -c cookies.txt

# Call protected API
curl -X POST http://localhost:20127/api/combo-llm/detect -H "Content-Type: application/json" -d '{"base_url":"...", "api_key":"..."}' -b cookies.txt
```

## Testing Checklist

- [ ] `/combo-llm` page loads (200 OK, full HTML)
- [ ] Sidebar shows "Combo LLM" with `auto_awesome` icon
- [ ] `GET /api/combo-llm/detect` returns roles list
- [ ] `POST /api/combo-llm/detect` with valid creds returns workflow assignment
- [ ] `POST /api/combo-llm/save` persists config to `/root/9router/data/combo-llm-config.json`
- [ ] Static assets load (no 404 on `/_next/static/*`)
- [ ] External access via `http://ip.lubu.biz.id:38943/dashboard/combo-llm` (after NAT update)

## Role Assignment Logic

| Role | Keywords (priority) | Use Case |
|------|---------------------|----------|
| brainstorm | claude, sonnet, opus, gpt-4 | Creative reasoning |
| planning | opus, gpt-4, sonnet | Structured thinking |
| execution | deepseek, flash, turbo, mimo | Fast/cheap tasks |
| review | sonnet, opus, gpt-4, pro | Quality check |
| polish | sonnet, opus, claude | Final refinement |
| deploy | mimo, flash, llama, mistral | Lightweight/reliable |
| daily | haiku, mini, flash, turbo | Cheapest everyday |

## Files for Future Reference

- `/root/9router/auto-detect.py` — Standalone CLI version (can run independently)
- `/root/9router/src/app/api/combo-llm/detect/route.js` — Server-side detection logic
- `/root/9router/src/app/(dashboard)/combo-llm/page.js` — Dashboard UI component
- `/root/9router/src/shared/components/Sidebar.js` — Sidebar with new menu item

## Verification Commands

```bash
# Local test
curl http://localhost:20127/combo-llm
curl -X POST http://localhost:20127/api/combo-llm/detect -H "Content-Type: application/json" -d '{"base_url":"https://api.openai.com/v1","api_key":"sk-..."}' -b cookies.txt

# External test (after NAT panel update)
curl http://ip.lubu.biz.id:38943/combo-llm
```

## NAT Panel Mapping Required

| App | Internal | External | Status |
|-----|----------|----------|--------|
| 9router | **20127** | **38943** | ❌ User must update panel |

User action: Update Lubu.biz NAT panel External 38943 → Internal 20127