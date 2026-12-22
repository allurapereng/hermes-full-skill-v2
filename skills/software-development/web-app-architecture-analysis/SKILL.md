---
name: web-app-architecture-analysis
description: 'Use when analyze web app architecture from source code.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Web App Architecture Analysis & Code Audit

## Overview

This skill guides you through systematic **static analysis** of web applications — examining source code, inferring architecture, identifying tech stack, deducing database schemas, reviewing security patterns, and producing a comprehensive technical report. Unlike `dogfood` (interactive QA testing), this is **code-first, non-interactive analysis** for understanding, cloning, auditing, or migrating applications.

## When to Use

- Analyzing a competitor/target web app for architecture patterns
- Auditing a codebase before migration/refactor
- Understanding a PWA/SPA tech stack from deployed artifacts
- Inferring backend schema from frontend code
- Security review of client-side auth, storage, API patterns
- Producing technical documentation for stakeholders
- **Auditing a Laravel + Inertia.js + React codebase for bugs** — see `references/laravel-bug-patterns.md` for common patterns: `basename(null)` crashes, double-update without `else`, missing fields in `update()` vs `store()`, required image on non-essential entities, frontend/backend route mismatches

- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.

## Prerequisites

- Browser toolset (`browser_navigate`, `browser_snapshot`, `browser_console`, `browser_vision`)
- Web extraction (`web_extract`) for static content
- Code execution (`execute_code`, `terminal`) for parallel fetching
- File ops (`read_file`, `write_file`, `search_files`) for local analysis

## Tools Reference

| Tool | Purpose |
|------|---------|
| `browser_navigate` | Load page, get initial snapshot |
| `browser_snapshot` | DOM structure, meta tags, script refs |
| `browser_console` | Check for boot-time JS errors |
| `browser_vision` | Visual layout, PWA install prompt, responsive check |
| `web_extract` | Fast HTML/markdown extraction (no JS exec) |
| `execute_code` | Parallel fetch all assets, local analysis scripts |
| `read_file` / `write_file` | Local code review, report writing |
| `search_files` | Regex search across downloaded source |

## Pitfalls & Gotchas

- **Minified/bundled code** — Source maps (`.map`) may exist at same path; fetch them for readable source
- **Dynamic imports** — `import()` calls not visible in HTML; search code for string literals
- **Supabase vs REST** — `supabase-js` calls look like `.from('table').select()`; REST looks like `fetch('/rest/v1/table')`
- **RLS is invisible client-side** — Only infer from query patterns (select specific cols = likely RLS)
- **Env vars in build** — `NEXT_PUBLIC_*`, `VITE_*`, `import.meta.env` embedded at build time
- **PWA manifest** — Check `manifest.json` for name, icons, start_url, display mode
- **Service worker** — Check `navigator.serviceWorker.register()` path; fetch SW file for cache strategy
- **APK-embedded web apps** — When source code is bundled inside an APK (common for POS apps), use `unzip` + `apktool` + `jadx` to extract; APK analysis tools consume ~1GB+ disk — clean up immediately after. See `references/laravel-bug-patterns.md` for the full workflow.
- **Bundle ter-obfuscate** (variabel `_0x…`, string di-decode fungsi array) — pencarian teks endpoint akan kosong walaupun aplikasinya jelas punya API. Jangan simpulkan "tidak ada API"; pindah ke bukti perilaku: tag `<script>` CDN (socket.io dsb), handshake `/socket.io/`, nama properti state yang masih terbaca (`currentJobId`, `topupPollTimer`), dan pesan error JSON dari satu GET. Laporkan arsitektur dari petunjuk itu, bukan dari endpoint yang tidak terlihat.

## Reference Files

- `references/pwa-analysis-checklist.md` — Comprehensive PWA feature checklist
- `references/supabase-patterns.md` — Common Supabase client patterns & schema inference rules
- `references/vanilla-js-module-patterns.md` — ES module patterns in zero-build apps
- `references/laravel-bug-patterns.md` — Laravel + Inertia.js + React: common bug patterns (basename null crash, double-update, missing fields, required image on optional entities, route mismatches)

## Templates

- `templates/architecture-report-template.md` — Standard report structure
- `templates/schema-inference-rules.md` — Mapping JS patterns → SQL DDL

## Scripts

- `scripts/fetch-all-assets.py` — Concurrent downloader for all JS/CSS/assets from HTML
- `scripts/extract-supabase-schema.py` — Heuristic schema extractor from JS source
## Alur kerja

1. Ambil HTML/JS/CSS ke folder kerja: `curl` atau `web_extract`; simpan `index.html` + aset.
2. Enumerasi entry point: tag `<script>`/`<link>`, `manifest.json`, service worker, `import()` dinamis.
3. Dekode stack: React/Vue/Svelte dari bundle, API base URL dari string/`fetch`, auth dari cookie/localStorage.
4. Inferensi skema: jalankan `scripts/extract-supabase-schema.py <dir> <file.sql>` lalu verifikasi manual.
5. Petakan route frontend vs endpoint backend (sering ada route mismatch — lihat `references/laravel-bug-patterns.md`).
6. Tulis laporan dengan `templates/architecture-report-template.md`: stack, diagram, tabel, risiko, bukti (path:line).

## Perintah nyata

```bash
mkdir -p assets && curl -sL https://target.example/ -o assets/index.html
grep -oE '(src|href)="[^"]+\.(js|css)"' assets/index.html | cut -d'"' -f2 | sort -u
rg -n "NEXT_PUBLIC_|VITE_|import\.meta\.env|supabase\.createClient" assets | head -40
rg -n "\.from\('[^']+'\)|\.rpc\('[^']+'\)|/rest/v1/" assets | head -40
python3 scripts/extract-supabase-schema.py ./assets schema.sql
rg -n "fetch\(|axios\.|/api/" assets | head -60
python3 -m http.server 8000   # buka index.html lokal bila perlu
```

`scripts/fetch-all-assets.py` **tidak disertakan** di salinan skill ini — pakai loop `curl` di atas, atau `wget -r -l2 -A js,css,map` untuk unduhan rekursif.

## Jebakan

- **Minified** — cek `//# sourceMappingURL=` lalu ambil `.js.map` di path yang sama; tanpa itu nama fungsi hilang.
- **Bundle ter-obfuscate** (`_0x…`) — jangan simpulkan "tidak ada API"; cari tag `<script>` CDN, handshake `/socket.io/`, nama properti state, dan pesan error JSON.
- **Env var build-time** (`NEXT_PUBLIC_*`, `VITE_*`) tertanam di bundle — bisa membocorkan URL internal, bukan rahasia server.
- **RLS tak terlihat client-side** — hanya bisa diinfer dari pola query; nyatakan sebagai hipotesis, bukan fakta.
- **Supabase vs REST** — `.from('t').select()` vs `fetch('/rest/v1/t')`; keduanya bisa ada bersamaan.
- **APK-embedded web app** — `unzip` + `apktool` + `jadx`; bersihkan disk setelahnya (tool APK makan >1 GB).
- Header `Server`/`X-Powered-By` sering dihapus CDN — jangan dijadikan satu-satunya bukti stack.

## Verifikasi

- Setiap klaim stack harus punya bukti `path:line` atau URL aset; tulis "tidak terbukti" bila hanya dugaan.
- Jalankan `extract-supabase-schema.py` pada satu contoh: exit 0 dan file SQL berisi tabel konkret.
- Cocokkan minimal 2 route frontend dengan endpoint backend nyata sebelum menulis laporan.

## Sumber

- https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps
- https://supabase.com/docs/guides/api
- https://owasp.org/www-project-top-ten/
