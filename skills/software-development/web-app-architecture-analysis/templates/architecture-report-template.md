# Architecture Analysis Report Template

## Executive Summary

**Application:** [App Name / URL]
**Date:** [YYYY-MM-DD]
**Analyst:** [Agent/Session]
**Scope:** [Full app / Specific modules / Security only / etc.]

### Key Metrics
| Metric | Value |
|--------|-------|
| Total JS Files | [N] |
| Total JS Size (gz) | [KB] |
| Module Count | [N] |
| Inferred Tables | [N] |
| API Endpoints | [N] |
| External Dependencies | [N] |
| Critical Findings | [N] |
| High Findings | [N] |
| Medium Findings | [N] |
| Low Findings | [N] |

### One-Line Summary
> [One sentence describing the app's architecture, maturity, and primary risk]

---

## 1. Architecture Overview

### High-Level Diagram
```mermaid
graph TD
    A[Browser PWA] --> B[Supabase Auth]
    A --> C[Supabase Database]
    A --> D[Supabase Storage]
    A --> E[Google Apps Script Fallback]
    A --> F[External APIs]
```

### Narrative
[2-3 paragraphs describing the architecture: client-heavy vs server-heavy, offline-first, realtime usage, multi-tenant, etc.]

---

## 2. Tech Stack Deep Dive

| Layer | Technology | Version | Source |
|-------|------------|---------|--------|
| Hosting | [Vercel/Netlify/CF Pages/VPS] | - | HTTP headers / DNS |
| Frontend | Vanilla JS (ES Modules) | ES2020+ | `<script type=module>` |
| CSS Framework | [Bootstrap/Tailwind/None] | [x.y.z] | CDN links / package.json |
| UI Icons | [Bootstrap Icons/FontAwesome] | - | CSS links |
| Database | Supabase (PostgreSQL) | 15+ | Supabase client init |
| Auth | Supabase Auth | v2 | `supabase.auth` calls |
| Storage | Supabase Storage | - | `storage.from()` calls |
| Realtime | Supabase Realtime | - | `.channel().on('postgres_changes')` |
| Edge Functions | Supabase Edge Functions | Deno | `.functions.invoke()` |
| Fallback API | Google Apps Script | - | `callGASGet/Post` |
| PDF Generation | html2pdf.js | 0.10+ | CDN / import |
| QR Generation | api.qrserver.com | - | External API call |
| Charts | Chart.js | 4.4+ | CDN / import |
| PWA | Native (Manifest + SW) | - | manifest.json + SW reg |

---

## 3. Module Catalog

| File | Size | Type | Purpose | Key Exports / Globals |
|------|------|------|---------|----------------------|
| `js/app.js` | [KB] | Bootstrap | Auth, routing, global state, API helpers | `loadMenu`, `session`, `callGAS*`, `showToast` |
| `js/dashboard.js` | [KB] | Feature | Stats, charts, quick actions | `loadDashboardView` |
| `js/warga.js` | [KB] | Feature | CRUD warga, foto, TTD, import/export | `loadWargaView`, `renderWargaCustom` |
| ... | ... | ... | ... | ... |

---

## 4. Inferred Database Schema

```sql
-- Core tables (inferred from JS patterns)
CREATE TABLE warga (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    nik text UNIQUE NOT NULL,
    nama text NOT NULL,
    rt text,
    rw text,
    alamat text,
    hp text,
    foto_url text,
    ttd_url text,
    role text CHECK (role IN ('Warga', 'RT', 'ADMIN')),
    created_at timestamptz DEFAULT now()
);

CREATE TABLE iuran (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    nik text REFERENCES warga(nik),
    nama text,
    bulan text,
    tahun integer,
    nominal numeric,
    status text CHECK (status IN ('Belum Lunas', 'Menunggu Verifikasi', 'LUNAS')),
    bukti_transfer text,
    tanggal_bayar timestamptz,
    diterima_oleh text,
    created_at timestamptz DEFAULT now()
);

-- ... additional tables
```

### RLS Policy Assumptions
| Table | Policy | Evidence |
|-------|--------|----------|
| `warga` | `role='RT'` sees all; `role='Warga'` sees own | `select('id, nama')` for warga, `select('*')` for RT |
| `iuran` | RT: all; Warga: own nik | Filter by `nik` in warga view |
| ... | ... | ... |

---

## 5. API Contract

### Supabase REST (Auto-generated)
| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/rest/v1/warga` | GET/POST/PATCH/DELETE | Bearer (anon) | CRUD warga |
| `/rest/v1/iuran` | GET/POST/PATCH/DELETE | Bearer (anon) | CRUD iuran |
| ... | ... | ... | ... |

### Supabase Realtime
| Channel | Event | Table | Filter |
|---------|-------|-------|--------|
| `warga-changes` | INSERT/UPDATE/DELETE | `warga` | - |

### Edge Functions
| Function | Method | Body | Response |
|----------|--------|------|----------|
| `generate-surat` | POST | `{ jenis, data }` | `{ pdfUrl }` |

### External APIs
| Service | Endpoint | Purpose | Auth |
|---------|----------|---------|------|
| QR Server | `https://api.qrserver.com/v1/create-qr-code/` | Dynamic QRIS | None |
| WhatsApp | `https://wa.me/` | Deep links | None |
| GAS Fallback | `https://script.google.com/macros/s/.../exec` | Legacy sync | None |

---

## 6. Security Analysis

| # | Finding | Severity | Category | Evidence | Recommendation |
|---|---------|----------|----------|----------|----------------|
| 1 | [Title] | Critical/High/Med/Low | [Auth/Data/XSS/Config] | [Code location] | [Fix] |
| 2 | ... | ... | ... | ... | ... |

### Common Checks Performed
- [ ] No service_role key in frontend
- [ ] RLS enabled on all user tables
- [ ] CSP headers present
- [ ] No eval/innerHTML with user data
- [ ] JWT stored securely (httpOnly cookie preferred over localStorage)
- [ ] File upload validation (type, size, malware scan)
- [ ] Rate limiting on auth endpoints
- [ ] PII not in public storage buckets

---

## 7. Deployment & Ops

| Aspect | Current | Recommended |
|--------|---------|-------------|
| Hosting | Vercel (static) | Vercel / Cloudflare Pages |
| Build | None (zero-build) | None / Vite for bundling |
| Env Vars | Embedded at deploy | Vercel Environment Variables |
| Domain | `sirt5.vercel.app` | Custom domain + HTTPS |
| Monitoring | None | Vercel Analytics + Supabase Logs |
| Backups | Supabase PITR | Daily PG dumps + Supabase backup |
| Scaling | Auto (Vercel + Supabase) | Monitor Supabase connection pool |

---

## 8. Migration / Clone Checklist

- [ ] Create new Supabase project
- [ ] Run inferred schema SQL (adjust types, add indexes)
- [ ] Enable RLS + create policies per assumptions
- [ ] Create storage buckets (public/private per inference)
- [ ] Deploy Edge Functions (if any)
- [ ] Configure Auth providers (email, OAuth)
- [ ] Set up Realtime publications
- [ ] Deploy frontend to Vercel/Netlify
- [ ] Set env vars: `SUPABASE_URL`, `SUPABASE_ANON_KEY`
- [ ] Test auth flow (signup, login, session restore)
- [ ] Test each CRUD module
- [ ] Test PWA install + offline
- [ ] Load test (k6 / artillery)
- [ ] Security scan (OWASP ZAP / nucle)

---

## 9. Recommendations

### Quick Wins (Low effort, high impact)
1. [ ] Add CSP header via Vercel `headers` config
2. [ ] Move JWT to httpOnly cookie (Supabase `useCookie` adapter)
3. [ ] Enable Supabase `pg_stat_statements` for query perf
4. [ ] Add Sentry for error tracking

### Medium Term
1. [ ] Migrate to Vite for bundling, code-splitting, tree-shaking
2. [ ] Add TypeScript for type safety
3. [ ] Implement proper error boundaries per feature
4. [ ] Add unit tests (Vitest) for utils, QRIS, PDF generation

### Long Term
1. [ ] Consider Next.js for SSR/SEO if public pages needed
2. [ ] Multi-tenancy: add `rt_id` to all tables, RLS per RT
3. [ ] Admin dashboard separate from warga app
4. [ ] Native mobile (Capacitor) for app store distribution

---

## Appendix

### Source Files Analyzed
- [List all files with paths]

### Tools Used
- Hermes browser toolset
- web_extract
- execute_code (aiohttp parallel fetch)
- Local static analysis

### Limitations
- RLS policies inferred, not verified
- Supabase Edge Functions not visible client-side
- GAS fallback code not accessible
- Minified bundles may hide logic