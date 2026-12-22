---
name: claymorphism
description: 'Use when soft inflated clay UI with pastel surfaces.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, claymorphism, soft-ui, shadow, 3d, css]
triggers: ["claymorphism", "soft 3d", "kartu bantalan", "pastel shadow", "clay ui"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Claymorphism — permukaan bantalan yang mengembang

Claymorphism membuat elemen terlihat seperti clay yang mengembang di **atas** halaman: radius
besar, dua inset shadow (terang di atas, gelap di bawah), dan satu drop shadow berwarna. Istilah
ini dicetuskan Michal Malewicz (2021) sebagai perbaikan neumorphism: elemen punya warna pastel
sendiri, jadi kontras ke latar tidak hilang.

## When to use

- Landing page produk ramah, aplikasi anak/edukasi, onboarding, atau kartu fitur yang perlu terasa
  "squishy" dan taktil.
- Brief menyebut "claymorphism", "soft 3D", "bantalan", "pastel", "3D lembut".
- Permukaan terang dengan warna pastel; tombol dan kartu adalah elemen utama.
- Butuh 3D yang tetap ramah aksesibilitas dibanding neumorphism.

Bukan untuk: UI padat data atau profesional ketat (`corporate`, `clean`); permukaan gelap pekat
tanpa redesign shadow (`cosmic`); gaya datar tanpa bayangan (`flat`); konten teks panjang (`basic`).

## Aturan inti (ambang, bukan selera)

1. **Radius**: 20–40px (kartu 32px, tombol 24px). Radius kecil mematikan ilusi "molded".
2. **Tiga shadow**: `inset 0 -8px 16px` (gelap, y negatif), `inset 0 8px 16px` (terang, y positif),
   `0 35px 68px` (drop shadow ber-tint). Untuk tombol: outer 12/24px, inset 4/8px.
3. **Arah cahaya konsisten**: gelap dari bawah (y negatif), terang dari atas (y positif). Kalau
   tertukar, elemen terlihat penyok.
4. **Warna bayangan**: turunan hue latar yang lebih gelap/desaturasi, bukan hitam pekat; hitam
   pekat terlihat seperti kotoran di atas pastel.
5. **Kontras**: teks ≥ 4.5:1, ikon/border/fokus ≥ 3:1. Shadow tidak dihitung sebagai kontras.
6. **Animasi**: hanya `transform` dan `opacity`; press `translateY(2px) scale(0.98)`, 120ms.
   Jangan menganimasikan `box-shadow` ber-blur besar.
7. **State**: hover angkat 1–2px, active masuk 2px, disabled turunkan opacity ke 0.5 dan hilangkan
   drop shadow, `:focus-visible` ring 2px solid.

## Langkah kerja

1. Pilih warna latar terang ber-saturasi rendah (contoh `#f3e8ff`), turunkan/naikkan untuk dua inset.
2. Tulis stack tiga shadow; cek arah (inset gelap y negatif, inset terang y positif).
3. Beri radius 24–32px dan padding ≥ 20px; kartu yang tidak bisa diklik cukup drop shadow.
4. Tambah state hover/active/focus; press memakai transform, bukan perubahan shadow.
5. Uji di latar gelap: turunkan ulang kedua inset dari warna surface gelap; jangan invert token.
6. Ukur kontras teks dan ikon; uji 360px, zoom 200%, dan `prefers-reduced-motion`.
7. Cek performa: beberapa kartu dengan blur 68px — pastikan scroll tetap 60fps.

## Contoh

```css
.clay-card {
  background: #f3e8ff;
  border-radius: 32px;
  padding: 28px;
  color: #2b2140;
  box-shadow:
    0 35px 68px rgba(112, 100, 176, 0.30),
    inset 0 -8px 16px rgba(95, 70, 140, 0.22),
    inset 0 8px 16px rgba(255, 255, 255, 0.65);
}
.clay-button {
  background: #c4b5fd; border: 0; border-radius: 24px; padding: 14px 24px;
  box-shadow:
    0 12px 24px rgba(112, 100, 176, 0.28),
    inset 0 -4px 8px rgba(95, 70, 140, 0.25),
    inset 0 4px 8px rgba(255, 255, 255, 0.7);
  transition: transform 120ms ease;
}
.clay-button:active { transform: translateY(2px) scale(0.98); }
.clay-button:focus-visible { outline: 2px solid #4c1d95; outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .clay-button { transition: none; } }
```

## Edge cases

- **Latar gelap**: highlight inset putih terlihat seperti noda abu; hitung ulang kedua inset dari
  warna surface gelap, jangan membalik token terang.
- **Kartu bertumpuk**: inset pada kartu di dalam kartu menciptakan dua sumber cahaya; hanya kartu
  teratas yang memakai inset.
- **Blur besar di perangkat lemah**: animasi `box-shadow` memicu repaint; batasi jumlah kartu
  ber-blur 68px atau ganti ke blur lebih kecil di mobile.
- **Disabled**: jangan cuma menurunkan opacity; hilangkan bayangan dan tampilkan kursor `not-allowed`.
- **Teks di dalam tombol**: 4.5:1; tombol pastel muda dengan teks putih hampir selalu gagal.
- **Browser**: multi-shadow + radius didukung sejak lama (IE9+); tidak perlu prefix/`backdrop-filter`.

## Guardrail

- Jangan memakai shadow sebagai satu-satunya penanda state atau batas elemen.
- Jangan membuat semua elemen timbul; sisakan permukaan datar untuk hierarki.
- Jangan memakai radius < 12px; ilusi clay hilang dan terlihat seperti kartu biasa.
- Jangan menumpuk inset di atas inset tanpa reduce; hasilnya kotor dan berat.
- Jangan mengubah shadow saat hover/active; gunakan transform agar tidak repaint.

## Kriteria selesai

- [ ] Radius 20–40px; tiga shadow dengan arah konsisten (gelap y−, terang y+).
- [ ] Warna shadow diturunkan dari hue latar, bukan hitam murni.
- [ ] Press memakai `transform`; `prefers-reduced-motion` mematikan transisi.
- [ ] Kontras teks ≥ 4.5:1, ikon ≥ 3:1; lolos di latar terang dan gelap.
- [ ] `:focus-visible` terlihat 2px; disabled jelas tanpa mengandalkan opacity saja.
- [ ] Scroll 60fps pada 6+ kartu di ponsel mid-range.

## Sumber

Dibuka 21 Des 2026. Query: "claymorphism CSS box-shadow recipe tutorial",
"claymorphism accessibility contrast problems", "claymorphism vs neumorphism difference".

- Superdesign — resep tiga shadow: radius 20–40px, dua inset (terang atas, gelap bawah), drop shadow
  ber-tint; press `translateY(2px) scale(0.98)`; dukungan browser IE9+:
  https://superdesign.dev/styles/claymorphism
- The Plus Addons — claymorphism 2026: tiga shadow, isu Elementor, turunan dari neumorphism:
  https://theplusaddons.com/blog/claymorphism/
- LogRocket — sejarah dan prinsip claymorphism (permukaan dimodelkan, tombol tegas, warna kuat,
  tipografi minimal); https://blog.logrocket.com/ux-design/what-is-claymorphism-web-design/
