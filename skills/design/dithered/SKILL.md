---
name: dithered
description: 'Use when dithering kills gradient banding or adds texture.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, dithered, dithering, gradient, banding, texture, css]
triggers: ["dithering", "gradient banding", "tekstur grain", "bayer matrix", "retro 8-bit"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Dithered — butiran yang menyelamatkan gradien

Dithered adalah teknik memberi pola butir/pixel untuk menutupi keterbatasan warna. Di web ia punya
dua pekerjaan: **menghilangkan banding** pada gradien halus (layar hanya 8 bit per kanal, 256
level) dan **memberi tekstur** bergaya cetak/retro. Keduanya soal ilusi, bukan resolusi.

## When to use

- Gradien halus (hero, kartu gelap, latar lebar) menunjukkan garis-garis band.
- Brief menyebut "dithered", "grain", "noise", "8-bit", "Bayer", "tekstur retrogresif".
- Ingin tekstur cetak/risograph tanpa bitmap besar.
- Perlu gambar/ilustrasi dengan palet terbatas.

Bukan untuk: gradien yang harus bersih tanpa butir (`gradient`); foto produk yang butuh detail
halus; teks kecil (dither di bawah teks menurunkan keterbacaan); UI padat data.

## Aturan inti (ambang, bukan selera)

1. **Sumber banding**: sRGB 8 bit = 256 level per kanal; gradien halus memaksa browser melangkah
   antar integer. Dither menyebarkan langkah itu.
2. **Noise SVG**: `feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2"` +
   `feColorMatrix saturate 0` + `feFuncA slope="0.12"`; alpha 0.05–0.2.
3. **Letak**: noise di lapisan **pertama** shorthand `background`, gradien di bawahnya; tanpa
   `viewBox` SVG tidak punya ukuran.
4. **Urutan perbaikan**: noise overlay → tambah color stop → lapisan gradien transparan →
   gambar pre-dithered (PNG, bukan JPEG).
5. **Bayer**: matriks threshold 4×4 (17 pola untuk dua warna) atau 8×8; skala pixel 1:1 atau 2×,
   `image-rendering: pixelated` untuk bitmap.
6. **Kontras**: dither hanya dekoratif; teks tetap ≥ 4.5:1 dan diukur pada warna rata-rata.
7. **Gerak**: jangan menganimasikan noise tiap frame; jika perlu, animasikan `opacity` pelan atau
   pakai versi statis.

## Langkah kerja

1. Reproduksi banding di layar lebar dan di Firefox (paling sering menyisakan band).
2. Coba noise SVG dulu: tempel data URI di `background` paling atas; atur `slope` 0.08–0.16.
3. Jika masih terlihat, tambah 1–2 color stop antara (mis. 25% dan 50%) dengan warna interpolasi
   perseptual (OKLCH/LCH).
4. Untuk latar dekoratif yang harus identik di semua browser: ekspor PNG yang sudah di-dither.
5. Untuk tekstur: pilih pola Bayer 4×4/8×8, atur ukuran 2–4px, opacity 0.06–0.14.
6. Uji: retina 2×, zoom 200%, print, dan layar gelap; cari moiré dan pola herringbone.
7. Ukur kontras teks di atas area ber-noise; jangan biarkan noise menjadi satu-satunya pembeda.

## Contoh

```css
.hero {
  background:
    url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3CfeComponentTransfer%3E%3CfeFuncA type='linear' slope='0.12'/%3E%3C/feComponentTransfer%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"),
    linear-gradient(180deg, #1a1a2e, #16213e);
}
/* tekstur pixel: SVG/PNG 4×4 Bayer, tile 4px */
.pixel-texture { image-rendering: pixelated; background-size: 4px 4px; opacity: .9; }
```

## Edge cases

- **Noise di atas teks**: jangan; turunkan opacity atau pindahkan noise ke `::before` dengan
  `z-index: -1`.
- **Band masih ada di near-grayscale**: tidak cukup nilai 8-bit; noise adalah obat, bukan tambahan
  stop.
- **Moiré**: pola Bayer berskala pecahan saat zoom/transform; kunci lebar tile dan hindari
  `scale()` non-integer.
- **Safari**: `feTurbulence` di data URI bisa mahal saat resize; uji resize dan scroll.
- **Print**: dither layar tidak tercetak; ekspor gambar resolusi cetak 300dpi.
- **JPEG**: kompresi menghapus pola dither; simpan PNG/WebP lossless.

## Guardrail

- Jangan memakai dither untuk menutupi teks yang kontrasnya kurang.
- Jangan menaruh noise di seluruh halaman dengan opacity tinggi; kesan kotor dan boros cat.
- Jangan menumpuk noise SVG + pola Bayer + grain bitmap sekaligus.
- Jangan mengekspor gradien dekoratif sebagai JPEG.
- Jangan menganggap semua browser merender banding sama; uji Firefox secara khusus.

## Kriteria selesai

- [ ] Gradien halus tanpa garis band di Firefox dan layar lebar.
- [ ] Noise SVG memakai `viewBox`, `fractalNoise`, alpha 0.05–0.2, di lapisan teratas.
- [ ] Jika perlu, color stop tambahan dan lapisan transparan sudah dicoba berurutan.
- [ ] Tekstur Bayer 1:1/2×, `image-rendering: pixelated`, tanpa moiré di zoom 200%.
- [ ] Teks di atas area ber-noise tetap ≥ 4.5:1.
- [ ] Versi cetak/PNG tersedia untuk latar yang harus deterministik.

## Sumber

Dibuka 21 Des 2026. Query: "dithering web design CSS technique",
"ordered dithering Bayer matrix explained", "dithered gradient banding CSS".

- ThisDevTool — 4 perbaikan banding berurutan: noise SVG `feTurbulence` (baseFrequency 0.8,
  numOctaves 2, slope 0.12), color stop tambahan, gradien transparan berlapis, gambar pre-dithered;
  Safari paling halus, Firefox paling sering banding; https://thisdevtool.com/blog/fix-css-gradient-banding
- Wikipedia — Ordered dithering: threshold map 8×8, pola crosshatch khas Bayer; matriks 4×4 punya
  17 pola untuk dua warna; https://en.wikipedia.org/wiki/Ordered_dithering
- Martin Upitis — implementasi 8×8 Bayer matrix di GLSL (dasar implementasi shader/pola):
  https://devlog-martinsh.blogspot.com/2011/03/glsl-8x8-bayer-matrix-dithering.html
