---
name: modern
description: 'Use when editorial serif layouts need a current edge.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, modern, editorial, variable-fonts, fluid-type, css]
triggers: ["modern editorial", "layout majalah kontemporer", "variable font", "serif modern"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Modern — editorial serif dengan rasa 2026

Modern adalah editorial kontemporer: serif display besar, sans body, grid asimetris, tipe fluid,
variable font. Bedanya dengan editorial klasik: gerak halus, skala responsif, dan kecepatan tetap
dijaga — tren tidak boleh mengalahkan keterbacaan.

## When to use

- Situs brand, portofolio, studio, atau media yang butuh kesan majalah tetapi terasa sekarang.
- Brief minta "editorial modern", "serif besar", "variable font", "layout asimetris".
- Konten panjang dengan pull quote, kicker, dan hierarki visual yang kuat.

Bukan untuk: aplikasi padat fitur (`clean`, `material`); tampilan cetak dengan tekstur kertas
(`paper`); editorial klasik dengan drop cap dan grid ketat (`editorial`).

## Aturan inti (ambang, bukan selera)

1. **Pasangan tipe**: 1 serif display + 1 sans body (maks 2 keluarga; mono opsional untuk metadata).
   Variable font dipakai untuk sumbu weight/optical, bukan 6 file statis.
2. **Skala fluid**: `clamp()` untuk display, mis. `clamp(2.5rem, 5vw + 1rem, 5.5rem)`; body 16-18px;
   line-height display 1.05-1.15, body 1.55-1.65.
3. **Ukuran baris**: 60-75ch untuk body; pull quote 24-32ch; jangan membuat kolom < 45ch di desktop.
4. **Grid**: 12 kolom atau 8 kolom dengan offset asimetris; gutter >= 24px; konten maks 1200-1320px;
   gambar boleh keluar kolom, teks tidak.
5. **Hierarki**: kicker (uppercase, tracking 0.08em, 12-13px) -> headline -> dek -> body. Maks 1
   kicker dan 1 dek per section.
6. **Kontras**: teks >= 4.5:1; teks di atas gambar butuh scrim/overlay solid; jangan serif tipis di
   bawah 18px dengan warna abu.
7. **Gerak**: durasi 200-300ms, easing standar, hanya transform/opacity; `text-wrap: balance` untuk
   headline, `pretty` untuk paragraf; hormati reduced motion.

## Langkah kerja

1. Pilih 1 serif display + 1 sans body dari pasangan yang benar-benar tersedia (lisensi jelas).
2. Tetapkan skala fluid: 5 langkah display/heading + 2 langkah body; cek di 360px dan 1440px.
3. Susun grid 12 kolom dengan 3 pola section: hero asimetris, feature 2 kolom, pull quote penuh.
4. Terapkan `clamp()`, `text-wrap`, dan pengukuran baris; tambahkan metadata mono bila perlu.
5. Tambahkan satu gerakan halus (fade/rise) pada elemen yang masuk viewport; nonaktifkan untuk
   reduced motion.
6. Uji kecepatan: font display `swap`, subset WOFF2, gambar `aspect-ratio`, tidak ada layout shift.

## Contoh

```css
:root {
  --font-display: "Fraunces", Georgia, serif;
  --font-body: "Inter", system-ui, sans-serif;
  --step-display: clamp(2.75rem, 6vw + 1rem, 6rem);
  --step-h2: clamp(1.75rem, 2.5vw + .5rem, 2.75rem);
  --measure: 68ch;
}
h1 { font-family: var(--font-display); font-size: var(--step-display);
     line-height: 1.05; letter-spacing: -.02em; text-wrap: balance; }
.lede { font-size: clamp(1.125rem, 1vw + .75rem, 1.375rem); line-height: 1.5; max-width: 55ch; }
.body { font-family: var(--font-body); font-size: 1.0625rem; line-height: 1.65; max-width: var(--measure); }
.pullquote { font-family: var(--font-display); font-size: clamp(1.5rem, 2vw + 1rem, 2.25rem);
             max-width: 28ch; border-left: 2px solid currentColor; padding-left: 1.5rem; }
@media (prefers-reduced-motion: reduce) { .reveal { animation: none; opacity: 1; transform: none; } }
```

## Edge cases

- **Serif tipis di proyektor/HP**: naikkan bobot ke 500-600 atau ukuran minimum 20px untuk display.
- **Headline sangat panjang** (bahasa Indonesia): `text-wrap: balance` + batas 3 baris; jangan
  memaksa uppercase pada kalimat panjang.
- **Font variable gagal dimuat**: sediakan fallback metrik mirip (`Georgia` untuk serif) dan
  `font-display: swap`.
- **Gambar hero gelap/terang**: scrim gradient dengan kontras teks tetap >= 4.5:1; uji kedua kondisi.
- **Klien minta tren terbaru** (bento, grain, 3D): pilih satu, jangan menumpuk; arahkan ke skill
  terkait untuk dieksekusi.

## Guardrail

- Jangan memakai serif dekoratif untuk tombol, label form, atau tabel.
- Jangan mengorbankan LCP demi animasi masuk; animasi setelah konten terlihat.
- Jangan memakai 3+ font keluarga atau 6 ukuran display.
- Jangan klaim "modern" bila baris body > 80ch atau line-height < 1.4.

## Kriteria selesai

- [ ] Maks 2 keluarga font (+1 mono); display variable/fallback jelas.
- [ ] Skala fluid diuji 360-1440px; body 16-18px, 60-75ch.
- [ ] Grid asimetris konsisten; gutter >= 24px; teks tidak keluar kolom.
- [ ] Teks di atas gambar >= 4.5:1 pada kondisi terburuk.
- [ ] Reduced motion aman; tidak ada layout shift dari font/gambar.

## Sumber

Dibuka 21 Des 2026 (query: "contemporary editorial web design serif type",
"modern web design trends typography 2025", "editorial layout css variable fonts"):

- Best Fonts for Editorial (panduan pemilihan font editorial, x-height, pairing):
  https://fontblend.com/best-fonts-for/editorial (dialihkan ke https://fontblend.com/best-fonts-for/)
- 70+ CSS Magazine Layouts — CSS Grid areas, `shape-outside`, container query untuk INP:
  https://freefrontend.com/css-magazine-layouts/
