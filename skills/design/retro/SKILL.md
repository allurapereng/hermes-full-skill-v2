---
name: retro
description: 'Use when a 70s-90s palette and chunky type fit.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, retro, palette, 70s, 80s, 90s, typography]
triggers: ["retro palette", "gaya 70an 80an 90an", "warna retro", "desain throwback"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Retro — palet dekade, tipe gemuk, ground hangat

Retro meminjam warna dan bentuk dari 1970-90an: 70an earthy di krem, 80an Memphis/neon, 90an
grunge/pop. Yang membuatnya meyakinkan: 3-4 warna, ground off-white hangat, grain tipis, dan tipe
yang cocok era — bukan menumpuk semua decade sekaligus.

## When to use

- Kafe, bar, label musik, toko vinyl, event lokal, atau brand yang ingin terasa akrab.
- Brief minta "retro", "70s", "80s", "90s", "throwback", "vintage".
- Kampanye musiman yang butuh identitas visual khas daerah/waktu.

Bukan untuk: produk teknologi yang butuh kesan presisi (`clean`, `modern`); tekstur objek nyata
dan skeuomorphism berat (`vintage`); UI datar tanpa tekstur (`flat`).

## Aturan inti (ambang, bukan selera)

1. **Palet per era**: 70an — cream `#f3e6c8`, mustard `#e8a33d`, burnt orange `#c4622d`, rust `#7a3b1f`,
   avocado `#6b7a35`; 80an — Memphis primaries di off-white atau neon di nyaris hitam; 90an — olive,
   brick, denim atau primaries + hitam. Maks 3-4 warna + ground.
2. **Kontras**: cream di rust 6.9:1 (aman); cream di burnt orange 3.3:1 (hanya headline besar >= 24px);
   hitam di kuning 12-13:1; di neon night cyan 11.6:1, pink 5.5:1 (untuk heading, bukan body kecil).
3. **Ground**: off-white/krem hangat, bukan `#fff`; grain halus <= 4% opacity.
4. **Tipe**: display gemuk/rounded atau serif transitional; body tetap 16px+ dan sederhana. Maks 2
   keluarga; jangan memakai pixel font untuk paragraf.
5. **Bentuk**: sudut membulat besar (12-24px) atau garis keras era Memphis; satu bahasa per proyek.
   Bayangan offset keras boleh, blur tidak.
6. **Ornamen**: maks 1 motif (sunset stripe, grid, squiggle, halftone) diulang konsisten; jangan
   mencampur motif 70an dan 80an.
7. **Aksesibilitas**: teks >= 4.5:1 setelah grain; focus ring 2px solid; target >= 44px; tidak ada
   animasi kilat/blink.

## Langkah kerja

1. Pilih era dan 1 pernyataan visual (mis. "70an untuk kafe").
2. Ambil 3-4 hex dari palet era; tetapkan ground krem dan tinta gelap.
3. Uji setiap pasangan teks/latar; catat yang hanya boleh untuk headline besar.
4. Pilih 2 font: display era + body netral; tetapkan skala 3-4 langkah.
5. Tambahkan grain tipis dan 1 motif; pastikan tidak menutupi teks.
6. Uji 360px, kontras, reduced motion, dan cetak.

## Contoh

```css
:root {
  --cream:#f3e6c8; --mustard:#e8a33d; --burnt:#c4622d; --rust:#7a3b1f; --aubergine:#3d1f2b;
  --ink:#2a1a12; --display:"Cooper Black", "Arial Rounded MT Bold", Georgia, serif;
}
body { background:var(--cream); color:var(--ink); font: 1rem/1.6 "Arial", sans-serif; }
.hero {
  background: linear-gradient(180deg, var(--mustard) 0 18%, var(--burnt) 18% 36%,
              var(--rust) 36% 54%, var(--aubergine) 54% 100%); /* hard stripes 70s */
  color: var(--cream);
  padding: 4rem 1.5rem;
}
h1 { font-family: var(--display); font-size: clamp(2rem, 5vw + 1rem, 4rem); line-height: 1.02; }
.on-burnt { /* hanya headline besar: cream di burnt = 3.3:1 */
  color: #fff; font-size: clamp(1.75rem, 3vw, 2.75rem); font-weight: 700;
}
.grain::after { content:""; position:absolute; inset:0; pointer-events:none;
  background-image:url("paper-512.webp"); background-size:512px; mix-blend-mode:multiply; opacity:.04; }
```

## Edge cases

- **Teks kecil di burnt orange**: gagal 4.5:1; ganti ke rust atau cream, atau perbesar ke headline.
- **Neon pink untuk body**: 5.5:1 hanya aman di ukuran heading; body pakai cyan/cream.
- **Banyak era dalam satu situs**: kunci 1 era per halaman; jangan mencampur 70an dan 80an dalam
  satu viewport.
- **Grain di atas foto**: bisa terlihat kotor; terapkan hanya di section warna solid.
- **Font era tidak tersedia**: fallback serif tegas + tracking longgar; jangan memalsukan dengan
  stretch berlebihan.

## Guardrail

- Jangan memakai lebih dari 4 warna + ground; aksen tambahan hanya untuk status.
- Jangan memakai pola/grain pada opacity yang menurunkan kontras teks di bawah 4.5:1.
- Jangan menambahkan border, bayangan, dan motif 3 era sekaligus.
- Jangan memakai animasi blink/marquee; jika ada gerak, hormati reduced motion.

## Kriteria selesai

- [ ] 1 era, 3-4 warna + ground krem; motif tunggal konsisten.
- [ ] Semua teks lolos 4.5:1; pasangan 3.3:1 hanya untuk headline besar.
- [ ] Display <= 2 keluarga; body >= 16px proporsional.
- [ ] Grain <= 4%; focus ring 2px; target >= 44px.
- [ ] 360px rapi; tidak ada blink/marquee.

## Sumber

Dibuka 21 Des 2026 (query: "retro web design 70s 80s palette patterns",
"retro ui design system pixel grain", "retro website design typography guide"):

- Retro color palettes: 70s, 80s and 90s codes — hex 70an, rasio cream/rust 6.9:1, cream/burnt
  3.3:1, cyan 11.6:1, pink 5.5:1, hitam/kuning 12-13:1:
  https://gradiently.design/guide/retro-color-palettes
- What is Retro Web Design? — rentang 70-90an, ground hangat, grain, tombol berkedalaman:
  https://minick.studio/styles/retro
