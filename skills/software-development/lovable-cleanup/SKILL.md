---
name: lovable-cleanup
description: "Use when removing Lovable scaffolding from a project."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [lovable, vite, react, cleanup, branding]
triggers: ["clean up my Lovable project", "remove Lovable branding", "de-Lovable", "I exported from Lovable", "audit for Lovable leftovers"]
dependencies: ["proyek Vite + React + Tailwind (ekspor Lovable/GitHub sync)", "npm", "akses ke aset brand baru bila sudah ada"]
metadata:
  hermes:
    category: software-development
    related_skills: ["lovable-cleanup", "seo-schema", "domain-migration"]
---

# Lovable cleanup

## When to use

- Pengguna meminta membersihkan proyek hasil Lovable: "clean up my Lovable project", "remove Lovable branding", "de-Lovable", "I exported from Lovable".
- Proyek mengandung `lovable-tagger` di `package.json`, `CLEANUP_SUMMARY.md`, `DEPLOYMENT_GUIDE.md`, `DEVELOPMENT_SUMMARY.md`, atau `index.html` masih memakai `<title>` generik/favicon Lovable.
- Ingin audit sisa scaffolding Vite/React sebelum rilis.
- **Bukan untuk:** proyek non-Vite/React tanpa jejak Lovable, migrasi framework, atau audit keamanan umum di luar area pembersihan ini.

## Area pembersihan

- **Dependency** — `lovable-tagger` dev dep + `componentTagger()` call in `vite.config.ts`.
- **Branding artifacts** — `favicon.ico/png`, `og-image.png`, `logo.png`, generic `<title>`, meta/OG tags.
- **Generated docs** — `CLEANUP_SUMMARY.md`, `DEPLOYMENT_GUIDE.md`, `DEVELOPMENT_SUMMARY.md`, `README` sisa generator.
- **Build config (Area 3)** — remove the tagger from Vite.
- **Entry points (Areas 4 & 6)** — clear runtime references.
- **Assets (Area 5)** — swap brand files (defer if assets not ready yet).
- **Docs & README (Areas 1 & 10)** — clean last so README reflects the cleaned project.
- **Environment & Git (Areas 9 & 12)** — security sweep.
- **SEO / deploy (Area 11)** — usually a no-op; confirm and move on.
- **Unused deps (Area 13)** — safe to defer until after ship if on a deadline.
- **Favicon / CDN cache (Area 15)** — do ASAP after assets are swapped; browser/CDN cache may hold old icon.

## Alur

1. Audit source/config dan dependencies (Area 2 & 7) — tetapkan setiap kandidat penghapusan sebelum mengubah.
2. Perbaiki build config (Area 3) — hapus tagger dari Vite.
3. Bersihkan entry point (Area 4 & 6) — referensi runtime.
4. Ganti aset brand (Area 5) — tunda bila aset belum siap.
5. Bersihkan docs & README terakhir agar mencerminkan proyek final.
6. Sweep environment & Git (Area 9 & 12) — pastikan tidak ada rahasia/URL Lovable.
7. Konfirmasi SEO/deploy (Area 11), lalu validasi build dan grep sisa.

Detail yang biasa diubah:
- `README.md` baris 1: ganti `# Welcome to your Lovable project` dengan judul proyek.
- Baris 5: hapus `https://lovable.dev/projects/REPLACE_WITH_PROJECT_ID`.
- Baris 11–19: hapus blok instruksi "Use Lovable".
- Baris 65–73: hapus blok "Deploy via Lovable / custom domain docs".
- `package.json`: hapus `"lovable-tagger"` dari `devDependencies`, ganti `"name"` dari `"vite_react_shadcn_ts"` ke nama asli (kebab-case), hapus script `"lovable"`/`"lovable:*"`.
- `vite.config.ts`: hapus `import { componentTagger } from "lovable-tagger"` dan `mode === 'development' && componentTagger()`; hapus `.filter(Boolean)` bila hanya untuk tagger.
- `index.html`: ganti `<title>` generik dan buang referensi generator/favicon Lovable.

## Perintah nyata

```bash
grep -n "lovable" package.json
grep -n "lovable\|componentTagger\|filter(Boolean)" vite.config.ts
grep -in "lovable\|generator" index.html
grep -Rin "lovable" --exclude-dir=node_modules --exclude-dir=.git . | head -50

# setelah edit
npm uninstall lovable-tagger
npm run build
```

## Jebakan

- ❌ **Don't:** Remove `@radix-ui/react-slot` — it's an indirect dep of most shadcn components.
- ❌ **Don't:** Leave empty env vars like `LOVABLE_PROJECT_ID=` — delete the whole line.
- Jangan menghapus `.filter(Boolean)` bila plugin lain juga bergantung padanya; periksa array plugins.
- Jangan menghapus `lovable-tagger` sebelum memastikan tidak ada import tersisa di config/test.
- Ganti aset `favicon.ico/png` dengan benar; setelah deploy, purge cache CDN/browser (Area 15).
- Jangan menaruh kredensial/URL Lovable di commit; sweep `.env*` dan riwayat Git bila perlu.
- README dibersihkan terakhir agar tidak menyebut langkah yang sudah dihapus.

## Verifikasi

- `grep -Rin "lovable" --exclude-dir=node_modules --exclude-dir=.git .` tidak menemukan sisa yang relevan (kecuali catatan historis yang disengaja).
- `npm run build` lulus; `npm ls lovable-tagger` tidak lagi menampilkan paket.
- `index.html` punya judul, favicon, dan OG image brand baru; tidak ada URL `lovable.dev`.
- Uji negatif: build sebelum `vite.config.ts` bersih harus gagal atau masih memuat tagger, membuktikan pembersihan berpengaruh.

## Rujukan

- references/asli.md
- references/favicon-vercel-cleanup.md
- scripts/write-transparent-favicon.js

## Sumber

- https://docs.lovable.dev/integrations/git-sync-overview — ekspor/sinkronisasi kode Lovable ke repo sendiri.
- https://docs.lovable.dev/introduction/faq — opsi download codebase/ekspor proyek.
- https://npmjs.com/package/lovable-tagger — paket `lovable-tagger` dan plugin Vite-nya.
