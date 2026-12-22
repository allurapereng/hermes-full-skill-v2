---
name: gradient
description: 'Use when gradient needs to stay smooth and legible.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, gradient, css, banding, contrast, background]
triggers: ["gradient background", "gradasi warna", "gradient text", "hero gradient", "banding"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Gradient — transisi warna yang halus dan tetap terbaca

Gradient adalah transisi progresif antara dua warna atau lebih sepanjang garis lurus. Ia murah
dibuat dan mahal dibuat bagus: masalah klasiknya adalah **banding** (garis-garis karena 8-bit) dan
**kontras** (teks di tengah gradien yang berubah terang-gelap).

## When to use

- Latar hero, kartu, tombol, atau header yang butuh kedalaman tanpa gambar.
- Brief menyebut "gradient", "gradasi", "mesh-ish", "transisi warna".
- Perlu teks bergradient (judul) atau overlay di atas foto.
- Gradien halus di area lebar yang mulai menunjukkan band.

Bukan untuk: ilustrasi bertekstur yang butuh pola (`dithered`); warna datar tanpa kedalaman
(`flat`); latar fotorealistis; teks body panjang di atas area transisi.

## Aturan inti (ambang, bukan selera)

1. **Arah**: `to top` = 0deg, `to right` = 90deg, `to bottom` = 180deg, `to left` = 270deg; tulis
   arah yang terbaca (`to bottom`), bukan angka aneh.
2. **Berhenti**: 2–3 stop; stop antara boleh untuk mengatur titik tengah (`#333 50%`).
3. **Banding**: sumbernya 8 bit per kanal (256 level). Urutan obat: noise overlay → stop tambahan
   → lapisan transparan → gambar pre-dithered.
4. **Kontras di sepanjang gradien**: ukur di titik tercerah dan tergelap; teks normal ≥ 4.5:1,
   teks besar ≥ 3:1. Jangan mengukur di rata-rata.
5. **Teks bergradient**: `background-clip: text; color: transparent` (dengan `-webkit-` di Safari);
   sediakan `color` solid sebagai fallback; maks 2 stop dengan kontras ≥ 4.5:1 di semua titik.
6. **Performa**: gradien dicat sekali, tetapi animasi posisi/ukuran pada area besar memicu repaint;
   animasikan `opacity` atau pakai `transform` pada layer terpisah.
7. **Ekspor gambar**: hitung di float (Float32) lalu dither saat konversi ke byte; menambah stop
   pada gambar yang diekspor tetap dibulatkan ke 8 bit.

## Langkah kerja

1. Tentukan satu peran: latar, aksen, atau teks. Jangan kombinasikan ketiganya di elemen sama.
2. Pilih 2–3 stop netral/berdekatan; verifikasi arah dan titik tengah.
3. Periksa kontras teks di stop pertama, tengah, terakhir; beri scrim/overlay bila gagal.
4. Uji banding di layar lebar dan Firefox; tambahkan noise overlay atau stop antara bila perlu.
5. Untuk teks bergradient, tambah fallback `color` + `@supports (background-clip: text)`.
6. Uji 360px, zoom 200%, mode gelap, dan cetak (`@media print` → warna solid).
7. Catat nilai warna di token (`--grad-hero-from`, `--grad-hero-to`) agar mudah diubah.

## Contoh

```css
.hero {
  background: linear-gradient(180deg, #0f172a 0%, #1e293b 55%, #0b1220 100%);
  color: #e8ecf4; /* 13.6:1 di #0f172a */
}
.hero::after { /* noise halus untuk memecah banding, lihat skill dithered */
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 120 120' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.12'/%3E%3C/svg%3E");
}
.title { color: #f8fafc; }
@supports (background-clip: text) or (-webkit-background-clip: text) {
  .title {
    background: linear-gradient(90deg, #f8fafc, #93c5fd);
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
}
@media print { .hero, .title { background: none; color: #000; } }
```

## Edge cases

- **Teks di tengah gradien**: bagian transisi adalah titik kontras terburuk; pindahkan teks ke
  bagian yang rata atau beri scrim solid.
- **Gradient text di Safari**: butuh `-webkit-background-clip: text` dan `-webkit-text-fill-color:
  transparent`; fallback `color` harus tetap ada.
- **Band di near-black**: selisih gelap-ke-gelap hanya punya sedikit nilai 8-bit; noise lebih
  efektif daripada menambah stop.
- **Gradien di atas gambar**: gradient overlay + scrim; jangan mengandalkan alpha rendah.
- **Animasi gradient**: `background-position` besar memicu repaint; batasi area atau gunakan
  pseudo-element dengan `transform: translate`.
- **Print**: gradient boros tinta dan bisa bergaris; ganti warna solid.

## Guardrail

- Jangan memakai 4+ warna jenuh dalam satu gradien; mata kehilangan titik fokus.
- Jangan menaruh teks body di atas gradien yang melewati terang dan gelap.
- Jangan mengklaim kontras dari warna rata-rata; ukur dua ujung.
- Jangan memakai gradient text untuk paragraf atau tautan; hanya heading pendek.
- Jangan mengekspor gradien halus sebagai JPEG.

## Kriteria selesai

- [ ] 2–3 stop, arah tertulis jelas; nilai masuk token.
- [ ] Tidak ada band yang terlihat di Firefox dan layar lebar.
- [ ] Kontras teks ≥ 4.5:1 di titik terburuk; teks besar ≥ 3:1.
- [ ] Gradient text punya fallback solid dan `@supports`.
- [ ] Print memakai warna solid; zoom 200% tanpa potongan.
- [ ] Animasi gradien (bila ada) tidak memicu repaint area besar.

## Sumber

Dibuka 21 Des 2026. Query: "CSS gradient design best practices",
"gradient banding dithering fix", "gradient text accessibility contrast".

- MDN — `linear-gradient()`: sudut `to top` 0deg, `to right` 90deg, `to bottom` 180deg,
  `to left` 270deg; color stop dan interpolation hint;
  https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/gradient/linear-gradient
- hdcode.dev — memperbaiki banding ekspor dengan float (Float32Array) lalu dither saat konversi
  ke byte; menambah stop tidak menghilangkan pembulatan 8 bit;
  https://hdcode.dev/blog/fixing-gradient-banding
- Rogabot — aksesibilitas teks bergradient: 4.5:1 teks normal, 3:1 teks besar (≥18pt/14pt bold),
  audit multi-stop di titik terburuk; https://rogabot.com/articles/gradient-text-accessibility-background-contrast-rules
