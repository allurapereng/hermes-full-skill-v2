---
name: basic
description: 'Use when print-inspired layout for books and reports.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, basic, print, typography, editorial, css]
triggers: ["gaya cetak", "book layout", "print stylesheet", "editorial print", "laporan PDF"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Basic — bahasa visual cetak untuk buku dan laporan

Basic adalah disiplin tata letak cetak: margin, kolom, baseline grid, dan **measure** (panjang baris)
yang enak dibaca. Di web ia menjadi bahasa editorial yang tenang; di print ia menjadi `@page`.
Kekuatannya pada ritme baca panjang; risikonya saat grid majalah dipakai mentah di ponsel atau
stylesheet print dianggap sama dengan layar.

## When to use

- Buku, laporan, whitepaper, atau halaman editorial dengan teks panjang dan hierarki heading klasik.
- Brief menyebut "print-inspired", "seperti majalah/buku", "laporan PDF", "gaya editorial".
- Halaman harus dicetak atau diekspor ke PDF dan tetap rapi di A4/Letter.
- Satu kolom baca utama dengan gambar/tabel pendukung.

Bukan untuk: landing page promosi yang mengandalkan headline raksasa (`bold`); dashboard padat
(`clean`/`mono`); layout kartu bento (`bento`); tampilan eksperimental tanpa hierarki baca (`riso`,
`neobrutalism`).

## Aturan inti (ambang, bukan selera)

1. **Measure 66 CPL**: body `font-size: 18px`, `max-width: 42rem` ≈ 66 karakter per baris
   (rentang aman 45–75). Jangan baris selebar layar desktop.
2. **Baseline 28px**: body `18px/28px`; semua jarak vertikal dan ukuran heading kelipatan 4 atau 28
   agar blok teks duduk di grid.
3. **Grid**: 12 kolom, gutter 24px; teks 8 kolom, gambar/tabel boleh 12. Di ponsel: 1 kolom.
4. **Margin cetak**: `@page { size: A4; margin: 18mm 16mm; }`; margin 16–20mm, bukan 0.
5. **Page break**: `break-inside: avoid` untuk gambar, tabel, dan pull quote; `orphans: 2; widows: 2`
   untuk paragraf.
6. **Kontras**: body ≥ 4.5:1, teks besar ≥ 3:1. Jangan mengandalkan warna untuk membedakan arti.
7. **Font**: maksimum 2 keluarga (serif body + sans label); selalu tulis fallback stack.

## Langkah kerja

1. Tentukan format (A4/Letter, satu atau dua kolom) dan margin cetak 16–20mm.
2. Tetapkan skala tipe: body 18/28, `h2` 28/32, `h1 clamp(2.25rem, 4vw, 4rem)`.
3. Pasang kolom ukur: `max-width: 42rem` untuk body; gambar boleh keluar ke 12 kolom.
4. Susun grid 12 kolom + baseline; cek semua jarak kelipatan 4/28.
5. Tambah `@page` dan `@media print`: latar putih, nav/CTA disembunyikan, URL tautan ditampilkan,
   `break-inside` diatur.
6. Uji: print preview, zoom 200%, 360px, dan cetak hitam-putih untuk memeriksa kontras.

## Contoh

```css
:root {
  --measure: 42rem;      /* 66 CPL pada 18px */
  --leading: 28px;       /* baseline */
  --gutter: 24px;
  --ink: #1f2328;        /* di atas #fff: 15.9:1 */
  --muted: #4b5563;      /* di atas #fff: 7.5:1 */
}
.prose { max-width: var(--measure); font: 18px/var(--leading) Georgia, 'Times New Roman', serif; }
.prose h2 { font: 600 28px/32px system-ui, sans-serif; margin: 56px 0 12px; }
.prose img { break-inside: avoid; max-width: 100%; height: auto; }

@page { size: A4; margin: 18mm 16mm; }
@media print {
  nav, .cta, video { display: none !important; }
  body { background: #fff; color: #000; }
  a[href^="http"]::after { content: " (" attr(href) ")"; font-size: 10pt; word-break: break-all; }
  h2, h3 { break-after: avoid; }
  table, figure, blockquote { break-inside: avoid; }
}
```

## Edge cases

- **Tabel lebar** di cetak: kecilkan ke 9–10pt, matikan scroll horizontal, atau pecah per halaman;
  `break-inside: avoid` pada tabel besar justru mendorong seluruh tabel ke halaman kosong.
- **URL panjang** di print: `word-break: break-all` hanya di `@media print`, jangan di layar.
- **Garis tipis hilang** saat dicetak: naikkan ke ≥ 1px / 0.5pt dan cek di printer nyata.
- **Font gagal dimuat**: fallback harus punya metric mirip (Georgia untuk serif, system-ui untuk sans).
- **`marks` dan `bleed`** pada `@page` belum didukung browser (Can I use mencatat keduanya belum ada
  dukungan) — jangan menjanjikan crop mark dari HTML; ekspor lewat tool cetak.
- **Dua kolom di ponsel**: jatuh ke 1 kolom di bawah 48rem; jangan paksa `column-count` di layar sempit.

## Guardrail

- Jangan pakai grid majalah 4 kolom di layar 360px; teks menjadi 20 karakter per baris.
- Jangan menaruh body text di atas foto tanpa scrim; kontras harus diukur, bukan dikira.
- Jangan mengandalkan `@page` untuk hal yang tidak didukung (marks/bleed); sebut batasnya.
- Jangan mencampur 3 keluarga font dan 3 skala heading dalam satu dokumen.
- Jangan mengecilkan body di bawah 16px demi memuat lebih banyak teks.

## Kriteria selesai

- [ ] Measure body 45–75 CPL (target 66) di 1440px; tidak ada baris selebar layar.
- [ ] `@page` punya `size` dan margin 16–20mm; print preview rapi di A4.
- [ ] Tidak ada gambar/tabel terpotong; heading tidak menggantung di akhir halaman.
- [ ] `@media print` menyembunyikan navigasi dan menampilkan URL tautan.
- [ ] Kontras body ≥ 4.5:1, teks besar ≥ 3:1, lolos cek hitam-putih.
- [ ] Hanya 2 keluarga font, dengan fallback stack.

## Sumber

Dibuka 21 Des 2026. Query: "print-inspired web design books magazines typography",
"CSS paged media print stylesheet @page margins", "book layout typography measure 66 characters
baseline grid".

- Typography Handbook — body 18px/28px, measure `42rem` ≈ 66 CPL, baseline grid 28px:
  https://typographyhandbook.com/
- MDN — CSS paged media: `@page` mengatur margin, ukuran, orientasi, header/footer, page break;
  https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_paged_media
- Can I use — CSS Paged Media (`@page`): status WD, dukungan global 95.82%, `marks & bleed` belum
  didukung; https://caniuse.com/css-paged-media
