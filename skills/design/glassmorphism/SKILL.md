---
name: glassmorphism
description: 'Use when frosted glass depth is worth its a11y cost.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, glassmorphism, blur, accessibility, css]
triggers: ["glassmorphism", "frosted glass UI", "backdrop-filter", "kaca buram"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Glassmorphism — kaca buram dengan harga yang dihitung

Permukaan tembus pandang + blur latar memberi kedalaman. Harganya nyata: kontras teks turun,
keterbacaan pengguna low-vision/cognitive turun, dan `backdrop-filter` membebani GPU.
Pakai hanya bila latar memang mendukung dan selalu sediakan fallback solid.

## When to use

- Hero, overlay media, kartu di atas gradient/foto yang harus terasa "mengambang".
- Panel navigasi di atas konten bergerak (video, peta, gambar) dengan teks pendek.
- Brief meminta gaya Apple Liquid Glass / Windows Acrylic / "frosted".

Bukan untuk: badan artikel panjang atau tabel data, teks di atas gambar ramai tanpa scrim,
halaman yang harus jalan di perangkat rendah (blur berat), atau pengganti hierarki (`minimal`).

## Resep yang terbukti

```css
.glass {
  background: rgb(255 255 255 / .18);            /* 12-24% opacity, jangan 5% */
  -webkit-backdrop-filter: blur(16px) saturate(140%);
  backdrop-filter: blur(16px) saturate(140%);
  border: 1px solid rgb(255 255 255 / .35);      /* tepi cahaya 1px */
  box-shadow: 0 8px 32px rgb(0 0 0 / .18);
  border-radius: 16px;
}
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .glass { background: rgb(17 24 39 / .9); }     /* fallback solid, teks tetap terbaca */
}
@media (prefers-reduced-transparency: reduce) {
  .glass { background: rgb(17 24 39 / .92); backdrop-filter: none; }
}
```

- Blur 8-20px; >24px mahal dan jarang lebih baik. Saturate 120-160% agar warna latar tidak pudar.
- Teks di atas kaca gelap: putih; di atas kaca terang: `#111827`. Uji pada latar paling terang
  di belakang panel.
- Tambahkan scrim (lapisan gelap 30-50%) di bawah panel bila latar adalah foto ramai.

## Langkah kerja

1. Tentukan letak kaca: hanya 1-2 area per layar (nav, modal, kartu hero). Bukan semua kartu.
2. Siapkan latar yang layak: gradient halus atau foto dengan area tenang; kaca di atas putih
   polos tidak terlihat.
3. Terapkan resep; hitung kontras teks terhadap latar terburuk (piksel paling terang di belakang
   panel), bukan terhadap warna rata-rata.
4. Uji fallback: matikan `backdrop-filter` di DevTools dan cek teks masih terbaca.
5. Ukur performa: hindari `backdrop-filter` pada elemen besar yang bergerak/scroll; pakai pada
   panel statis. Cek di perangkat kelas bawah.
6. Aksesibilitas: `prefers-reduced-transparency`, fokus keyboard, dan jangan letakkan satu-satunya
   informasi penting di atas kaca tanpa border/solid backing.

## Edge cases

- **Teks kecil 12-14px di atas kaca** paling cepat gagal; perbesar ke 16px+ atau tambah scrim.
- **Safari** butuh `-webkit-backdrop-filter`; tanpa itu panel jadi transparan penuh.
- **Print**: backdrop-filter tidak dicetak; panel jadi kotak transparan — tambahkan fallback
  di `@media print`.
- **Kaca di atas video**: pastikan ada kontrol pause; blur tidak boleh jadi satu-satunya
  pembeda panel dari latar.
- **Kaca bersarang** (kaca di dalam kaca) menghilangkan kontras; ratakan satu level.

## Guardrail

- Jangan pakai glassmorphism untuk body text, form panjang, atau tabel.
- Jangan memakai opacity <12% untuk panel yang memuat teks.
- Jangan mengklaim "accessible" tanpa mengukur kontras pada latar terburuk.
- Jangan menambah blur animasi saat scroll (`will-change` + blur = jank di GPU lemah).

## Kriteria selesai

- [ ] Teks panel >= 4.5:1 pada latar terburuk (diukur, bukan dikira).
- [ ] Fallback solid berfungsi saat `backdrop-filter` tidak didukung dan saat reduced-transparency.
- [ ] Maks 2 area kaca per layar; blur <= 24px; tidak ada kaca bersarang.
- [ ] Keyboard focus terlihat; panel tidak menghalangi kontrol di belakangnya.

## Sumber

Dibuka 21 Des 2026 (query dork: "glassmorphism CSS backdrop-filter guide",
"glassmorphism accessibility contrast problems", "backdrop-filter performance blur GPU cost"):

- Nielsen Norman Group — Glassmorphism: Definition and Best Practices (aksesibilitas & overuse):
  https://www.nngroup.com/articles/glassmorphism/
- Axesslab — Glassmorphism Meets Accessibility (kontras, beban kognitif):
  https://axesslab.com/glassmorphism-meets-accessibility-can-frosted-glass-be-inclusive/
- Chrome for Developers — Animated blur (biaya GPU dari blur beranimasi):
  https://developer.chrome.com/blog/animated-blur
