---
name: ui-setup
description: "Use when setting up a new StyleSeed design system."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [styleseed, design-system, tailwind, setup, ui]
triggers: ["StyleSeed first setup", "/ss-setup", "configure StyleSeed", "new project design system setup", "STYLESEED.md missing"]
dependencies: ["StyleSeed skill/engine terpasang", "Node.js untuk resolver", "proyek React + Tailwind v4"]
metadata:
  hermes:
    category: software-development
    related_skills: ["ui-setup", "ui-ux-pro-max", "unsloop", "ui-diff"]
---

# StyleSeed setup (ui-setup)

## When to use

- Proyek pertama kali memakai StyleSeed dan `STYLESEED.md` belum ada.
- Pengguna memanggil `/ss-setup` atau minta konfigurasi awal design system (grammar, domain, page type, brand recipe, palette).
- Proyek React + Tailwind v4 membutuhkan skin/warna dan salah satu workflow domain (SaaS, e-commerce, fintech, sosial, produktivitas).
- **Bukan untuk:** proyek yang sudah punya `STYLESEED.md` valid (pakai `/ss-update`); menambah satu komponen ke sistem mapan (pakai `/ss-component`); proyek non-React atau non-Tailwind v4 (belum didukung); sekadar mengganti brand skin bisa langsung tukar `theme.css`.

## Alur

1. **Tentukan pilihan** — inferensi dari permintaan dan proyek: apa yang dibuat, siapa penggunanya, mouse atau sentuh. Tanya hanya bila jenis produk tidak disebut. Selalu tetapkan key color: milik pengguna bila diberikan; jika tidak, warna primer palette terpilih dan laporkan sebagai pilihan agen.
2. **Resolve selection** dengan flag (bukan menulis `STYLESEED.md` dulu):

```bash
node <installed-ss-resolve>/scripts/resolve-context.mjs --project-root . --agent claude \
  --adapter product-ui --grammar consumer-service --domain booking --page form \
  --recipe auto --palette civic-blue --palette-mode light \
  --key-color "#0B5CAD" --palette-character balanced
```

3. **Gambar satu layar kecil** — tulis `.styleseed/words.json` dalam bahasa pengguna, tiap teks 1–60 karakter:

```json
{
  "lang": "en", "heading": "The booking screen, one small part",
  "now": "Now", "then": "Like GitHub", "other": "Round buttons",
  "title": "Book a repair",
  "rows": [["Bicycle", "City bike"], ["Repair", "New brakes"], ["Drop-off", "Tuesday"]],
  "field": "What is wrong with it?", "placeholder": "The brakes squeak",
  "secondary": "Back", "primary": "Book this day"
}
```

Lalu:

```bash
node <installed-ss-resolve>/scripts/propose-system.mjs --project-root . \
  --surface touch --draw --words .styleseed/words.json
```

Gunakan `--surface pointer` untuk produk yang mouse-first dan `--like <id>` bila permintaan menyebut salah satu sistem terukur.
4. **Tanya satu pertanyaan tentang gambar** dan kalimat yang ditawarkan; `STYLESEED.md` ditulis setelah jawaban. Setup yang berhenti sebelum jawaban masih dianggap "missing design lock".
5. **Pilih domain dan workflow** setelah setup: SaaS → Hero + KPI Grid + Chart + Progress + Activity List; E-commerce → Hero + KPI Grid + Donut + Bar Chart + Orders List; Fintech → Hero + KPI Grid + Donut + Area Chart + Transactions; Social → Hero + Stats + Feed List + Trending Carousel; Productivity → Hero + KPI Grid + Progress + Task List.
6. **Skin/brand (opsional)** — palette default Purple `#721FE5` (toss), Blue `#2563EB`, Green `#059669`, Orange `#EA580C`, Red `#DC2626`, Dark `#18181B`, atau custom hex. Ubah `--brand` di `:root`; di `.dark` pakai versi lebih terang. Brand folder yang tersedia: `stripe`, `linear.app`, `vercel`, `notion`, `spotify`, `supabase`, `airbnb`. Untuk font, ubah `@import` di `css/fonts.css` dan `font-family` di `css/base.css`. Untuk mengganti skin proyek yang sudah jadi, langsung tukar `theme.css`.
7. **Verifikasi** `STYLESEED.md` tertulis, proposal terbaca, dan proyek bisa build dengan token baru.

## Perintah nyata

```bash
# prasyarat dan status berkas
ls STYLESEED.md .styleseed/words.json 2>/dev/null
node --version

# cek token brand hasil setup
grep -n -- "--brand" theme.css

# build proyek (React + Tailwind v4)
npm run build
```

## Jebakan

- Jangan menulis `STYLESEED.md` sebelum pengguna menjawab pertanyaan gambar; workflow lain akan menganggap design lock hilang.
- `--palette-mode` adalah mode milik palette; tanpa itu palette gelap bisa keluar terang.
- Jangan memakai `/ss-setup` untuk proyek yang sudah punya `STYLESEED.md` valid — pakai `/ss-update`.
- Untuk satu komponen di sistem mapan, pakai `/ss-component`; untuk referensi yang belum ada grammar-nya, jalankan `/ss-reference` dulu.
- Setup menetapkan metode desain, bukan meniru brand favorit; `--like` hanya untuk sistem terukur.
- Jangan menebak path `<installed-ss-resolve>`; cari direktori engine StyleSeed yang terpasang.

## Verifikasi

- Resolver mengembalikan selection yang bisa direproduksi dengan argumen sama.
- `.styleseed/proposals/` berisi satu halaman proposal yang bisa dibuka; ukuran ada di dokumen, bukan di gambar.
- `STYLESEED.md` muncul hanya setelah jawaban pengguna dan berisi grammar, domain, page type, palette, key color, serta lock.
- Uji negatif: menjalankan resolver tanpa `--palette-mode` pada palette gelap harus menunjukkan ketidakcocokan mode yang perlu dikoreksi.

## Rujukan

- references/asli.md

## Sumber

- https://github.com/bitjaru/styleseed — StyleSeed, design-method engine untuk agent coding.
- https://github.com/bitjaru/styleseed/blob/main/skills/styleseed/workflows/ss-setup/WORKFLOW.md — workflow ss-setup, resolver, propose-system, aturan `STYLESEED.md`.
- https://github.com/bitjaru/styleseed/blob/main/README.md — cakupan skill dan 22 workflow.
- https://github.com/bitjaru/styleseed/releases — versi dan perubahan workflow.
