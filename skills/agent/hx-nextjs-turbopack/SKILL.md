---
name: nextjs-turbopack
description: "Use when Next.js 16 Turbopack dev, build or analyze."
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# nextjs-turbopack

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/nextjs-turbopack/SKILL.md` (sumber asli).

Next.js 16+ memakai **Turbopack** sebagai bundler default untuk dev dan build: bundler
inkremental Rust yang mempercepat cold start dan HMR. Tidak perlu konfigurasi untuk
penggunaan dasar; cache filesystem aktif default (`turbopackFileSystemCacheForDev=true`
di dev, `...ForBuild=true` di build).

## When to Use

- Mengembangkan atau men-debug app Next.js 16+, terutama diagnose dev start/HMR lambat.
- Memilih antara Turbopack (default) dan Webpack (`--webpack`/`--custom-webpack`) saat plugin lama bermasalah.
- Menganalisis ukuran bundle produksi (`next analyze`, `next build --analyze`) atau memeriksa output route.
- Bukan untuk: migrasi Next.js lama ke 16 (pakai `next upgrade` + rilis resmi); bukan untuk bundler non-Next (Vite/esbuild); bukan untuk tuning React Server Components.

## Perilaku utama

- **Default dev**: `next dev` = Turbopack; paksa dengan `--turbopack`/`--turbo`.
- **Default build**: `next build` = Turbopack; `--webpack` memakai bundled webpack, `--custom-webpack` memakai webpack milik proyek.
- **Caching**: restart memakai pekerjaan sebelumnya; cache di `.next`. Jangan hapus `.next` rutin — itu membuang waktu cold start.
- **Analyzer**: `next analyze` (Turbopack) menganalisis output tanpa menghasilkan artefak build; `next build --analyze` menulis data untuk interactive analyzer.
- **`next typegen`**: generate tipe rute/halaman/layout/route handler tanpa build penuh.
- **`next info`**: cetak detail sistem/versi untuk laporan bug.
- **Bundle Analyzer (16.1+)**: eksperimental, untuk menemukan dependensi berat dan tuning code-splitting.

## Alur kerja

1. Cek versi: `npx next --version`; untuk Next 16.x pastikan Turbopack aktif (`next dev --help` menampilkan `--turbopack` enabled by default).
2. Jalankan `next dev`; ukur cold start + HMR. Bila lambat, pastikan tidak ada flag `--webpack`, cache tidak dibersihkan, dan tidak ada plugin webpack-only.
3. Dev bermasalah karena Turbopack? Uji isolasi dengan `next dev --webpack`; laporkan bug dengan `next info`.
4. Build: `next build`; untuk analisis ukuran pakai `next analyze` (tanpa artefak) atau `next build --analyze`.
5. Perbaiki: code-splitting, ganti dependensi berat, hindari import server-only di client component.

## Perintah nyata

```bash
next --version
next dev                      # Turbopack (default Next 16+)
next dev --turbopack          # paksa (alias --turbo)
next dev --webpack            # fallback bundled webpack (hanya bila bug/plugin)
next dev --custom-webpack     # pakai webpack yang di-install proyek
next build                    # Turbopack default
next build --webpack          # build dengan bundled webpack
next build --analyze          # data interactive analyzer
next analyze                  # analisis bundle Turbopack, tanpa artefak
next typegen                  # tipe rute tanpa build penuh
next start
next info
```

Dengan `npm run`, flag perlu `--`: `npm run dev -- --webpack`.

## Jebakan

- **`npm run dev --webpack`** → flag tidak sampai ke `next`; wajib `npm run dev -- --webpack`.
- **`--no-turbopack` sudah tidak dipakai** di Next 16; pakai `--webpack` (cek `next dev --help` untuk versi terpasang).
- **Plugin/loader webpack-only** tidak selalu jalan di Turbopack; jangan langsung "fix" dengan disable permanen tanpa mengukur.
- **Menghapus `.next` tiap restart** mematikan manfaat cache; hanya hapus saat cache korup.
- **`next analyze` bukan `next build`**; ia tidak menghasilkan artefak deploy.
- **Versi bervariasi**: perilaku build (Turbopack vs webpack) berubah antar rilis; cek dokumentasi rilis yang terpasang, jangan asumsi.
- **Import `server-only` bocor ke client** → error build; pisahkan modul.

## Best Practices

- Tetap di Next.js 16.x terbaru untuk stabilitas Turbopack dan caching.
- Prefer App Router + Server Components; hindari client component untuk data fetching statis.
- Untuk bundle besar, mulai dari `next analyze`, bukan dari menebak.

## Verifikasi

- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.
- Bandingkan `next dev` vs `next dev --webpack` saat mengklaim masalah spesifik Turbopack; lampirkan output `next info`.

## Rujukan

- Sumber: `affaan-m/ECC` — `.agents/skills/nextjs-turbopack/SKILL.md`

## Sumber

- https://nextjs.org/docs/app/api-reference/turbopack
- https://nextjs.org/docs/app/api-reference/cli/next
- https://nextjs.org/blog/next-16
- https://github.com/affaan-m/ECC
