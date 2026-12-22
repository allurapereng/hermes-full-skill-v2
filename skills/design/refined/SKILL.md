---
name: refined
description: 'Use when serif type and hairlines must carry the page.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, refined, editorial, serif, minimal, typography]
triggers: ["editorial minimal", "serif elegan", "garis rambut", "halaman majalah"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Refined — ketenangan yang diukur, bukan dihias

Refined adalah halaman yang tampak mahal karena apa yang tidak ada: tanpa bayangan, tanpa kartu
membulat, tanpa gradien. Yang bekerja adalah ukuran kolom, skala tipe, tiga ketebalan garis, dan lima
nilai tinta. Serif elegan hanya menolong bila angka-angka itu benar.

## When to use

- Artikel, laporan, portofolio tulisan, atau halaman brand yang mengutamakan tipografi dan citra.
- Brief menyebut "editorial", "refined", "serif", "minimal luxury", "hairline", atau "seperti majalah".
- Ada teks panjang (300+ kata) dan gambar yang perlu bernapas; tim siap membatasi dekorasi.

Bukan untuk: landing page yang butuh urgensi dan banyak CTA (`levels`); dashboard data
  (`enterprise`, `matrix`); brand yang ceria dan ramai (`lingo`, `pulse`); konten yang butuh tabel
  lebar — pertimbangkan `basic` atau `professional`.

## Aturan inti (ambang, bukan selera)

1. **Measure 66ch** (rentang 45-75), bukan lebar viewport. Body 18-19px, line-height 1.55-1.6.
2. **Skala 1.333** (perempat sempurna) dengan baseline 4px; setiap ukuran harus ada di tangga, bukan
   angka acak. H1 clamp 2.5-4.5rem; H2 1.5-2rem.
3. **Tiga ketebalan garis saja**: 1px untuk pemisah daftar, 2px untuk jeda section, 4px untuk aksen di
   atas H2. Tidak ada berat keempat.
4. **Lima tinta**: paper `#FAFAF9`, ink `#1C1C1E`, muted `#6B6B70` (~5.1:1), hairline `#D6D3D1`,
   aksen biru `#3B82F6` <= 5% area. Violet hanya untuk hover/aksen sekunder.
5. **Dua keluarga font maksimal**: serif display (Playfair Display / Bodoni Moda) + sans teks atau
   serif teks yang sama pada 18-19px. Jangan tiga; jangan menebalkan serif di bawah 16px.
6. **Tanpa bayangan, tanpa radius besar, tanpa gradien latar**. Kartu diganti garis/ruang; tombol
   berupa tautan bergaris bawah atau bidang tinta datar.
7. **Gambar**: standar 66ch, wide 880px, full-bleed maksimal 2 per artikel; caption 13px muted,
   kredit dan alt wajib.
8. **Gerak**: satu kurva `cubic-bezier(.22, 1, .36, 1)` durasi 900ms untuk reveal; tanpa bounce; mati
   pada `prefers-reduced-motion`. Cukup satu jenis gerak di seluruh halaman.

## Langkah kerja

1. Tetapkan measure dan grid lebih dulu; tulis tanpa font pilihan sebelum memilih serif.
2. Pilih serif display + teks, tulis fallback stack (Didot → Bodoni Moda → Georgia; Playfair → Georgia).
3. Pasang skala 1.333 dan baseline 4px; batasi heading ke ukuran di tangga.
4. Buat token 5 tinta + 3 garis; hapus semua shadow/radius/gradient dari komponen.
5. Atur blok gambar: lebar, caption, dan posisi wide/full-bleed.
6. Tambahkan tautan dengan garis bawah (bukan warna saja), focus ring 2px offset 3px.
7. Uji 320px, 66ch vs 45ch, zoom 200%, kontras muted, dan `font-optical-sizing` pada serif.

## Contoh

```css
:root {
  --paper: #fafaf9;
  --ink: #1c1c1e;
  --muted: #6b6b70;
  --hair: #d6d3d1;
  --accent: #3b82f6;
  --serif: "Playfair Display", Georgia, serif;
  --sans: "Inter", "Helvetica Neue", Arial, sans-serif;
  --step: 1.333;
}
body { background: var(--paper); color: var(--ink); font: 400 19px/1.6 var(--serif); }
.prose { max-width: 66ch; margin-inline: auto; }
.prose p { margin-block: 0 1.5rem; }
.prose h2 { font-size: 2rem; line-height: 1.15; margin-block: 3rem 1rem;
            border-top: 4px solid var(--accent); padding-top: 1rem; }
.prose hr { border: 0; border-top: 1px solid var(--hair); }
.prose figure.wide { width: min(880px, 100vw); margin-inline: calc(50% - min(440px, 50vw)); }
figcaption { font: 400 13px/1.5 var(--sans); color: var(--muted); }
a { color: var(--ink); text-decoration-thickness: 1px; text-underline-offset: .18em; }
a:hover { color: var(--accent); }
:focus-visible { outline: 2px solid var(--ink); outline-offset: 3px; }
```

## Edge cases

- **Didone di ukuran kecil**: hairline hilang di bawah 18px; pakai Bodoni Moda dengan `opsz` otomatis
  atau ganti ke serif teks yang lebih kokoh.
- **Playfair di Windows**: fallback Georgia lebih lebar; uji measure 66ch dengan font fallback.
- **Judul panjang**: serif display dengan leading ketat bisa bertabrakan; `text-wrap: balance` dan
  line-height minimal 1.05.
- **Teks rata kanan-kiri**: menimbulkan sungai spasi; pakai rata kiri (ragged right).
- **Muted terlalu muda**: `#6B6B70` di atas `#FAFAF9` ~5.1:1; jangan diturunkan tanpa hitung ulang.
- **Gambar gelap**: caption di atas gambar butuh plat/ scrim; jangan menaruh muted langsung di foto.
- **Full-bleed di mobile**: `100vw` menyebabkan scroll horizontal karena scrollbar; pakai `width: 100%`
  pada wrapper dan `overflow-x: clip` di body.

## Guardrail

- Jangan menambah bayangan, radius besar, kartu kaca, atau gradien; itu membatalkan seluruh sistem.
- Jangan memakai lebih dari tiga ketebalan garis atau lima nilai tinta.
- Jangan memakai warna sebagai satu-satunya penanda tautan; garis bawah tetap ada.
- Jangan memusatkan teks panjang; rata kiri untuk body.
- Jangan menaruh lebih dari dua gambar full-bleed per artikel; kemewahan adalah ruang, bukan tumpukan.

## Kriteria selesai

- [ ] Measure body 45-75ch (target 66ch); line-height 1.55-1.6.
- [ ] Hanya 2 keluarga font; hanya 3 ketebalan garis; hanya 5 tinta.
- [ ] Tidak ada box-shadow, radius > 4px, atau gradien latar.
- [ ] Tautan bergaris bawah dan punya focus ring; kontras muted >= 4.5:1.
- [ ] Gambar wide/full-bleed sesuai batas; caption 13px dengan kredit.
- [ ] 320px tanpa scroll horizontal; zoom 200% tidak memotong teks.
- [ ] `prefers-reduced-motion` mematikan reveal; hanya satu jenis gerak.

## Sumber

Dibuka 21 Des 2026 (query: "refined minimal design serif typography elegant", "editorial serif web design hairline rules", "minimal luxury website typography scale"):

- Editorial web design, measured and copyable — measure 66ch (45-75), baseline 4px, skala 1.333, tiga
  ketebalan garis 1/2/4px, lima nilai tinta, tanpa bayangan:
  https://thanor.ai/blog/editorial-web-design
- Luxury website design, as a specification — pasangan Didone + grotesque, skala 1.414, bobot ringan,
  tracking lebar, satu kurva 900ms, dan `opsz` 6-96 pada Bodoni Moda:
  https://thanor.ai/blog/luxury-website-design
- Quiet Luxury — DESIGN.md template — referensi palet dan whitespace untuk membandingkan kepadatan:
  https://brandmint.ai/design-md/quiet-luxury
