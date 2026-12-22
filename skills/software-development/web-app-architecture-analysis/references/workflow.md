# Workflow

## Workflow

### Phase 0: Fingerprint dari permukaan publik (tanpa source code)

Saat target hanya bisa dilihat dari luar (tanpa repo/APK), empat langkah ini sudah cukup untuk menjawab "ini pakai apa":

1. **Header HTTP** → edge & server: `server: cloudflare` (edge/CDN), `x-powered-by: Express` (framework app),
   `Phusion Passenger`/`PleskLin` (hosting panel yang menjalankan app Node/Python/Ruby), `alt-svc: h3` (HTTP/3).
   Beberapa `x-powered-by` sekaligus = satu aplikasi di belakang panel hosting, bukan tiga aplikasi.
2. **HTML shell** → `<script src>` adalah petunjuk stack paling jujur: `cdn.socket.io` = realtime Socket.IO,
   `__NEXT_DATA__` = Next.js, `/_nuxt/` = Nuxt, nama berkas ber-hash di `assets/` = Vite. HTML kecil (±2 KB) + `data-page` berarti
   SPA yang dirender JS, jadi isi sebenarnya ada di bundle, bukan di HTML.
3. **Bundle JS** → hitung dulu (`wc -c`), lalu cari pola: `fetch(`, `axios`, `/api/`, `window.io(`, `.on("…")`, `.emit("…")`,
   dan string literal yang mengandung `/`. Nama event socket sering membocorkan alur bisnis (`join-job`, `job-result`).
4. **Buktikan layanan realtime hidup** dengan handshake publik: `GET /socket.io/?EIO=4&transport=polling` → balasan
   `{"sid":…,"upgrades":["websocket"],"pingInterval":…}`. Handshake ini sah dan tidak menyerang apa pun.

Bila target membalas `500 {"statusCode":…,"message":"Internal server error"}` untuk path dugaan, itu bukti path itu ada
(route Express terpasang) — catat sebagai petunjuk, jangan dijadikan temuan.

**Batas etika: berhenti di halaman publik + bundle + handshake.** Jangan menembak endpoint job/topup/admin, jangan brute path,
jangan coba payload. Sampaikan apa yang terbaca dan tawarkan lanjut hanya bila operator punya izin atas layanan itu.

### Phase 1: Recon & Discovery

1. **Navigate & Extract** — Load the target URL, get HTML + JS entry points:
   ```python
   browser_navigate(url=target)
   web_extract(urls=[target])
   ```

2. **Build Asset Manifest** — Identify all JS/CSS/assets from HTML:
   - `<script src=...>` tags (modules, bundles, CDN deps)
   - `<link rel=manifest>` for PWA config
   - `<meta>` tags for author, version, CSP
   - Inline scripts (config, bootstrap data)

3. **Fetch All Source Files** — Parallel download every JS/CSS asset:
   ```python
   # Use execute_code with aiohttp for concurrent fetches
   # Save to local dir: /tmp/<app-name>-analysis/{js,css,assets}/
   ```

### Phase 2: Static Code Analysis

For each JS module (prioritize by size/importance):

1. **Read & Categorize** — Determine module role:
   - `app.js` / `main.js` — Entry, auth, routing, global state
   - `api.js` / `client.js` — Backend communication (Supabase, REST, GraphQL)
   - `auth.js` — Login, session, token management
   - `ui/*.js` — Components, rendering, modals, forms
   - `features/<feature>.js` — Business logic per domain
   - `utils/*.js` — Helpers (crypto, compression, formatting)

2. **Extract Key Patterns** — Search for:
   - **Backend endpoints**: `fetch()`, `axios`, `supabase.from()`, `rpc()`
   - **Auth flows**: `signIn`, `onAuthStateChange`, JWT storage keys
   - **Database schema hints**: Column names in `select()`, `insert()`, `update()`
   - **Storage buckets**: `storage.from('bucket-name')`
   - **RLS indicators**: `select('*')` vs `select('id, name')` patterns
   - **External APIs**: CDN URLs, third-party services (QR, PDF, Maps, WA)
   - **Security**: CSP nonces, input sanitization, XSS vectors
   - **Offline/PWA**: Service worker registration, IndexedDB, Cache API

3. **Map Data Flow** — Build mental model:
   ```
   UI Event → Handler → API Call → Backend → Response → State Update → Re-render
   ```

### Phase 3: Architecture Reconstruction

Produce these deliverables (save as markdown in output dir):

1. **Tech Stack Matrix** — Table: Layer | Technology | Version | Source
2. **Module Dependency Graph** — Mermaid.js or text-based
3. **Inferred Database Schema** — SQL DDL from code patterns
4. **API Contract** — Endpoints, methods, payloads, auth headers
5. **Auth & Access Control Model** — Roles, guards, RLS assumptions
6. **Security Posture** — CSP, XSS risks, token storage, bucket policies
7. **PWA/Offline Capability** — Manifest, SW, caching strategy
8. **External Dependencies** — CDN, APIs, third-party services

### Phase 4: Report Generation

Use template at `templates/architecture-report-template.md`.

Report structure:
1. **Executive Summary** — App purpose, stack, maturity, deploy target
2. **Architecture Overview** — Diagram + narrative
3. **Tech Stack Deep Dive** — Per-layer detail
4. **Module Catalog** — Every JS file, size, purpose, key exports
5. **Inferred Schema** — Tables, columns, relationships, RLS notes
6. **Security Analysis** — Findings with severity (Critical/High/Med/Low)
7. **Deployment & Ops** — Hosting, env vars, build process, scaling
8. **Migration/Clone Checklist** — Steps to replicate on new infra
9. **Recommendations** — Improvements, risks, technical debt

