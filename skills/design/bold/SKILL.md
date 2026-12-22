---
name: bold
description: 'Use when oversized type must dominate the page.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, bold, typography, headline, display, css]
triggers: ["headline raksasa", "bold typography", "oversized type", "hero tipografi", "big type"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Bold — tipografi besar sebagai gambar utama

Bold adalah gaya di mana **huruf menjadi gambar**: satu headline raksasa mendominasi layar, bobot
berat, dan sisanya diam. Ia bekerja karena kontras skala dan hierarki yang tegas; ia gagal saat
semua elemen ikut membesar, atau saat tipe besar dipakai untuk teks yang harus dibaca lama.

## When to use

- Hero, poster digital, halaman kampanye, atau cover yang pesannya cukup satu kalimat.
- Brief menyebut "bold", "oversized type", "headline raksasa", "tipografi sebagai visual".
- Brand punya satu kalimat kuat; CTA dan isi jelas keduanya kecil.
- Butuh dampak visual cepat pada layar lebar (desktop 1280px+).

Bukan untuk: artikel panjang atau dokumentasi (`basic`, `editorial`); dashboard data padat (`clean`,
`mono`); halaman di mana semua blok setara prioritasnya (`bento` justru diminta bila perlu hierarki
kartu).

## Aturan inti (ambang, bukan selera)

1. **Skala**: headline ≥ 2.5× ukuran body; acuan industri oversized: heading 30+pt (~40px), body
   18+pt (~24px), nav/CTA 14+pt (~18.7px), banner 50+pt (~66px).
2. **Jumlah kata**: headline maksimum 8–10 kata; kalau lebih, pecah menjadi headline + deck.
3. **Fluid**: `font-size: clamp(2.5rem, 7vw, 7rem)`, `line-height: 0.95–1.05`,
   `letter-spacing: -0.02em` sampai `-0.04em` untuk weight 800–900.
4. **Rata**: `text-wrap: balance` untuk 2–4 baris; jangan paksa lebar 100% sampai baris cuma
   2 kata.
5. **Kontras**: teks besar (≥ 18pt / 24px, atau 14pt / 18.66px bold) wajib ≥ 3:1; di bawah itu
   ≥ 4.5:1. Latar gradient/foto harus diukur di titik terburuk.
6. **Ponsel**: minimum headline 2.25rem di 360px; kata panjang dipecah `overflow-wrap: anywhere`,
   jangan `white-space: nowrap`.
7. **Satu bintang**: hanya satu elemen boleh memakai skala terbesar; subhead maksimum 0.4× headline.

## Langkah kerja

1. Tulis pesan dalam satu kalimat, lalu potong menjadi ≤ 10 kata.
2. Pilih 2 keluarga maksimum: display berat (700–900) + body netral (400–500).
3. Set `clamp()` untuk headline, dan skala body tetap 16–18px; cek rasio headline/body ≥ 2.5×.
4. Atur tracking negatif dan line-height ketat; periksa descender (g, y, p) tidak terpotong.
5. Tambah `text-wrap: balance`; uji 360/768/1440px dan teks 200% zoom.
6. Ukur kontras latar; beri scrim bila headline di atas foto.
7. Sisakan ruang kosong ≥ 1× tinggi baris headline di sekeliling elemen terbesar.

## Contoh

```css
.hero { padding: clamp(2rem, 6vw, 6rem) 1rem; background: #0b0d12; color: #e8ecf4; }
.hero h1 {
  margin: 0;
  font: 900 clamp(2.5rem, 7vw, 7rem)/0.98 'Archivo', system-ui, sans-serif;
  letter-spacing: -0.03em;
  text-wrap: balance;
  max-width: 18ch;
}
.hero p { max-width: 34ch; font: 400 1.125rem/1.6 system-ui, sans-serif; color: #c7cedb; }
@media (max-width: 480px) { .hero h1 { font-size: 2.25rem; letter-spacing: -0.02em; } }
```

## Edge cases

- **Font 900 tidak tersedia**: variable font bisa tidak punya sumbu `wght` sampai 900; cek
  `font-weight` yang benar-benar ada, jangan biarkan browser mensintesis bold (hasilnya kabur).
- **Kata panjang** (URL, nama produk): `overflow-wrap: anywhere`; cek 360px.
- **Headline 2 baris di desktop jadi 5 baris di ponsel**: naikkan `clamp` minimum atau turunkan
  jumlah kata, jangan mengecilkan body.
- **Teks di atas foto**: rata-rata foto tidak cukup; ukur area paling terang di bawah huruf.
- **Animasi masuk**: jangan menggeser elemen 100vw; `prefers-reduced-motion: reduce` → tampilkan
  tanpa transisi.
- **Zoom 200%**: headline `clamp()` tetap membesar; pastikan tidak ada overflow horizontal.

## Guardrail

- Jangan memakai weight 900 untuk body atau teks < 24px; stroke menutup counter huruf.
- Jangan membuat dua headline sama besar; hierarki hilang dan mata tidak tahu harus mulai di mana.
- Jangan memakai ALL CAPS untuk kalimat lebih dari 4 kata; aksara kapital kehilangan bentuk kata.
- Jangan menumpuk teks di atas gambar ramai tanpa scrim; 3:1 bukan target yang bisa ditebak.
- Jangan mengisi layar penuh dengan satu kata tanpa CTA yang terlihat.

## Kriteria selesai

- [ ] Satu headline dominan; rasio headline/body ≥ 2.5×; ≤ 10 kata.
- [ ] 360px, 768px, 1440px: tidak ada overflow horizontal, tidak ada kata terpotong.
- [ ] Line-height 0.95–1.05, tracking negatif, descender aman.
- [ ] Kontras headline ≥ 3:1 (besar) dan body ≥ 4.5:1; diukur di titik terburuk latar.
- [ ] `text-wrap: balance` aktif; baris terakhir tidak menggantung satu kata.
- [ ] `prefers-reduced-motion` menghapus animasi masuk.

## Sumber

Dibuka 21 Des 2026. Query: "bold typography web design oversized headlines",
"CSS clamp fluid display heading typography", "WCAG large text contrast ratio 3:1".

- InternetDevels — panduan oversized lettering: header 30+ pt, body 18+ pt, nav/CTA 14+ pt,
  banner 50+ pt atau > 85 pt; https://internetdevels.com/blog/bold-typography-web-design-trend
- W3C WCAG 2.2 SC 1.4.3 — teks besar = 18pt atau 14pt bold, kontras minimum 3:1 (normal 4.5:1);
  https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- regards.design — galeri "bold typography": headline oversized dengan berat dan letterform
  memenuhi layar; https://www.regards.design/websites/bold-typography
