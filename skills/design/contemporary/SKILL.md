---
name: contemporary
description: 'Use when current-era minimalism with subgrid and bento.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, contemporary, subgrid, container-query, layout, css]
triggers: ["contemporary", "grid modern", "subgrid", "container query", "layout terkini"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Contemporary — minimalisme era kini: grid dalam grid

Contemporary adalah bahasa visual saat ini: grid yang rapi, subgrid untuk menyelaraskan isi bersarang,
container query untuk komponen yang sadar wadahnya, ruang kosong lega, dan satu aksen warna.
Bento boleh dipakai sebagai pola, tapi kekuatan skill ini ada pada **layout yang tahan berubah**.

## When to use

- Situs produk/agensi/portofolio yang ingin terasa kini tanpa gaya retro atau eksperimen berat.
- Ada kartu bersarang yang isinya harus sejajar dengan grid induk (judul, harga, tombol).
- Komponen dipakai ulang di sidebar, modal, dan grid penuh dengan lebar berbeda.
- Brief menyebut "modern", "current", "grid", "subgrid", "container query", "minimalis".

Bukan untuk: gaya cetak bergaris klasik (`basic`); permukaan soft-3D (`claymorphism`); tampilan
dark sci-fi (`cosmic`); grid kartu dengan bobot tidak setara (`bento` sendiri).

## Aturan inti (ambang, bukan selera)

1. **Grid induk**: 12 kolom `repeat(12, minmax(0, 1fr))`, gutter 24px; konten utama 8 kolom.
2. **Subgrid**: anak yang perlu sejajar memakai `grid-column: 2 / span 6; display: grid;
   grid-template-columns: subgrid;` — track, ukuran, dan nama dibagi dengan grid induk.
3. **Container query**: komponen memakai `container-type: inline-size` (bukan `size` kecuali butuh
   kedua dimensi) dan `@container (width > 700px)`; jangan bergantung pada viewport untuk komponen
   yang bisa dipindah ke sidebar.
4. **Fallback**: bungkus subgrid/`@container` dengan `@supports`; tanpa subgrid, kartu kembali ke
   grid sendiri dan tetap rapi.
5. **Ruang**: section padding 64–128px desktop, 48px mobile; satu aksen warna di seluruh halaman.
6. **Tipe**: body 16–18px, `clamp()` untuk display; maksimum 2 keluarga; measure 45–75 CPL.
7. **Motion**: 150–300ms, `ease-out`; hanya `transform`/`opacity`; `prefers-reduced-motion` →
   tanpa animasi.

## Langkah kerja

1. Tulis 3–6 blok konten dengan hierarki jelas; tandai mana yang harus sejajar lintas kartu.
2. Buat grid induk 12 kolom dengan gutter; tetapkan konten 8 kolom dan gutter visual.
3. Untuk deretan kartu, pasang `subgrid` di sumbu baris agar heading/harga/tombol satu garis.
4. Buat komponen kartu sadar wadah: `container-type: inline-size` + `@container`.
5. Tambah `@supports not (grid-template-columns: subgrid)` untuk fallback.
6. Set tokens: warna (`--surface`, `--text`, `--accent`), radius 8–12px, spacing 4/8/16/24/32/48.
7. Uji 360/768/1280/1440px, zoom 200%, dan pindahkan kartu ke sidebar untuk menguji container query.

## Contoh

```css
.grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 24px;
}
.card-row { grid-column: 2 / span 8; display: grid; grid-template-columns: subgrid; }
.card { container-type: inline-size; min-width: 0; }
@container (width > 700px) {
  .card h2 { font-size: 1.75rem; }
}
@supports not (grid-template-columns: subgrid) {
  .card-row { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 48rem) {
  .card-row { grid-column: 1 / -1; grid-template-columns: minmax(0, 1fr); }
}
```

## Edge cases

- **Subgrid di browser lama**: dukungan Chrome/Edge 117, Firefox 71, Safari 16 (web.dev); di luar
  itu pakai fallback grid biasa, jangan biarkan kartu melebar penuh.
- **`container-type: size`**: membuat elemen punya height 0 bila tinggi tidak ditentukan; pakai
  `inline-size` untuk kartu yang tingginya mengikuti isi.
- **Container query vs media query**: komponen di sidebar selebar 320px tetap kena breakpoint
  `@container`, bukan `@media` viewport.
- **Baris kartu berbeda tinggi**: subgrid menyamakan track, tapi isi tetap bisa mendorong; batasi
  teks 2–3 baris dan gunakan `align-self: end` untuk tombol.
- **Zoom 200%**: grid 12 kolom menjadi sempit; turunkan ke 4 kolom atau 1 kolom di 48rem.
- **Bento di dalam grid**: jangan menambah span di base; span hanya di breakpoint yang cukup kolom.

## Guardrail

- Jangan memakai subgrid untuk semua hal; hanya untuk penyelarasan lintas kartu yang nyata.
- Jangan mengandalkan `@container` tanpa `container-type` di leluhur; query tidak akan pernah cocok.
- Jangan menaruh container query di dalam komponen yang juga memakai `position: absolute` tanpa
  lebar jelas.
- Jangan membuat 3 aksen warna dan 4 radius; contemporary justru soal disiplin.
- Jangan memakai motion dekoratif yang berjalan terus; itu bukan minimalisme.

## Kriteria selesai

- [ ] Grid 12 kolom + gutter 24px; konten utama 8 kolom, turun ke 1 kolom di 48rem.
- [ ] Baris kartu memakai subgrid; heading/harga/tombol sejajar di semua kartu.
- [ ] Komponen ber-`container-type: inline-size`; `@container` bekerja saat dipindah ke sidebar.
- [ ] `@supports` fallback ada dan tidak merusak layout.
- [ ] Hanya 1 aksen, radius konsisten, spacing kelipatan 4.
- [ ] 360px tanpa overflow; zoom 200% tanpa potongan; reduced-motion dihormati.

## Sumber

Dibuka 21 Des 2026. Query: "contemporary web design trends 2026",
"CSS subgrid tutorial nested grid", "container queries best practices".

- web.dev — CSS subgrid: track, template, dan nama dibagi dengan grid bersarang; dukungan browser
  Chrome 117, Edge 117, Firefox 71, Safari 16; https://web.dev/articles/css-subgrid
- Josh W. Comeau — contoh praktis subgrid untuk menyelaraskan konten bersarang:
  https://www.joshwcomeau.com/css/subgrid/
- MDN — container queries: `container-type: size | inline-size | normal`, `@container (width > 700px)`;
  https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries
