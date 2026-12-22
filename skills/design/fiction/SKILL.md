---
name: fiction
description: 'Use when cartoon story site: rounded shapes, narration.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, fiction, playful, cartoon, illustration, storytelling]
triggers: ["playful website", "cartoon UI", "story site", "rounded shapes", "illustration-first"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Fiction — situs cerita yang lucu, dengan aturan yang serius

Fiction adalah wajah kartun untuk sebuah cerita: bentuk bulat, warna ceria, ilustrasi, dan gerak
yang kenyal. Kebahagiaannya terkendali—tanpa grid dan aturan yang konsisten, kelucuan berubah
menjadi kekacauan. Duolingo membuktikannya: peralihan ke bentuk lebih bulat dan ilustrasi vektor
(2018) membuat aplikasi terasa ramah tanpa mengorbankan keterbacaan.

## When to use

- Situs buku cerita, komik, game anak, author site, atau kampanye yang menekankan narasi.
- Brief menyebut "playful", "cartoon", "lucu", "ceria", "seperti Duolingo", atau "ilustrasi".
- Ada tokoh, maskot, atau alur cerita yang bisa dipandu scroll.
- Pengguna cukup muda atau bersenang-senang; bukan operator kerja.

Bukan untuk: aplikasi kerja atau dasbor (`ant`, `enterprise`); situs perusahaan formal (`corporate`);
gaya gelap sinematik (`dramatic`); tampilan ramah tetapi tenang untuk produk dewasa (`friendly`).

## Aturan inti (ambang, bukan selera)

1. **Satu bahasa bentuk**: radius konsisten 1–2rem (pil untuk tombol), bayangan keras
   `0 6px 0 rgb(0 0 0 / .9)`, dan satu kepribadian gerak (mis. pegas 200ms). Jangan mencampur sudut
   tajam, radius berbeda-beda, dan bayangan blur dalam satu layar.
2. **Palet 5 warna**: krem `#FFF6EC`, tinta plum `#241A3D` (15.23:1 di atas krem), coral `#FF6B6B`,
   teal `#4ECDC4`, kuning `#FFD93D`. Coral di atas krem hanya **2.6:1**—jangan untuk teks; pakai
   sebagai bidang, stiker, atau di atas tinta.
3. **Kontras dulu, lucu kemudian**: body ≥ 4.5:1, teks besar ≥ 3:1. Jangan memakai kuning/coral untuk
   teks di atas krem.
4. **Ilustrasi = komunikasi**: gaya vektor, detail sesedikit mungkin agar bentuknya langsung
   dikenali; ilustrasi harus tetap terbaca saat diperkecil ke 48px.
5. **Tipografi**: heading bulat (Baloo 2 / Nunito), body sans yang ramah; maksimal 2 keluarga + 1
   aksen tulis tangan (Caveat) untuk anotasi, tidak pernah untuk body. Rotasi ±2° hanya untuk
   heading/stiker.
6. **Narasi per scroll**: setiap section = satu beat cerita (masalah → kejutan → penyelesaian);
   section tingginya cukup untuk satu gagasan, bukan satu layar penuh teks.
7. **Gerak kenyal berbatas**: satu gerakan per elemen, durasi 150–300ms, easing pegas; hormati
   `prefers-reduced-motion` dan jangan memantul tanpa henti.

## Langkah kerja

1. Tulis alur cerita 3–5 beat; tentukan emosi tiap beat (ingin tahu, lucu, lega).
2. Tetapkan 5 warna dan 2 font; hitung kontras teks.
3. Buat komponen dasar: tombol pil, kartu stiker bergaris tebal, badge, dan pembatas bergelombang.
4. Rancang tokoh/maskot dalam 3 pose, simpan sebagai SVG; jangan memakai emoji sebagai tokoh utama.
5. Susun halaman mengikuti beat; beri satu ilustrasi besar per beat dan teks pendek.
6. Uji di 360px, cek teks tidak mengecil di bawah 16px, dan uji tanpa animasi.

## Contoh

```css
:root {
  --paper: #fff6ec;
  --ink: #241a3d;            /* 15.23:1 di atas paper */
  --coral: #ff6b6b;          /* 2.6:1 di atas paper — bidang saja */
  --teal: #4ecdc4;
  --sun: #ffd93d;
  --round: "Baloo 2", "Nunito", system-ui, sans-serif;
  --body: "Nunito", system-ui, sans-serif;
}
body { background: var(--paper); color: var(--ink); font: 400 18px/1.6 var(--body); }
h1, h2 { font-family: var(--round); line-height: 1.1; letter-spacing: -0.01em; }
h1 { font-size: clamp(2.25rem, 6vw, 4rem); }
.btn {
  font: 700 1rem/1 var(--round);
  background: var(--teal); color: var(--ink);
  border: 3px solid var(--ink); border-radius: 999px;
  padding: 12px 24px; box-shadow: 0 6px 0 rgb(0 0 0 / .9);
  transition: transform 150ms cubic-bezier(.34,1.56,.64,1), box-shadow 150ms;
}
.btn:hover { transform: translateY(-2px) rotate(-1deg); box-shadow: 0 8px 0 rgb(0 0 0 / .9); }
.btn:active { transform: translateY(4px); box-shadow: 0 2px 0 rgb(0 0 0 / .9); }
.sticker {
  background: #fff; border: 3px solid var(--ink); border-radius: 1.5rem;
  padding: 20px; box-shadow: 0 6px 0 rgb(0 0 0 / .9); transform: rotate(-2deg);
}
.sticker:nth-child(even) { transform: rotate(2deg); }
.wave { display: block; width: 100%; height: 48px; color: var(--paper); }
```

## Edge cases

- **Teks di atas ilustrasi ramai**: beri kartu putih bergaris tebal atau scrim krem; jangan
  menaruh teks langsung di atas gambar berwarna.
- **Rotasi berlebihan**: maksimal ±2° dan hanya untuk stiker/heading; beberapa elemen miring
  sekaligus membuat baris teks sulit diikuti.
- **Anak-anak vs teks panjang**: pecah menjadi kalimat pendek (≤ 12 kata per baris), tombol besar
  ≥ 44px.
- **Animasi tanpa henti**: matikan saat `prefers-reduced-motion`; sediakan versi statis yang tetap
  lucu.
- **Foto**: bingkai seperti polaroid dan jadikan pendukung; ilustrasi tetap utama.
- **Mode gelap**: jarang cocok; jika diminta, gunakan plum sebagai latar dan krem sebagai teks, bukan
  membalik semua warna.

## Guardrail

- Jangan memakai lebih dari satu bahasa radius, shadow, dan easing.
- Jangan memakai coral/kuning untuk teks di atas krem.
- Jangan menjadikan emoji sebagai ilustrasi utama atau ikon bermakna.
- Jangan memakai font tulisan tangan untuk body atau tombol.
- Jangan menumpuk lebih dari satu gerakan pada elemen yang sama.
- Jangan menyembunyikan navigasi di balik animasi; menu tetap bisa dijangkau keyboard.

## Kriteria selesai

- [ ] Satu set radius (1–2rem), hard shadow, dan easing di seluruh halaman.
- [ ] Palet 5 warna; teks memakai tinta/krem dengan kontras ≥ 4.5:1.
- [ ] Ilustrasi SVG, terbaca di 48px, maksimal 3 pose tokoh.
- [ ] Dua font + satu aksen tulis tangan (opsional) untuk anotasi.
- [ ] Cerita 3–5 beat; tiap section satu gagasan.
- [ ] `prefers-reduced-motion` mematikan gerak; navigasi bisa diakses keyboard.

## Sumber

Dibuka 21 Des 2026. Query: "playful cartoon web design rounded shapes"; "storytelling fiction website
design"; "cartoon UI design playful character".

- Duolingo Blog — Shape language: Duolingo's art style (peralihan 2018 ke bentuk lebih bulat dan
  ramah, tombol bulat di atas putih, ilustrasi vektor, detail sesedikit mungkin agar terbaca, skala
  fleksibel): https://blog.duolingo.com/shape-language-duolingos-art-style
- PageWeave — Playful (palet `#fff6ec` `#241a3d` `#ff6b6b` `#4ecdc4` `#ffd93d`; Baloo 2 + Nunito;
  radius 1–2rem, pil, shadow keras `0 6px 0`, rotasi ±2°, chroma OKLCH 0.15–0.22, satu kepribadian
  animasi): https://design.pageweave.dev/styles/playful
- Framer — 7 storytelling websites (scroll sebagai perjalanan naratif; font membangun tone):
  https://framer.com/blog/storytelling-websites
