---
name: bento
description: 'Use when content needs a bento grid of uneven tiles.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, bento, grid, layout, responsive, css]
triggers: ["bento grid", "grid kartu beda ukuran", "dashboard tile", "feature grid"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Bento — grid kartu satu ide

Bento adalah grid dengan kolom tetap dan tile yang merentang beberapa sel: satu tile lead besar,
beberapa tile lebar/tinggi, sisanya kecil. Kekuatannya ada pada hierarki visual; risikonya ada pada
urutan baca, overflow, dan keruntuhan di layar ponsel.

## When to use

- Halaman fitur, dashboard, portofolio, atau ringkasan produk yang punya 4-8 poin dengan bobot berbeda.
- Brief menyebut "bento", "tiles", "kartu-kartu ala menu bento", atau "grid tidak simetris".
- Satu pesan utama jelas dan boleh menempati tile 2x2, sisanya pendukung.

Bukan untuk: grid produk yang semua item setara (`flat` atau `clean` dengan grid rata); halaman yang
isinya harus dibaca berurutan seperti artikel (`editorial`); layout yang hanya butuh kolom seragam
tanpa hierarki tile.

## Aturan inti (ambang, bukan selera)

1. **Track**: `grid-template-columns: repeat(N, minmax(0, 1fr))`; jangan `1fr` polos karena
   `minmax(auto,1fr)` tidak menyusut di bawah lebar min-content dan satu URL panjang merusak grid.
2. **Tile**: `min-width: 0` di setiap tile, `grid-auto-rows: minmax(10rem, auto)` supaya teks tidak
   tumpah saat font diperbesar.
3. **Mobile-first**: mulai 1 kolom. Semua `span` hanya boleh ada di dalam breakpoint yang kolomnya
   cukup; kalau tidak, browser membuat kolom implisit dan tile keluar layar.
4. **Urutan baca**: urutan DOM = urutan Tab = urutan visual. `grid-template-areas` boleh dipakai
   untuk merapikan, tapi jangan menukar posisi elemen fokus; lebih baik susun ulang DOM.
5. **Isi tile**: satu ide per tile, maks 1 label + 1 angka/klaim + 1 ikon atau 1 baris penjelasan
   (<= 2 baris). Tile besar 2x2 memuat aksi utama atau angka utama.
6. **Gap**: 12-16px (`0.75-1rem`); radius seragam; padding tile >= 20px; angka besar pakai
   `font-variant-numeric: tabular-nums`.
7. **Kontras**: teks >= 4.5:1, ikon/border >= 3:1; jangan mengandalkan warna tile untuk membedakan arti.

## Langkah kerja

1. Tulis 8-12 poin isi, lalu pilih 1 lead + 3-5 pendukung. Buang sisanya.
2. Tentukan kolom desktop (4 atau 6) dan gambar peta span di kertas; cek tiap baris terisi tanpa lubang.
3. Tulis DOM berurutan sesuai prioritas baca, beri `grid-area`/span hanya pada tile yang perlu.
4. Tambahkan breakpoint: 1 kolom (ponsel) -> 2 kolom (>=768px) -> 4/6 kolom (>=1024px); reset span di
   base. Untuk grid di dalam panel/sidebar, ganti media query dengan container query.
5. Isi tiap tile; batasi teks, uji dengan label panjang dan angka besar.
6. Uji keyboard Tab, zoom 200%, dan 360px; pastikan tidak ada scroll horizontal.

## Contoh

```css
.bento {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  grid-auto-rows: minmax(10rem, auto);
  gap: 1rem;
}
.tile { min-width: 0; }

@media (min-width: 64rem) {
  .bento { grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .tile--lead { grid-column: span 2; grid-row: span 2; }
  .tile--wide { grid-column: span 2; }
}
/* span hanya aktif saat kolom cukup; di ponsel semua tile = 1 kolom, tanpa kolom implisit */
```

```css
@container (min-width: 40rem) { /* panel sempit: ikut lebar kontainer, bukan viewport */
  .bento { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
```

## Edge cases

- **Tile tinggi meninggalkan lubang** di samping tile pendek: isi dengan `grid-auto-flow: dense`
  hanya bila urutan visual tidak penting; kalau urutan penting, ubah span, bukan dense.
- **Label panjang** (bahasa Indonesia sering > 1 baris): batasi 2 baris, `overflow-wrap: anywhere`
  pada angka/URL, jangan `white-space: nowrap`.
- **Tile berisi video/iframe**: beri rasio tetap (`aspect-ratio`) dan jangan biarkan iframe menentukan
  tinggi baris.
- **Angka berbeda panjang** di tile statistik: `tabular-nums` + ukuran minimum 28px agar tidak
  melompat saat data berubah.
- **Dashboard dengan 12+ tile**: pecah jadi 2 section atau pakai halaman lain; bento kehilangan
  hierarki bila semua tile ramai.

## Guardrail

- Jangan memakai bento untuk teks panjang; itu artikel, bukan grid kartu.
- Jangan membalik urutan DOM demi komposisi visual yang "seimbang".
- Jangan menaruh span desktop di base CSS; cek di 320px sebelum menyerahkan.
- Jangan menambah 3+ ukuran tile dan 2 gaya kartu sekaligus; satu bahasa visual per grid.

## Kriteria selesai

- [ ] 360px, 768px, 1280px: tanpa scroll horizontal, tanpa tile terpotong.
- [ ] Urutan Tab sama dengan urutan visual; semua tile bisa difokus dan punya label.
- [ ] Tidak ada lubang baris di desktop; tiap tile <= 2 baris teks.
- [ ] Span di-reset di base; `minmax(0,1fr)` + `min-width:0` terpasang.
- [ ] Kontras teks >= 4.5:1, ikon >= 3:1.

## Sumber

Dibuka 21 Des 2026 (query: "bento grid layout css tutorial", "bento box ui design system cards",
"bento grid accessibility responsive fallback"):

- Bento grid in CSS and Tailwind v4 — `minmax(0,1fr)`, `min-width:0`, span di dalam breakpoint,
  urutan baca: https://yasargulegul.com/blog/bento-grid-css-tailwind
- Bento Grids Break on Phones: 5 Fixes — aturan mobile-first 1/2/6 kolom, container query:
  https://dev.to/deliverui/bento-grids-break-on-phones-5-fixes-with-real-tailwind-css-code-1lok
