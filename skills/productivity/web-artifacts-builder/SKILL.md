---
name: web-artifacts-builder
description: 'Use when bundling React and shadcn into one HTML file.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [frontend, artifacts, react, shadcn, bundling]
triggers:
  - "bikin artifact HTML satu berkas dari React"
  - "init-artifact.sh / bundle-artifact.sh"
  - "frontend multi-komponen untuk claude.ai artifact"
dependencies:
  - Node 18+ dan npm
  - scripts/init-artifact.sh, scripts/bundle-artifact.sh, scripts/shadcn-components.tar.gz
  - index.html di root proyek (syarat bundling)
metadata:
  hermes:
    category: productivity
---

# Web Artifacts Builder

Membangun artifact frontend multi-komponen lalu memadatkannya jadi **satu berkas HTML**
(`bundle.html`) yang bisa dibuka tanpa server. Stack: React 18 + TypeScript + Vite +
Tailwind 3.4.1 + shadcn/ui, dibundel Parcel lalu di-inline dengan `html-inline`.

## When to use

- Diminta artifact HTML yang butuh state, routing, atau banyak komponen shadcn/ui.
- Proyek React yang hasil akhirnya harus satu berkas mandiri untuk dibagikan/di-preview.
- Perlu 40+ komponen shadcn/ui dan Radix sudah terpasang tanpa install manual.

Bukan untuk: artifact HTML/JSX satu berkas sederhana (tulis langsung, tanpa build) -> tidak perlu skill ini; deploy situs ke URL/hosting -> `publish-site` atau `web-build-ship`; slide deck -> `frontend-slides`.

## Langkah kerja

1. Inisialisasi proyek (jalankan dari direktori skill, atau pakai path absolut script):
   `bash scripts/init-artifact.sh <nama-proyek>` lalu `cd <nama-proyek>`.
   Script menyiapkan React+TS (Vite), Tailwind 3.4.1 + tema shadcn, alias `@/`,
   40+ komponen shadcn, dependensi Radix, `.parcelrc`, dan kompatibilitas Node 18+.
2. Tulis/ubah kode aplikasi di `src/`. Jangan install ulang komponen shadcn.
3. Bundel: `bash scripts/bundle-artifact.sh`. Syarat: `index.html` ada di root.
   Script memasang `parcel`, `@parcel/config-default`, `parcel-resolver-tspaths`,
   `html-inline`; membuat `.parcelrc`; build tanpa source map; inline semua aset.
4. Cek hasil: `ls -lh bundle.html`; pastikan tidak ada tag yang masih menunjuk CDN
   (`grep -Eo '<(script|link)[^>]+(src|href)=\"https?://' bundle.html | head`).
5. Sajikan `bundle.html` ke user.
6. Uji visual **hanya jika diminta atau ada masalah** — testing di depan menambah
   latensi sebelum artifact bisa dilihat.

## Contoh

```bash
bash scripts/init-artifact.sh budget-dashboard
cd budget-dashboard
# ... edit src/App.tsx ...
bash scripts/bundle-artifact.sh   # -> bundle.html
python3 - <<'PY'
import re,pathlib
h=pathlib.Path('bundle.html').read_text()
print('bytes',len(h),'remote tags',len(re.findall(r'<(?:script|link)[^>]+https?://',h)))
PY
```

## Edge case

- `bundle-artifact.sh` gagal bila `index.html` tidak ada di root proyek.
- Node < 18: `init-artifact.sh` berhenti dengan error; Node 18 dipin ke Vite 5.4.11, Node 20+ ke Vite terbaru. Jangan paksa Vite terbaru di Node 18.
- Komponen yang tidak dipakai tetap ikut terpasang di `node_modules`; Parcel membuang yang tidak ter-reach, jadi ukuran `bundle.html` lebih kecil dari `node_modules`.
- Alias `@/` butuh `parcel-resolver-tspaths` (sudah dipasang script); import relatif tetap aman.
- Jangan mengharapkan source map di bundel (build sengaja tanpa source map).

## Guardrail

- **Hindari "AI slop"**: layout serba center, gradien ungu, sudut membulat seragam, dan font Inter. Pilih tipografi/layout yang jelas alasannya.
- Jangan kirim artifact yang masih memuat aset dari internet — hasil harus mandiri.
- Jangan uji berulang di depan user tanpa perlu; sajikan dulu, uji atas permintaan.
- Jangan mengubah script inisialisasi/bundling untuk "mempercepat" tanpa menguji ulang satu build.

## Kriteria selesai

- `bundle.html` ada, ukurannya masuk akal, dan bisa dibuka langsung di browser.
- Tidak ada tag `script`/`link` yang menunjuk URL eksternal.
- Komponen yang diminta user tampil (dicek dari screenshot bila uji visual dijalankan).
- Path berkas dan perintah build dilaporkan.

## Sumber

- https://raw.githubusercontent.com/anthropics/skills/main/skills/web-artifacts-builder/SKILL.md (dibuka 2026-12-21) — langkah 1-5, daftar isi proyek hasil init, apa yang dilakukan script bundling, panduan menghindari AI slop, testing opsional.
- https://raw.githubusercontent.com/anthropics/skills/main/skills/web-artifacts-builder/scripts/init-artifact.sh (dibuka 2026-12-21) — gagal keras bila Node < 18; Node 18 memakai Vite 5.4.11, Node >= 20 memakai Vite terbaru.
- https://github.com/anthropics/skills/tree/main/skills/web-artifacts-builder/scripts (terlihat di hasil pencarian, 2026-12-21).
