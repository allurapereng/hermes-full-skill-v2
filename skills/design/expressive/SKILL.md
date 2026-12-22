---
name: expressive
description: 'Use when colorful, animated type carries the personality.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, expressive, variable-font, color, motion, typography]
triggers: ["expressive", "playful typography", "warna berani", "variable font", "brand ceria"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Expressive — warna dan huruf yang punya kepribadian

Expressive adalah gaya yang berani: warna pekat, bentuk bulat/aneh, dan tipografi yang bergerak.
Kekuatannya pada karakter; risikonya pada jumlah kontrol. Skill ini memakai **variable font** sebagai
alat utama — satu file memuat banyak bobot, dan `font-variation-settings` bisa dianimasikan.

## When to use

- Brand kreatif, acara, aplikasi anak muda, atau kampanye yang perlu terasa hidup.
- Brief menyebut "expressive", "playful", "berani", "colorful", "variable font".
- Hero/heading boleh bergerak: bobot, lebar, atau tracking berubah mengikuti hover/scroll.
- Palet kuat dengan 1 warna dominan dan 1–2 aksen.

Bukan untuk: UI keuangan/kesehatan yang butuh tenang (`corporate`, `clean`); teks panjang (`basic`);
tema gelap sci-fi (`cosmic`); permukaan pastel lembut (`claymorphism`).

## Aturan inti (ambang, bukan selera)

1. **Satu variable font**: pakai 1–2 sumbu (`wght`, `wdth`), bukan 5; fallback `font-weight` untuk
   browser tanpa dukungan.
2. **Animasi**: `font-variation-settings` adalah properti yang dapat dianimasikan; `@keyframes`
   bisa menarget `"wght" 400 → 800`; transisi 200–400ms.
3. **Scroll-driven**: `animation-timeline` + `view-timeline-name` memungkinkan perubahan bobot
   mengikuti scroll; bungkus `@supports (animation-timeline: view())`.
4. **Kontras**: teks ≥ 4.5:1, besar ≥ 3:1; periksa warna **di setiap sumbu animasi** dan di latar
   terang/gelap.
5. **Palet**: 1 dominan + maks 2 aksen + netral; jangan 4 warna jenuh bersaing.
6. **Gerak**: `prefers-reduced-motion: reduce` → bobot diam, tanpa transisi/scroll animation;
   kilat ≤ 3 kali/detik (WCAG 2.3.1).
7. **Ukuran**: heading `clamp(2.5rem, 6vw, 6rem)`; body tetap 16–18px dan tidak ikut beranimasi.

## Langkah kerja

1. Pilih variable font yang punya sumbu `wght` (dan `wdth` bila perlu); cek file mendukung rentang.
2. Tetapkan palet: 1 warna dominan, 1 aksen kontras, 1 netral; ukur kontras teks di tiap pasangan.
3. Buat skala tipe ekspresif: heading clamp, body 16–18px, label uppercase kecil.
4. Tambah gerak mikro: hover mengubah `wght` 500→800 dalam 250ms; jangan gerakkan semua heading.
5. Jika memakai scroll-driven, bungkus `@supports`, dan siapkan fallback statis.
6. Tambah `prefers-reduced-motion: reduce` untuk semua animasi; uji keyboard dan zoom 200%.
7. Uji 360px: heading tidak boleh menabrak atau terpotong; kata panjang `overflow-wrap: anywhere`.

## Contoh

```css
@font-face {
  font-family: 'Display Var'; src: url('/fonts/display-var.woff2') format('woff2');
  font-weight: 100 900; font-display: swap;
}
h1 {
  font-family: 'Display Var', system-ui, sans-serif;
  font-weight: 650;
  font-variation-settings: 'wght' 650, 'wdth' 110;
  font-size: clamp(2.5rem, 6vw, 6rem);
  line-height: 1.02;
  transition: font-variation-settings 250ms ease;
}
h1:hover { font-variation-settings: 'wght' 850, 'wdth' 120; }

@keyframes breathe { from { font-variation-settings: 'wght' 400; } to { font-variation-settings: 'wght' 800; } }
@media (prefers-reduced-motion: reduce) {
  h1 { transition: none; }
  .breathe { animation: none; }
}
```

## Edge cases

- **Font tidak variable**: `font-variation-settings` diabaikan; pastikan `font-weight` fallback
  masih memberi hierarki.
- **Sumbu tidak ada**: menulis `'wdth'` pada font tanpa `wdth` tidak error tetapi tidak berefek;
  cek daftar sumbu font.
- **Animasi bobot memicu layout shift**: bobot lebih tebal mengubah lebar; beri ruang (`min-height`)
  dan uji CLS.
- **Scroll-driven tidak didukung**: `@supports` wajib; tanpa itu teks bisa membeku di bobot awal.
- **Kontras saat animasi**: warna teks yang sama di atas latar bergerak; ukur titik terburuk.
- **Teks di atas warna jenuh**: teks putih di atas kuning terang gagal; ganti ke ink gelap.

## Guardrail

- Jangan menganimasikan bobot pada paragraf; hanya heading/aksen.
- Jangan memakai 3 sumbu sekaligus; performa dan keterbacaan turun.
- Jangan mengandalkan warna saja untuk arti; tambah bentuk/ikon/teks.
- Jangan membuat gerakan tanpa `prefers-reduced-motion`.
- Jangan menaruh heading ekspresif di dalam tabel atau menu padat.

## Kriteria selesai

- [ ] Satu variable font, maks 2 sumbu; fallback `font-weight` ada.
- [ ] Heading ber-clamp; body 16–18px tidak beranimasi.
- [ ] Kontras ≥ 4.5:1 (3:1 besar) di semua state warna.
- [ ] `prefers-reduced-motion` mematikan transisi/scroll animation.
- [ ] 360px tanpa overflow; zoom 200% tanpa potongan; CLS tetap.
- [ ] Palet 1 dominan + ≤ 2 aksen + netral.

## Sumber

Dibuka 21 Des 2026. Query: "expressive web design bold color personality",
"variable font animation css expressive typography", "vibrant palette color contrast accessibility".

- CSS { In Real Life } — animasi variable font dengan CSS: satu file untuk semua variasi, bobot
  dapat dianimasikan; https://css-irl.info/variable-font-animation-with-css-and-splitting-js
- Carmen Ansio — scroll-driven variable font tanpa JS: `font-variation-settings` adalah properti
  animatable, `animation-timeline` dan `view-timeline-name`;
  https://www.carmenansio.com/lab/variable-font-scroll/
- Pope Tech — persyaratan kontras: 4.5:1 teks normal, 3:1 teks besar, non-teks;
  https://blog.pope.tech/2022/11/08/color-contrast-accessibility-requirements-explained/
