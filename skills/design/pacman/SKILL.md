---
name: pacman
description: 'Use when an arcade look needs pixel type and 8-bit edges.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, pacman, arcade, pixel, retro, 8-bit]
triggers: ["tampilan arcade 8-bit", "font pixel", "game retro", "border titik-titik"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Pacman — arcade 8-bit yang tetap terbaca

Pacman meminjam ruang arcade 1980-an: latar hitam, biru elektrik dan pink pudar, huruf piksel,
garis putus-putus, dan bayangan keras. Karakternya playful; bahayanya adalah memakai font piksel untuk
paragraf dan menganggap "retro" berarti boleh mengabaikan kontras.

## When to use

- Halaman event game, portofolio retro, landing page arcade, atau UI mini-game.
- Brief menyebut "8-bit", "arcade", "pixel", "Pac-Man", "dotted border", atau "game tahun 80-an".
- Sebagian besar konten berupa judul pendek, angka, tombol, dan ilustrasi sprite — bukan artikel.

Bukan untuk: aplikasi produktivitas yang dibaca berjam-jam (`clean`, `mono`); dashboard data
  serius (`matrix`, `enterprise`); merek yang harus terasa premium (`power`, `premium`); teks panjang
  atau formulir kompleks — font piksel akan menghancurkan keterbacaan.

## Aturan inti (ambang, bukan selera)

1. **Font piksel hanya untuk display/angka/label pendek**. Press Start 2P hanya punya satu bobot
   (400) dan satu gaya; pakai di 16/24/32/48px — kelipatan 8px, karena bentuknya dirancang untuk itu.
   Paragraf memakai Space Mono atau sans yang tenang, 16px/1.5.
2. **Garis dan bayangan 8-bit**: radius 0; border 2-4px solid; bayangan `4px 4px 0 #000` tanpa blur.
   Garis putus-putus boleh untuk dekorasi, tetapi bukan satu-satunya penanda tombol.
3. **Sprite tajam**: `image-rendering: pixelated` (dan `crisp-edges` sebagai fallback), skala bilangan
   bulat 2x/3x/4x; jangan menskalakan sprite ke 1.5x.
4. **Palet sempit**: 1-2 warna arcade (biru `#2A3FE5`, pink `#F4B9B0`) + hitam + putih. Biru dipakai
   sebagai bidang dengan teks putih; jangan biru sebagai teks di atas hitam (hanya ~2.9:1).
5. **Gerak berlangkah**: animasi sprite memakai `animation-timing-function: steps(n)` pada 8-12 fps;
   maksimal 2 elemen bergerak; tidak ada easing halus.
6. **Target dan fokus**: tombol minimal 44px tinggi, padding 16px, fokus 3px solid pink dengan offset
   3px. Garis putus-putus 1px tidak pernah dipakai sebagai focus ring.
7. **Teks di atas pola**: pola titik/scanline harus berhenti di belakang teks atau diturunkan
   opacity-nya sampai kontras teks tetap >= 4.5:1.
8. **Hormati gerak**: `prefers-reduced-motion` mematikan animasi sprite/kedip; tampilkan frame akhir.

## Langkah kerja

1. Tentukan grid 8px dan daftar elemen yang memakai font piksel (judul, skor, label).
2. Pilih palet: satu warna bidang, satu aksen, hitam, putih. Hitung kontras untuk setiap pasangan teks.
3. Bangun komponen: tombol dengan border tebal + bayangan offset, kartu, baris skor, badge.
4. Siapkan sprite pada resolusi asli (mis. 16x16 atau 32x32), ekspor PNG, dan skala dengan integer.
5. Tambahkan animasi `steps()` hanya pada elemen yang perlu; batasi jumlahnya.
6. Uji di 320px, 768px, 1280px, zoom 200%, keyboard, dan `prefers-reduced-motion`.
7. Cek ulang: apakah ada paragraf yang memakai Press Start 2P? Pindahkan ke font body.

## Contoh

```css
:root {
  --bg: #000000;
  --blue: #2a3fe5;
  --pink: #f4b9b0;
  --ink: #ffffff;
  --pixel: "Press Start 2P", monospace;
  --mono: "Space Mono", ui-monospace, monospace;
}
body { background: var(--bg); color: var(--ink); font: 16px/1.5 var(--mono); }
h1 { font: 400 32px/1.25 var(--pixel); letter-spacing: 1px; }
.btn {
  font: 400 16px/1 var(--pixel); color: #fff; background: var(--blue);
  border: 3px solid #fff; border-radius: 0; box-shadow: 4px 4px 0 #000;
  min-height: 48px; padding: 16px 20px;
}
.btn:active { transform: translate(4px, 4px); box-shadow: 0 0 0 #000; }
.btn:focus-visible { outline: 3px solid var(--pink); outline-offset: 3px; }
.sprite { image-rendering: pixelated; width: 64px; height: 64px; }
.frame { animation: walk 0.6s steps(4) infinite; }
@keyframes walk { to { background-position: -256px 0; } }
@media (prefers-reduced-motion: reduce) { .frame { animation: none; } }
```

```html
<button class="btn" type="button">PRESS START</button>
<img class="sprite" src="ghost.png" width="64" height="64" alt="Hantu merah mengejar">
```

## Edge cases

- **Font piksel untuk body**: 16px Press Start 2P memakan lebar 2x lipat dan putus-putus; batasi
  paragraf 2-3 baris atau ganti ke Space Mono.
- **Kata panjang Indonesia**: "Pembayaran" di font piksel bisa meluber dari kartu 320px; pakai
  `overflow-wrap: anywhere` atau label lebih pendek.
- **Dotted border di layar high-DPI**: titik bisa hilang; beri border solid minimal 2px dan pakai pola
  titik sebagai aksen, bukan struktur utama.
- **Sprite blur**: `image-rendering` tidak menolong bila sprite sudah di-upscale sebelumnya; simpan
  master 1x dan skala di CSS.
- **Kedipan dan fotosensitivitas**: animasi kedip maksimal 3 kali/detik; hindari kilatan layar penuh.
- **Kontras biru**: `#2A3FE5` di atas hitam hanya ~2.9:1; jangan dipakai untuk teks, hanya bidang.
- **Form input**: font piksel di input menyulitkan koreksi; input selalu memakai font body 16px.

## Guardrail

- Jangan memakai lebih dari satu font piksel dan jangan memakainya untuk teks bacaan.
- Jangan menambah scanline/CRT overlay di atas teks; dekorasi tidak boleh menurunkan kontras.
- Jangan memakai animasi berkedip cepat atau kilatan layar penuh.
- Jangan mengandalkan border putus-putus atau warna untuk memberitahu bahwa sesuatu bisa diklik.
- Jangan mencampur bahasa visual ini dengan gradien lembut dan bayangan blur; itu merusak ilusi 8-bit.

## Kriteria selesai

- [ ] Font piksel hanya pada display/angka/label; body >= 16px dengan font tenang.
- [ ] Ukuran font piksel kelipatan 8px; tidak ada bobot sintetis.
- [ ] Sprite `image-rendering: pixelated`, skala integer, tidak blur.
- [ ] Kontras teks >= 4.5:1; biru tidak dipakai sebagai teks di latar hitam.
- [ ] Tombol punya border, bayangan offset, state active, dan focus 3px yang terlihat.
- [ ] Animasi `steps()` <= 12 fps, maksimal 2 elemen, mati saat reduced motion.
- [ ] 320px tanpa scroll horizontal; input/teks panjang tidak memakai font piksel.

## Sumber

Dibuka 21 Des 2026 (query: "pixel font Press Start 2P web readability", "arcade UI design 8-bit accessibility", "CSS pixel art image-rendering pixelated"):

- Crisp pixel art look with image-rendering — `image-rendering: pixelated` dan `crisp-edges` untuk
  sprite yang diperbesar tanpa blur: https://developer.mozilla.org/en-US/docs/Games/Techniques/Crisp_pixel_art_look
- Press Start 2P — satu gaya (Regular 400), 658 glyph, Google Fonts menyarankan ukuran 8px/16px dan
  kelipatan 8: https://fontalternatives.com/fonts/press-start-2p
- image-rendering CSS property — nilai dan perilaku antar-browser:
  https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/image-rendering
