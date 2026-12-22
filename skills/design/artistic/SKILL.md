---
name: artistic
description: 'Use when expressive art direction breaks a strict grid.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, artistic, art-direction, expressive, typography, css]
triggers: ["art direction", "expressive design", "editorial art", "typography scale", "grid break"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Artistic — art direction yang berani setelah grid ditetapkan

Gaya artistik bukan kekacauan: ia grid yang kuat lalu dilanggar dengan sengaja di satu atau dua
titik. Tanpa grid, pelanggaran tidak berarti apa-apa; tanpa pelanggaran, halaman menjadi kaku.
Kuncinya arah seni per breakpoint, bukan sekadar memperbesar semuanya.

## When to use

- Portofolio, situs pameran, kampanye, atau halaman sampul yang butuh karakter visual kuat.
- Brief menyebut "art direction", "editorial", "ekspresif", "seperti majalah", atau "berani".
- Ada gambar/ilustrasi utama yang bisa dipotong ulang dan tipografi yang boleh menjadi elemen gambar.
- Satu halaman hanya perlu menyampaikan satu gagasan besar, bukan alur kerja panjang.

Bukan untuk: aplikasi kerja padat data (`ant`, `enterprise`); halaman produk yang butuh konsistensi
ketat (`corporate`, `friendly`); tipografi cetak panjang yang tenang (`basic`).

## Aturan inti (ambang, bukan selera)

1. **Grid dulu, baru langgar**: tetapkan grid 12 kolom dengan gutter dan margin eksplisit; maksimal
   **1–2 elemen per layar** boleh keluar grid (badge, stiker, gambar overlap, teks negatif margin).
2. **Skala tipe dramatis**: rasio moduler ≥ 1.333 dari body ke display; misal body 17px →
   display `clamp(2.5rem, 6vw, 5rem)`. Jangan memakai 4 ukuran yang berdekatan.
3. **Art direction per breakpoint**, bukan hanya mengecil: di ponsel ganti crop gambar, ubah
   `object-position`, dan turunkan display ke 2 baris maksimum; gunakan `@media` untuk mengubah
   ukuran huruf sesuai jarak baca, bukan menghitung satu skala linear.
4. **Arah artistik Material 3 Expressive**: desain ekspresif disukai hingga **87%** pada usia 18–24
   dan tetap dinilai tinggi lintas usia — tetapi riset Google tetap mensyaratkan standar aksesibilitas
   (kontras, pembaca layar, navigasi), bahkan melampauinya untuk target sentuh.
5. **Kontras tidak ikut ekspresif**: body ≥ 4.5:1, display ≥ 3:1; jangan menaruh teks di atas foto
   tanpa scrim/overlay yang diukur.
6. **Satu gerakan khas**: satu animasi/tipografi bergerak per halaman; hormati
   `prefers-reduced-motion` dan sediakan versi statis.
7. **Satu keluarga tipe dengan banyak gaya/optical size** lebih baik daripada tiga keluarga acak;
   maksimum 2 keluarga + 1 aksen tulis tangan untuk anotasi.

## Langkah kerja

1. Tulis satu kalimat arah seni: "apa yang harus terasa" dan "apa yang tidak boleh muncul".
2. Tetapkan grid, margin, dan 2–3 token warna; definsikan titik pelanggaran grid.
3. Pilih pasangan tipe (display + body), tetapkan skala ≥ 1.333 dan ukuran sesuai jarak baca.
4. Rancang hero: satu elemen dominan (gambar, huruf raksasa, atau bidang warna), sisanya pendukung.
5. Tentukan art direction tiap breakpoint: crop, urutan, ukuran, dan elemen yang disembunyikan.
6. Uji di 360px, 768px, 1440px; cek kontras, fokus, dan tidak ada teks terpotong.

## Contoh

```css
:root {
  --ink: #14110f;          /* di atas #f4efe6: 16.4:1 */
  --paper: #f4efe6;
  --accent: #e4572e;       /* blok/bidang, bukan teks kecil */
  --display: "Fraunces", Georgia, serif;   /* optical size + soft */
  --body: "Inter", system-ui, sans-serif;
}
.hero {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 24px;
  padding: clamp(48px, 8vw, 120px) clamp(20px, 5vw, 64px);
}
.hero h1 {
  grid-column: 1 / span 9;
  font-family: var(--display);
  font-size: clamp(2.75rem, 7vw, 5.5rem);
  font-variation-settings: "opsz" 144;
  line-height: 0.95;
  letter-spacing: -0.02em;
  margin-left: -0.06em;          /* satu pelanggaran grid: huruf menggantung */
}
.hero figure {
  grid-column: 6 / -1;           /* overlap ke kolom teks = pelanggaran kedua */
  aspect-ratio: 4 / 5;
  margin-top: -12%;
}
.hero figure img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 30%; }

@media (max-width: 640px) {
  .hero h1 { grid-column: 1 / -1; font-size: clamp(2.25rem, 12vw, 3rem); }
  .hero figure { grid-column: 1 / -1; margin-top: 0; aspect-ratio: 3 / 2; }
  .hero figure img { object-position: 50% 50%; }
}
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; transition: none !important; }
}
```

## Edge cases

- **Display panjang di 360px**: pecah dengan `text-wrap: balance` dan batasi `max-width: 12ch`;
  jangan memakai `overflow: hidden` yang memotong huruf.
- **Gambar di belakang teks**: butuh overlay `linear-gradient` atau `background-blend-mode`; ukur
  ulang kontras di titik paling terang, bukan di rata-rata.
- **Font variabel belum termuat**: tentukan fallback dengan metrik dekat (Georgia untuk serif) dan
  `font-size-adjust` bila tersedia; hindari layout shift.
- **Teks melengkung/rotasi**: hanya untuk headline; teks body dan kontrol jangan diputar.
- **Overlap di layar sempit**: batalkan overlap di bawah 640px; tumpukan vertikal lebih aman.
- **Safari dan `aspect-ratio` dalam grid**: uji; bila tinggi kolaps, beri `min-height` eksplisit.

## Guardrail

- Jangan melanggar grid di lebih dari 2 elemen per layar; sisanya harus duduk rapi.
- Jangan memakai teks oranye/aksen di atas kertas terang untuk body; kontrasnya dihitung dulu.
- Jangan memakai foto stok generik untuk menggantikan arah seni; satu gambar kuat lebih baik.
- Jangan mengandalkan animasi besar tanpa `prefers-reduced-motion`.
- Jangan mencampur lebih dari 2 keluarga font (+1 aksen tulisan tangan).
- Jangan menjadikan keterbacaan korban: body minimal 16px, lebar baris 45–75 karakter.

## Kriteria selesai

- [ ] Grid 12 kolom terdefinisi dan hanya 1–2 elemen yang keluar grid per layar.
- [ ] Rasio skala tipe ≥ 1.333; display memakai `clamp()`.
- [ ] Art direction berbeda di ponsel (crop/urutan), bukan hanya font mengecil.
- [ ] Kontras body ≥ 4.5:1, display ≥ 3:1 di semua latar.
- [ ] Satu gerakan khas; ada versi `prefers-reduced-motion`.
- [ ] Tidak ada teks body yang diputar atau terpotong di 360px.

## Sumber

Dibuka 21 Des 2026. Query: "artistic web design expressive art direction high contrast";
"\"art direction\" website design expressive typography case study"; "expressive graphic design grid
breaking rules portfolio".

- Google Design — Expressive Design: riset UX Material 3 Expressive (preferensi hingga 87% pada
  18–24 tahun; standar aksesibilitas tetap diwajibkan, target sentuh dan kontras melampaui standar):
  https://design.google/library/expressive-material-design-google-research
- Smashing Magazine — Benton Modern: art-directed responsive web typography (optical size, ukuran
  berbeda menurut jarak baca via `@media`, beberapa gaya/optical size):
  https://www.smashingmagazine.com/2015/05/benton-modern-typography-case-study/
- Creative Bloq — How to break the rules of the website grid (grid adalah alat UX; tetapkan grid kuat
  dulu, baru pecah dengan badge/stiker/overlap): https://www.creativebloq.com/design/how-break-rules-website-grid-6146698
