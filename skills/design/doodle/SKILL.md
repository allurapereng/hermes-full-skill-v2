---
name: doodle
description: 'Use when a hand-drawn, sketchy UI must stay readable.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, doodle, illustration, svg, accessibility, hand-drawn]
triggers: ["doodle ui", "gaya sketsa tangan", "hand-drawn illustration", "ilustrasi coretan"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Doodle — coretan tangan yang tetap terbaca

Doodle memakai garis tidak sempurna, sudut membulat acak, dan ilustrasi tangan. Batasnya jelas:
keterbacaan, fokus keyboard, dan gerak tetap mengikuti aturan aksesibilitas; coretan hanya di
lapisan dekorasi dan heading, bukan di teks body.

## When to use

- Brand edukasi, anak, komunitas, kopi, atau produk yang hangat dan manusiawi.
- Butuh ilustrasi/ikon tangan dengan palet terbatas, bukan sistem UI korporat.
- Brief minta "seperti catatan di buku", "sketchy", "fun tapi bukan kartun 3D".

Bukan untuk: dashboard data padat (`clean`, `material`); brand mewah (`premium`); tampilan cetak
bertekstur kertas (`paper`) atau era tertentu (`retro`, `vintage`).

## Aturan inti (ambang, bukan selera)

1. **Garis**: 2-3px, ujung `round`, `stroke-linejoin: round`; wobble halus (SVG `feTurbulence` +
   `feDisplacementMap` skala 2-3) — bukan distorsi yang mengubah bentuk ikon.
2. **Sudut**: border-radius asimetris seperti `255px 15px 225px 15px / 15px 225px 15px 255px` untuk
   wadah; jangan dipakai pada input kecil (sulit dipindai).
3. **Teks**: body tetap sans/mono yang bersih >= 16px, line-height 1.5; font tangan hanya untuk
   display >= 28px dan maks 1-2 baris. Jangan pakai font sketsa untuk isi form atau tabel.
4. **Palet**: 1 ink + 1 aksen + 2 netral; maks 2 warna per ilustrasi; gaya outline (fill hanya bila
   perlu); lebar goresan konsisten — jangan tebal-tipis dalam satu garis.
5. **Aksesibilitas**: ilustrasi dekoratif `aria-hidden="true"` + `focusable="false"`; ilustrasi
   bermakna punya `<title>`/alt; bagian penting >= 3:1 (WCAG 1.4.11); animasi gambar muncul memakai
   `prefers-reduced-motion: reduce` dan menampilkan gambar selesai (WCAG 2.3.3, 2.2.2). Doodle tidak
   diletakkan di atas teks dan hanya mendampingi heading besar; di latar berwarna pakai hitam/putih.
6. **Fokus**: ring 2px solid, offset 2px — jangan diganti coretan; target sentuh >= 44px.
7. **Kepadatan**: maks 1 ilustrasi per section; ikon sistem memakai satu gaya goresan yang sama.

## Langkah kerja

1. Kumpulkan istilah/objek yang perlu digambar; pilih 3-5 yang benar-benar membantu, sisanya teks.
2. Tetapkan token: `--ink`, `--paper`, `--accent`, `--stroke: 2.5px`, radius sketsa.
3. Gambar SVG dengan viewBox rapi, `stroke="currentColor"`, `fill="none"`, tanpa filter di ikon kecil.
4. Terapkan wobble filter hanya pada pembungkus ilustrasi besar; uji performa (filter per piksel).
5. Pasang teks body bersih, lalu uji hierarki: heading, subjudul, isi, tombol.
6. Uji keyboard, reduced motion, dan 360px; cek ikon 24px masih dikenali.

## Contoh

```css
:root {
  --ink:#1f2937; --paper:#fffaf0; --accent:#e07a5f; --stroke:2.5px;
  --sketch-radius: 255px 15px 225px 15px / 15px 225px 15px 255px;
}
.card {
  background: var(--paper);
  border: var(--stroke) solid var(--ink);
  border-radius: var(--sketch-radius);
  padding: 1.25rem;
  box-shadow: 3px 3px 0 var(--ink); /* satu bayangan offset, bukan blur */
}
.btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) {
  .illustration * { animation: none !important; transition: none !important; }
}
```

```html
<svg viewBox="0 0 120 80" aria-hidden="true" focusable="false">
  <path d="M8 12h104v56H8z" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round"/>
</svg>
```

## Edge cases

- **Ikon 16-20px**: wobble dan goresan 2.5px menutup bentuk; pakai versi tanpa filter dan stroke 2px.
- **Teks di atas kertas bertekstur**: turunkan tekstur ke <= 3% atau hilangkan di belakang teks body.
- **Logo/ilustrasi dari klien**: jangan re-stroke; tempatkan apa adanya dan sesuaikan bobot garis UI.
- **Form panjang**: gunakan sudut sketsa hanya di wadah; field tetap persegi membulat agar label dan
  error mudah dipindai.
- **Animasi coretan (draw-on)**: sediakan versi final statis untuk reduced motion; jangan blank.

## Guardrail

- Jangan memakai font tangan untuk teks body, label form, atau pesan error.
- Jangan menumpuk tekstur + wobble + bayangan blur + 3 font sekaligus.
- Jangan menyembunyikan aksi utama di balik ilustrasi; tombol tetap jelas dan berlabel.
- Jangan mengandalkan `title` saja untuk nilai penting tanpa teks yang terlihat.

## Kriteria selesai

- [ ] Body >= 16px dengan font bersih; font tangan hanya display <= 2 baris.
- [ ] Ilustrasi dekoratif aria-hidden; ilustrasi bermakna punya teks alternatif.
- [ ] Focus ring 2px terlihat; target sentuh >= 44px; kontras teks >= 4.5:1.
- [ ] Reduced motion mematikan animasi tanpa menghilangkan konten.
- [ ] Maks 1 aksen, 2-3px stroke, 1 gaya ilustrasi; 360px tidak meluber.

## Sumber

Dibuka 21 Des 2026 (query: "hand drawn doodle ui design system", "sketchy wireframe smashing magazine",
"doodle illustration web design accessibility"):

- Accessible interactive illustrations: reduced motion, screen readers and WCAG — 1.1.1, 2.2.2,
  2.3.3, 1.4.11: https://liniqo.com/blog/accessible-interactive-illustrations
- Giffgaff Design — Doodles: maks 2 warna per doodle, outline, lebar goresan konsisten, tidak
  menutupi teks, hanya untuk ukuran display, hitam/putih di latar berwarna:
  https://giffgaff.design/design-fundamentals/doodles
- Smashing Magazine — The Messy Art of UX Sketching (nilai proses sketsa, bukan estetika akhir):
  https://smashingmagazine.com/2011/12/the-messy-art-of-ux-sketching
- doodle-ui — teks tetap HTML asli agar tajam dan aksesibel, chrome digambar rough.js:
  https://github.com/KanchanaSW/doodle-ui
