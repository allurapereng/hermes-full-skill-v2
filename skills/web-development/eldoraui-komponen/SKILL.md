---
name: eldoraui-komponen
description: "Use when menyalin komponen animasi Eldora UI."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [react, tailwind, shadcn, registry, komponen, animasi]
triggers:
  - butuh komponen animasi siap tempel (marquee, text reveal, background)
  - pasang eldoraui lewat shadcn registry
  - cari alternatif blok marketing/hero dari Eldora UI
  - komponen eldora tidak muncul di halaman
dependencies: [node, npm, react, tailwindcss, shadcn]
metadata:
  hermes:
    category: web-development
    tags: [react, tailwind, shadcn, registry, komponen]
    related_skills: [shadcn, web-build-ship, lenis-smooth-scroll]
---

# Eldora UI — bank komponen animasi

Komponen marketing/animasi React + TypeScript + Tailwind + Motion, didistribusikan sebagai
**shadcn registry** (bukan paket npm). Katalog: `eldoraui.site`; sumber: `karthikmudunuri/eldoraui`.

## When to use

- Butuh blok siap tempel: marquee, text reveal, animated badge/button, background effect, device frame.
- Proyek sudah Next.js/Vite + Tailwind + `components.json` (shadcn), jadi komponen bisa di-`add` langsung.
- Mentok ide desain — mau melihat varian animasi yang sudah jadi, bukan membangun dari nol.
- **Bukan untuk:** komponen form/tabel/logika aplikasi (pakai `shadcn` resmi); tema utuh; proyek tanpa Tailwind;
  menggambar ilustrasi custom (pakai skill desain).

## Langkah kerja

1. **Cek nama komponen** di `https://eldoraui.site/llms.txt` (daftar + tautan contoh), jangan menebak nama.
2. **Daftarkan namespace** sekali per proyek — `components.json`:
   ```json
   "registries": { "@eldoraui": "https://eldoraui.site/r/{name}.json" }
   ```
3. **Install**: `npx shadcn@latest add @eldoraui/marquee`. CLI menyalin sumber ke `components/` dan
   memasang dependensi yang disebut registry. Namespace gagal di-resolve → pakai URL langsung:
   `npx shadcn@latest add https://eldoraui.site/r/marquee.json`.
4. **Manual (tanpa CLI)**: `curl -s https://eldoraui.site/r/marquee.json | jq -r '.files[].content'`.
5. **Verifikasi**: `npx tsc --noEmit`, lalu render satu halaman; cek console tidak ada error dan
   komponen tampil di viewport 390 px maupun 1440 px.

## Contoh

```bash
# 1) registry terdaftar di components.json, lalu:
npx shadcn@latest add @eldoraui/animated-badge
npx shadcn@latest add @eldoraui/marquee

# 2) verifikasi cepat isi registry (nama, dependensi, jumlah file)
curl -s https://eldoraui.site/r/marquee.json | jq '{name, dependencies, files: (.files|length)}'
```

## Edge case

- **404 di `eldoraui.site/docs/components/<nama>`**: halaman dokumen tidak konsisten; daftar resmi
  yang bisa diandalkan ada di `llms.txt` dan di registry (`shx.app/r/eldoraui/<nama>`).
- **`@eldoraui` tidak dikenali CLI**: `components.json` belum punya entri `registries`, atau versi
  shadcn CLI lama. Tambahkan entri, atau pakai bentuk URL.
- **Komponen error di Next.js App Router**: banyak komponen perlu `"use client"` (Motion + hook).
  Bila CLI tidak menambahkannya, tambahkan sendiri di baris pertama.
- **Animasi berat** (photon-beam, hacker-background, marquee puluhan item) menaikkan LCP/TBT —
  batasi jumlah item dan matikan saat `prefers-reduced-motion`.
- **Dependensi tak terpasang**: registry menyebut `motion`/`framer-motion`, `clsx`, `tailwind-merge`,
  `lucide-react`; `cn()` dari `lib/utils.ts` harus ada.
- **Tailwind v4**: gaya global memakai `tw-animate-css`, bukan plugin `tailwindcss-animate` lama.

## Guardrail

- Jangan `git clone` repo penuh (~61 MB, monorepo + aset) hanya untuk satu komponen; ambil `.json`.
- Jangan menyalin `apps/www` ke proyek — yang dipakai hanya isi `files[]` dari registry.
- Lisensi MIT: pertahankan atribusi sumber di komentar kepala berkas.
- Kode komponen jadi milik proyek setelah disalin — jangan mengimpor dari CDN di produksi.
- Jangan mengklaim "terpasang" tanpa `tsc` dan render yang benar-benar dijalankan.

## Kriteria selesai

- `components.json` memuat entri `@eldoraui` (atau instalasi lewat URL terbukti jalan).
- `npx tsc --noEmit` exit 0 dan halaman yang memakai komponen ter-render tanpa error console.
- Dependensi baru tercatat di `package.json`.
- Laporan menyebut nama komponen, perintah install, dan bukti keluaran.

## Sumber

- `https://eldoraui.site/llms.txt` — daftar komponen + contoh resmi (dibuka 2026-12-21).
- `https://shx.app/r/eldoraui/marquee` — perintah `npx shadcn@latest add @eldoraui/marquee`, dependensi
  `utils@eldoraui`, lisensi MIT (dibuka 2026-12-21).
- `https://shx.app/r/eldoraui` — blok `components.json` `registries` dengan `https://eldoraui.site/r/{name}.json`
  dan jumlah 31 item (dibuka 2026-12-21).
- `https://github.com/karthikmudunuri/eldoraui/blob/main/registry.json` — bentuk registry: `items[].name`,
  `dependencies`, `registryDependencies` (dibuka 2026-12-21).
