---
name: senior-frontend
description: 'Use when scaffolding or optimizing React and Next.js apps.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Senior frontend

## When to use

- Scaffold proyek React/Next.js dengan TypeScript dan Tailwind CSS.
- Generate komponen atau custom hook mengikuti pola terbaik.
- Analisis bundle size dan optimasi dependency aplikasi frontend.
- Review pola React lanjutan (Compound Components, Render Props), aksesibilitas, dan testing.

- Bukan untuk: desain visual/UX menyeluruh (pakai `ui-ux-pro-max`), audit keamanan frontend, atau backend API.

## Alur kerja

1. Cek Node/npm dan direktori kerja; semua path CLI harus di dalam cwd (`safe_user_path` menolak path keluar).
2. Lihat rencana tanpa menulis: `python scripts/frontend_scaffolder.py my-app --template nextjs --dry-run`.
3. Scaffold: `python scripts/frontend_scaffolder.py my-app --template nextjs --features auth,api`.
4. `cd my-app && npm install && npm run dev`.
5. Generate komponen: `python scripts/component_generator.py Button --dir src/components/ui --type client --with-test`.
6. Analisis bundle: `python scripts/bundle_analyzer.py . --verbose`; baca health score, dependency berat, pola import.
7. Ganti dependency berat, ukur ulang, lalu jalankan test/lint dan cek aksesibilitas.

## Perintah kunci

```
python scripts/frontend_scaffolder.py my-app --template nextjs
python scripts/frontend_scaffolder.py dashboard --template nextjs --features auth,api
python scripts/frontend_scaffolder.py landing --template nextjs --dry-run
python scripts/component_generator.py Button --dir src/components/ui
python scripts/component_generator.py ProductCard --type client --with-test
python scripts/component_generator.py UserProfile --type server --with-story
python scripts/bundle_analyzer.py . --json
cd my-app && npm install && npm run dev
```

## Jebakan

- `--dry-run` dulu sebelum scaffold; script menulis banyak file.
- Hooks (`useState`, `useEffect`) hanya di client component; jangan taruh di server component.
- Script tidak menjalankan `npm install` atau test; langkah itu manual.
- Path absolut di luar workspace ditolak.
- Health score adalah heuristik dari `package.json`/import, bukan ukuran bundle nyata; konfirmasi dengan build.

## Verifikasi

- Jalankan scaffolder dengan `--dry-run` dan periksa daftar file.
- Jalankan `bundle_analyzer.py` 2x; skor dan temuan harus sama.
- `npm run build` (bila tersedia) untuk mengonfirmasi ukuran nyata.
- Klaim selesai hanya setelah keluaran alat dan build diperiksa.

## Sumber

- https://nextjs.org/docs/app/building-your-application/optimizing
- https://react.dev/learn
- https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA
- https://github.com/vercel/next.js
