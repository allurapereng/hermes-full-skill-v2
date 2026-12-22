# 9router 500 Internal Server Error — Debugging Reference

**Session:** 2026-08-04 | **Issue:** Next.js standalone server starts but returns 500 on ALL routes

## Root Cause

**ZERO PAGE COMPONENTS** — The Next.js 16.2.12 app at `/root/9router/` has:
- 28 API route folders under `src/app/api/`
- Empty dashboard/landing folder structures (route groups `(dashboard)`, `dashboard/`, `landing/`)
- **NO `page.tsx`, `page.jsx`, `layout.tsx`, `layout.jsx` files anywhere in `src/app/`**

## Evidence

```bash
# Routes manifest shows ONLY _global-error
cat /root/9router/.next/routes-manifest.json
# "staticRoutes": [{"page": "/_global-error", ...}]

# Prerender manifest shows ONLY _global-error
cat /root/9router/.next/prerender-manifest.json
# "routes": {"/_global-error": {...}}

# Find all page/layout files - EMPTY RESULT
find /root/9router/src/app -name "page.*" -o -name "layout.*"  # (no output)
find /root/9router -type f \( -name "*.tsx" -o -name "*.jsx" \) | grep -v node_modules | grep -v .next  # (no output)
```

## Symptoms

| Test | Result |
|------|--------|
| `curl http://localhost:20127` | 500 Internal Server Error |
| `curl http://localhost:20127/api/health` | 500 Internal Server Error |
| `curl http://localhost:20127/dashboard` | 500 Internal Server Error |
| PM2 logs | "✓ Ready in 0ms" (server starts OK) |
| Build output | Only `_global-error` page generated |

## Fix Options

### Option 1: Create Minimal Pages (Recommended for quick fix)

Create required page files:

```bash
# Root layout (required for App Router)
cat > /root/9router/src/app/layout.tsx << 'EOF'
export const metadata = { title: '9Router', description: '9Router Dashboard' }
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>
}
EOF

# Home page
cat > /root/9router/src/app/page.tsx << 'EOF'
export default function Home() {
  return (
    <div style={{padding: '2rem', fontFamily: 'system-ui'}}>
      <h1>9Router Dashboard</h1>
      <p>Server is running. Add your pages under src/app/</p>
      <ul>
        <li><a href="/dashboard">Dashboard</a></li>
        <li><a href="/api/health">Health Check</a></li>
      </ul>
    </div>
  )
}
EOF

# Dashboard page (under route group)
mkdir -p /root/9router/src/app/\(dashboard\)/dashboard
cat > /root/9router/src/app/\(dashboard\)/dashboard/page.tsx << 'EOF'
export default function Dashboard() {
  return (
    <div style={{padding: '2rem', fontFamily: 'system-ui'}}>
      <h1>Dashboard</h1>
      <p>Dashboard content here</p>
    </div>
  )
}
EOF

# Landing page
mkdir -p /root/9router/src/app/landing
cat > /root/9router/src/app/landing/page.tsx << 'EOF'
export default function Landing() {
  return (
    <div style={{padding: '2rem', fontFamily: 'system-ui'}}>
      <h1>Welcome to 9Router</h1>
      <p>Landing page content</p>
    </div>
  )
}
EOF

# Rebuild
cd /root/9router && npm run build
pm2 restart 9router
```

### Option 2: Check for Missing Source Code

If this is a cloned repo, verify:
- Correct branch checked out
- Source files not in different location
- `.gitignore` not excluding `src/app/**/*.tsx`

```bash
git -C /root/9router status
git -C /root/9router log --oneline -5
git -C /root/9router ls-files 'src/app/**/*.tsx' 'src/app/**/*.jsx'
```

### Option 3: Add Catch-All Route (Temporary)

```bash
mkdir -p /root/9router/src/app/\[...slug\]
cat > /root/9router/src/app/\[...slug\]/page.tsx << 'EOF'
export default function CatchAll({ params }: { params: { slug: string[] } }) {
  return (
    <div style={{padding: '2rem', fontFamily: 'system-ui'}}>
      <h1>9Router</h1>
      <p>Route: /{params.slug?.join('/') || ''}</p>
      <p>No page defined for this route.</p>
    </div>
  )
}
EOF
```

## Prevention Checklist for Future Next.js Deployments

- [ ] Verify `src/app/page.tsx` exists before build
- [ ] Verify `src/app/layout.tsx` exists (required for App Router)
- [ ] Check `npm run build` output shows expected pages (not just `_global-error`)
- [ ] Test `curl localhost:PORT` returns 200 before PM2 deploy
- [ ] Check `routes-manifest.json` `staticRoutes` array has expected pages

## Commands to Verify Fix

```bash
# After creating pages and rebuilding
cd /root/9router && npm run build
# Should show: ✓ Generating static pages (N/...) including /, /dashboard, /landing

pm2 restart 9router
curl -s http://localhost:20127 | head -5
# Should return HTML with "9Router Dashboard"

curl -s http://localhost:20127/dashboard | head -5
# Should return HTML with "Dashboard"

curl -s http://localhost:20127/api/health
# Should return API response (if API route exists)
```

## Related Files

- `/root/9router/next.config.mjs` — standalone output config
- `/root/9router/.env` — PORT=20127, NODE_ENV=production
- `/root/.hermes/skills/software-development/pm2-bot-ecosystem/references/9router-deployment.md` — full deployment guide