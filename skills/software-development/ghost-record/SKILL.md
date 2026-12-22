---
name: ghost-record
description: 'Use when recording a ghost-cursor React demo take.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [react, ghost-cursor, demo, playwright, recording, ux]
triggers:
  - merekam demo komponen React dengan kursor palsu (ghost cursor)
  - membuat "take" untuk docs/showcase yang bisa diputar ulang
  - mengubah langkah demo menjadi skrip yang deterministik
dependencies:
  - node >= 20
  - playwright + chromium (dev dependency proyek)
  - "@imuratalpay/ghost-cursor >= 0.2.0"
  - motion
metadata:
  hermes:
    category: software-development
    tags: [react, ghost-cursor, demo, playwright]
---

# ghost-record — rekam satu take komponen React dengan ghost cursor

Ghost cursor memutar ulang "take" terekam di komponen React nyata dengan event
DOM asli, lalu menyingkir saat pembaca menggerakkan pointer. Skrip
`scripts/ghost-record.mjs` membuka route sementara, menjalankan langkah, dan
menulis file take JSON di samping komponen.

## When to use

- Perlu demo komponen (tombol like, share, form) yang terlihat seperti gerakan
  kursor manusia, bukan video yang direkam manual.
- Ingin langkah demo tersimpan sebagai data yang bisa diputar ulang di
  dokumentasi atau halaman fitur.
- Mengubah skenario demo menjadi langkah yang konsisten setelah perubahan UI.

**Bukan untuk:** tes end-to-end (pakai Playwright test/codegen); animasi video
umum; komponen yang tidak diekspor atau tidak dibungkus GhostCursor. Jangan
merekam layar berisi data sensitif/rahasia.

## Langkah kerja

1. Di proyek target, pasang dependensi:

```bash
npm install @imuratalpay/ghost-cursor motion
npm install --save-dev playwright
npx playwright install chromium
```

2. Pastikan komponen diekspor dengan nama yang mudah dicari (`LikeButton` di
   `components/like-button.tsx`). Resolusi skrip: nama export PascalCase →
   nama file kebab-case → teks/aria-label di JSX → tanya pengguna.
3. Rekam satu take dengan langkah terurut:

```bash
node scripts/ghost-record.mjs \
  --component components/like-button.tsx#LikeButton \
  'hover @like' 'click @like' 'click role=button[name=Share]' 'click text=Copy link'
```

4. Atur konteks bila perlu: `--props '{"label":"Like"}'`, `--height 480`,
   `--out docs/like.take.json`, `--seed 7`, `--speed 1.2`, `--ignore .cookie`.
5. Jalankan `--headed --keep` untuk memeriksa langsung; matikan setelah selesai
   agar server sementara berhenti.
6. Verifikasi take: file JSON ada, putar ulang di halaman demo, dan pastikan
   kursor menghilang saat pointer digerakkan.

## Contoh

Target langkah: `@name` (data-ghost-id → data-testid → id), `role=button[name=…]`,
`label=Email`, `text=…`, atau CSS selector. Langkah yang didukung: `click`,
`hover`, `type "<teks>"`, `press <Key>`, `wait <ms>`, `move <x> <y>`, bisa
digabung dengan `;` dalam satu argumen.

## Edge case

- Komponen tanpa export → skrip gagal; tambahkan export atau sebut
  `--component file#Nama`.
- Lebih dari satu komponen cocok → persempit nama file/export, jangan menebak.
- `--url` melewati penemuan route; halaman harus sudah memuat komponen dalam
  GhostCursor.
- Beberapa elemen cocok dengan target → tambahkan `data-ghost-id` atau gunakan
  `--ignore`.
- Distribusi baru memakai `npx uidecisions install ghost-cursor` dengan
  `UIDECISIONS_KEY`; jangan pernah mencetak/menulis key ke chat atau repo.
- Mode `--keep` meninggalkan server; bersihkan manual setelah debug.

## Guardrail

- Jangan merekam halaman login, data pelanggan, token, atau isi rahasia.
- Jangan mengedit berkas vendor (`vendor/ghost-cursor`) manual; update lewat
  tool resmi.
- Jangan mengirim `UIDECISIONS_KEY` ke model/chat atau commit ke git.
- Jangan mengklaim take valid tanpa memutarnya ulang di browser.

## Kriteria selesai

- Perintah exit 0 dan path file take dilaporkan.
- Take diputar ulang: klik/transisi terjadi, kursor menghilang saat pointer
  pembaca masuk.
- Tidak ada data sensitif di rekaman; server sementara sudah berhenti.

## Sumber

- https://uidecisions.dev/tools/ghost-cursor — instalasi, versi 0.2.1, Node 20+
- https://ghost-cursor.muratalpay.me/llms.txt — ringkasan API untuk agen
- https://playwright.dev/docs/codegen — generator aksi/locator Playwright
- https://registry.npmjs.org/@imuratalpay%2Fghost-cursor — metadata paket npm
