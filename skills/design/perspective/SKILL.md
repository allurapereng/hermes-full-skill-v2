---
name: perspective
description: 'Use when cards need tilt, depth, or isometric staging.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, perspective, 3d, isometric, depth, css]
triggers: ["kartu 3D tilt", "isometric card", "perspective CSS", "layered depth"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Perspective — kedalaman yang menjelaskan, bukan memusingkan

Perspective memakai ruang tiga dimensi untuk menunjukkan hierarki: bidang depan penting, bidang
belakang konteks. Isometrik dan kartu miring bisa membuat produk terasa nyata, tetapi teks yang
diputar, bayangan yang berlawanan arah, dan parallax tanpa henti akan merusak keterbacaan.

## When to use

- Landing page produk, showcase kartu, ilustrasi arsitektur/isometrik, atau hero yang butuh lapisan.
- Brief menyebut "3D", "isometric", "perspective", "tilt card", "parallax", atau "kedalaman".
- Ada 2-4 lapisan informasi yang hubungannya jelas (produk, latar, label) dan kontennya pendek.

Bukan untuk: artikel atau dokumentasi panjang (`editorial`, `refined`); formulir dan tabel padat
  (`levels`, `enterprise`); aplikasi yang harus datar dan cepat (`clean`, `flat`); animasi kamera
  otomatis tanpa kontrol pengguna (`immersive` hanya jika cerita menghendaki).

## Aturan inti (ambang, bukan selera)

1. **Perspective dulu**: `perspective()` harus ditulis paling awal di rantai transform, atau pakai
   properti `perspective` di induk. Tanpa itu `rotateX/Y` hanya menjadi skala datar.
2. **Pilih jarak kamera**: 850-1200px untuk kartu produk yang tenang; 450-600px hanya untuk hero
   dramatis; jangan di bawah 400px karena distorsi ekstrem.
3. **`preserve-3d` selektif**: pasang `transform-style: preserve-3d` hanya pada induk yang anaknya
   benar-benar diberi `translateZ`; jangan pada container scroll atau elemen dengan `overflow: hidden`
   yang akan meratakan anak.
4. **Kedalaman terbatas**: kartu memakai `translateZ(0/20/40px)`; rotasi kartu <= 8 derajat, hover <= 6
   derajat; jangan memutar teks body lebih dari 2 derajat.
5. **Satu sumber cahaya**: arah bayangan konsisten untuk semua lapisan; jangan mencampur isometrik
   (sumbu sejajar) dan perspektif satu titik dalam satu tampilan.
6. **Interaksi setara**: tilt mengikuti pointer hanya sebagai tambahan; keyboard focus harus
   menghasilkan state yang sama jelasnya; tilt dimatikan di layar sentuh dan reduced motion.
7. **Teks tetap tajam**: jangan memberi transform 3D pada paragraf panjang; bila perlu, naikkan
   `translateZ` hanya pada plat/latar, dan uji di 200% zoom.
8. **Kontras dan fokus**: outline fokus 2-3px tidak boleh ikut terpotong transform; uji posisi ring
   setelah rotasi. Kedalaman tidak boleh menjadi satu-satunya penanda urutan/prioritas.

## Langkah kerja

1. Tentukan jenis ruang: isometrik (untuk diagram/sistem) atau perspektif satu titik (untuk hero).
2. Susun DOM datar dan urutan baca yang benar; baru tambahkan lapisan visual.
3. Buat token kedalaman: `--z1: 12px`, `--z2: 24px`, `--z3: 40px`; satu level untuk satu makna.
4. Terapkan `perspective` di induk, `preserve-3d` di panggung, dan transform hanya pada lapisan.
5. Tambahkan hover/focus tilt dengan batas derajat; sediakan keadaan diam yang sudah menarik.
6. Matikan transform saat `prefers-reduced-motion: reduce`; sediakan fallback dua dimensi.
7. Uji teks, fokus, hit area, dan performa; bila ada teks kabur, hapus transform dari lapisan teks.

## Contoh

```css
.stage { perspective: 900px; perspective-origin: 50% 40%; }
.card {
  position: relative; transform-style: preserve-3d;
  transform: rotateX(4deg) rotateY(-6deg);
  transition: transform 240ms cubic-bezier(.2, .7, .2, 1);
}
.card:hover, .card:focus-within { transform: rotateX(0) rotateY(0) translateY(-6px); }
.card__badge { transform: translateZ(28px); } /* hanya anak yang perlu menonjol */
.card__body { transform: translateZ(0); }     /* teks tidak ikut melayang */
.ground { box-shadow: 0 28px 40px -24px rgb(0 0 0 / .35); }

@media (prefers-reduced-motion: reduce) {
  .card, .card:hover, .card:focus-within { transform: none; transition: none; }
}
```

```html
<article class="card" tabindex="0">
  <span class="card__badge">Baru</span>
  <div class="card__body">…</div>
</article>
```

## Edge cases

- **Safari/overflow**: `overflow: hidden`, `filter`, atau `opacity < 1` pada induk dapat meratakan
  `preserve-3d`; pindahkan efek ke anak atau buat lapisan terpisah.
- **Teks kabur**: transform 3D pada teks sering membuatnya tidak tajam di Chrome/Safari; biarkan teks
  di bidang datar, gerakkan hanya latar dan badge.
- **Hit area meleset**: elemen yang diputar bisa punya area klik yang tidak sesuai visual; uji klik di
  tepi dan beri `padding` pada tombol, bukan pada wrapper ber-transform.
- **`perspective` di body**: membuat containing block baru dan merusak `position: fixed`; pasang di
  pembungkus, bukan di `html/body`.
- **Layar sentuh**: hover tidak ada; state aktif harus jelas dan tilt tidak boleh diandalkan.
- **Isometrik untuk data**: sumbu miring menyulitkan perbandingan panjang; untuk grafik, tetap 2D.
- **Lapisan bertabrakan**: `translateZ` besar dengan `z-index` bisa menimbulkan stacking aneh; pakai
  satu sistem kedalaman dan uji urutan fokus.

## Guardrail

- Jangan memutar atau memiringkan teks body, form, atau tabel.
- Jangan membuat animasi 3D otomatis yang tidak bisa dihentikan; hormati `prefers-reduced-motion`.
- Jangan memakai lebih dari 2 tingkat kedalaman dalam satu kartu; kedalaman harus berarti.
- Jangan menaruh informasi penting hanya di sisi belakang kartu atau di luar plat awal.
- Jangan memakai perspective untuk mengompensasi hierarki yang belum ada; perbaiki tipografi dulu.

## Kriteria selesai

- [ ] `perspective()`/`perspective` berada di awal rantai atau di induk; `preserve-3d` hanya di panggung.
- [ ] Rotasi kartu <= 8 derajat; teks body tidak diberi transform 3D.
- [ ] Ada fallback tanpa transform saat reduced motion; tampilan diam tetap bagus.
- [ ] Focus ring terlihat dan posisinya benar setelah transform; keyboard mencapai semua aksi.
- [ ] Bayangan konsisten satu arah; tidak ada campuran isometrik dan perspektif.
- [ ] Teks dan garis tidak blur di 200% zoom; hit area cocok dengan visual.
- [ ] Performa: hanya transform/opacity yang dianimasikan; tidak ada layout thrash.

## Sumber

Dibuka 21 Des 2026 (query: "CSS 3D transform perspective preserve-3d isometric", "isometric web design depth cards", "3D card tilt effect accessibility reduced motion"):

- `transform-style` — `preserve-3d` menempatkan anak dalam ruang 3D, `flat` meratakannya; baseline
  sejak September 2015: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/transform-style
- How to build isometric showcase cards and interactive CSS 3D transforms — rentang perspective
  350-1800px, 850-1200px untuk kartu tenang, 450-600px untuk hero dramatis; `perspective()` harus
  pertama di rantai transform: https://i2style.com/blog/how-to-build-isometric-cards-and-interactive-css-3d-transforms
- Isometric card grid in HTML and CSS — contoh grid kartu isometrik untuk membandingkan struktur:
  https://codehim.com/html5-css3/isometric-card-grid-in-html-and-css/
