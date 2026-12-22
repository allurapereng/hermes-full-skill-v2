---
name: paper
description: 'Use when an interface should feel printed on paper.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, paper, texture, print, typography, baseline-grid]
triggers: ["paper texture", "tampilan cetak", "kertas bertekstur", "print-inspired web"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Paper — halaman yang terasa dicetak

Paper mengganti putih layar dengan ground hangat (96-98% lightness) dan tekstur serat sangat tipis,
lalu meminjam disiplin cetak: grid, margin, tipografi terukur. Tekstur harus berhenti sebelum ia
terbaca sebagai pola; kalau terlihat berulang, ia gagal.

## When to use

- Situs bacaan, literasi, arsip, alat tulis, kopi, atau brand yang ingin otoritas halaman cetak.
- Brief minta "paper", "newsprint", "kertas", "seperti majalah/buku".
- Konten panjang yang butuh ritme tenang dan ground tidak menyilaukan.

Bukan untuk: dashboard dengan banyak warna/state (`material`, `flat`); tampilan gelap neon
(`neon`); nostalgia era tertentu dengan badge dan objek (`vintage`, `retro`).

## Aturan inti (ambang, bukan selera)

1. **Ground**: off-white hangat (~96-98% lightness, sedikit kuning), bukan `#fff`; tinta sedikit
   hangat, bukan `#000` murni.
2. **Teks**: >= 4.5:1 setelah overlay; body 16-18px; line-height 1.55-1.65; lebar baris 60-75ch.
3. **Tile**: 512-1024px per sisi; tampilkan 1024px pada `background-size: 512px` untuk layar rapat;
   jangan memperbesar tile melebihi resolusi sumber.
4. **Berat**: target <= ~100 KiB per tekstur; WebP/AVIF. Referensi: PNG sumber 3584px = 3.2 MiB,
   WebP 1024px = ~52 KiB. Tekstur tidak boleh jadi aset terberat halaman.
5. **Blending**: `background-blend-mode: multiply` atau lapisan `mix-blend-mode: multiply` dengan
   opacity rendah; turunkan ke <= 3-4% bila dipakai di belakang teks.
6. **Seamless**: uji sambungan horizontal/vertikal (tile di-setengah offset) dan bandingkan tepi
   wrap; jangan resampling lalu langsung dipakai tanpa uji ulang.
7. **Grid**: margin konsisten (mis. 64-96px desktop, 20-24px mobile), skala moduler, heading serif
   tegas; garis/caption memakai 1px ink 40-60% opacity, bukan abu murni.

## Langkah kerja

1. Tentukan ground (`--paper`), tinta (`--ink`), aksen (`--accent`); hitung kontras pasangan utama.
2. Pilih/ buat tile seamless 512-1024px; ekspor WebP, cek berat dan sambungan.
3. Terapkan tekstur sebagai background pada `body` atau section, di bawah scrim tipis.
4. Susun grid editorial: margin tetap, kolom 8/12, heading serif, kicker/caption.
5. Pasang tekstur overlay hanya pada section dekoratif; matikan di belakang form/teks kecil.
6. Uji 360px, zoom 200%, cetak (`@media print`), dan kontras ulang setelah komposisi.

## Contoh

```css
:root {
  --paper:#f6f0e4; --ink:#1f1a14; --accent:#8c3b2a; --rule:rgba(31,26,20,.35);
  --measure: 66ch;
}
body {
  background-color: var(--paper);
  background-image: url("paper-1024.webp");
  background-size: 512px 512px;
  background-repeat: repeat;
  background-blend-mode: multiply;
  color: var(--ink);
  font: 1.0625rem/1.65 Georgia, "Times New Roman", serif;
}
.page { max-width: 72rem; margin: 0 auto; padding: 3.5rem clamp(1.25rem, 4vw, 4rem); }
.page p { max-width: var(--measure); }
.grain-overlay {
  position: fixed; inset: 0; pointer-events: none;
  background-image: url("paper-1024.webp");
  background-size: 512px 512px;
  mix-blend-mode: multiply; opacity: .03; /* <= 3-4% di belakang teks */
}
@media print { .grain-overlay { display: none; } body { background: #fff; color: #000; } }
```

## Edge cases

- **Retina**: tile 1024px ditampilkan 512px; kalau tidak, serat terlihat pecah.
- **Seam terlihat**: deduplikasi tepi (offset half-wrap) atau gunakan tile lebih besar; jangan
  menutupinya dengan blur.
- **Teks di atas tekstur**: turunkan opacity overlay atau hilangkan tekstur di blok form/tabel.
- **Dark mode**: ground gelap hangat `#16130f` + tekstur sebagai highlight (`screen`) sangat rendah;
  jangan pakai multiply.
- **Cetak**: matikan tekstur layar, pakai putih kertas; jangan mengandalkan warna ground untuk arti.

## Guardrail

- Jangan memakai tekstur sebagai pengganti hierarki; tipografi dan spasi tetap yang utama.
- Jangan menaruh grain di atas teks dengan `position: fixed` tanpa `pointer-events: none`.
- Jangan memakai gambar PNG 3 MB untuk "rasa kertas".
- Jangan menurunkan kontras teks demi efek vintage; itu tugas skill lain dan tetap dibatasi 4.5:1.

## Kriteria selesai

- [ ] Ground bukan `#fff`; teks >= 4.5:1 setelah blend.
- [ ] Tile 512-1024px, berat wajar, sambungan diuji di dua offset.
- [ ] Overlay <= 3-4% di belakang teks; pointer-events none bila fixed.
- [ ] Body 16-18px, 60-75ch; margin konsisten; cetak bersih.
- [ ] 360px dan zoom 200% tanpa scroll horizontal.

## Sumber

Dibuka 21 Des 2026 (query: "paper texture web design print inspired",
"editorial print design paper grain css overlay", "print design grid typography web translation"):

- Seamless Paper Textures for Web Design — tile 512-1024px, tampil separuh ukuran, 3.2 MiB PNG
  vs ~52 KiB WebP, uji seam: https://horizonx.so/blog/seamless-paper-textures-web-design
- Paper Surface (Design Library) — ground 96-98% lightness, grain di bawah ambang pola, multiply:
  https://design.abizvo.com/library/paper-surface
- Swiss Design Principles for Web Designers — grid, tipografi, white space:
  https://swissthemes.design/insights/swiss-design-for-web-designers
