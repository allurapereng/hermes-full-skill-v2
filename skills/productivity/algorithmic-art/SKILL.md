---
name: algorithmic-art
description: "Use when building seeded p5.js generative art."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [p5js, generative-art, seeded, creative-coding, artifact]
triggers:
  - "bikin generative art / algorithmic art p5.js"
  - "flow field, particle system, noise field"
  - "sketch dengan seed yang bisa diulang"
  - "manifesto estetika + sketch HTML satu file"
dependencies: [browser (untuk render), p5.js 1.x (CDN di viewer.html)]
metadata:
  hermes:
    category: productivity
---

# Algorithmic art (p5.js, seeded)

Dua keluaran: **filosofi algoritmik** (`.md`) dan **satu HTML self-contained** berisi sketch
p5.js yang bisa di-render dan diulang dengan seed sama. Bukti: `p5.randomSeed(n)` membuat
`random()` dan `randomGaussian()` menghasilkan nilai sama tiap run; tanpa itu tiap reload beda
(walau seed tetap dibutuhkan untuk menggambar ulang di tengah sketch).

## When to use

- User minta generative/algorithmic art, flow field, particle system, noise field, atau "seni
  dari kode".
- Perlu artefak visual interaktif satu file (HTML) yang bisa dibuka tanpa server.
- Perlu variasi parametrik yang reproducible: seed, jumlah, skala, ambang, palet.
- Mau mengubah arah estetika jadi manifesto + kode, bukan sekadar gambar statis.

**Bukan untuk:** membuat chart/dashboard data (pakai skill visual/BI); ilustrasi statis via
diffusion (pakai `creative/wiro-seedream`); animasi video panjang (pakai pipeline video).

## Langkah kerja

1. **Baca `templates/viewer.html`** dan `templates/generator_template.js`. Viewer memisahkan
   bagian FIXED (header, sidebar, seed, tombol aksi, area canvas) dari bagian VARIABLE
   (`Headers`, `Parameters`, `Colors` — lihat komentar `CUSTOMIZE` di file).
2. **Tulis filosofi** 4-7 paragraf di `philosophy.md`: prinsip gerak, aturan yang menghasilkan
   pola, bukan daftar fitur. Satu ide inti, tegas; hindari senyum-senyum "exploring the
   beauty".
3. **Salin viewer apa adanya** jadi `index.html`; jangan menulis ulang CSS/branding. Ganti
   hanya blok VARIABLE: judul, parameter, palet, dan fungsi sketch.
4. **Tentukan parameter** di objek `params` — selalu sertakan `seed`. Bentuk yang disarankan:
   kuantitas, skala, probabilitas, rasio, sudut, ambang.
5. **Inisialisasi deterministik.** Di `setup()`: `randomSeed(params.seed); noiseSeed(params.seed);`
   **sebelum** pemanggilan acak pertama. Di `windowResized`/reset, ulangi seed.
6. **Gambar** di `draw()` atau `noLoop()` untuk statis. Jangan panggil `random()` di luar seed
   atau di event handler tanpa me-reseed.
7. **Render & verifikasi**: buka `index.html` di browser, catat 2× reload dengan seed sama →
   piksel/posisi harus identik; ganti seed → hasil harus berbeda. Screenshot untuk bukti.
8. **Serahkan** HTML + philosophy.md; sebut path absolut dan seed default.

## Contoh

```javascript
// parameter yang mengontrol algoritma (bukan konstanta ajaib di tengah draw)
let params = { seed: 12345, count: 900, noiseScale: 0.0035, trail: 0.92, palette: ['#F2E8DC','#1B1B1B'] };

function setup() {
  createCanvas(1200, 1200);
  randomSeed(params.seed);
  noiseSeed(params.seed);
  noLoop();
}

function draw() {
  background(params.palette[0]);
  noStroke();
  for (let i = 0; i < params.count; i++) {
    const x = random(width), y = random(height);
    const a = noise(x * params.noiseScale, y * params.noiseScale) * TWO_PI;
    fill(params.palette[1]); fill(0, 0);
    ellipse(x + cos(a) * 12, y + sin(a) * 12, 2.2);
  }
}
```

```javascript
// noise field yang benar: seed di awal, bukan di dalam loop
randomSeed(params.seed); noiseSeed(params.seed);
```

## Edge case

- **`randomSeed()` ditaruh setelah `random()` pertama** → hasil tetap beda tiap run. Pindahkan
  ke baris pertama `setup()`.
- **Viewer dirombak** → tombol seed/reset hilang, artefak tidak bisa diulang. Mulai dari file
  template, bukan dari nol.
- **Animasi dengan `noise()`** → butuh `noiseDetail()` dan seed; kalau tidak, gerakan patah.
- **Canvas besar + particle banyak** → turunkan `pixelDensity(1)` atau jumlah; cek FPS.
- **Meniru karya seniman tertentu** → ganti jadi prinsip generatif sendiri; jangan salin skema
  warna/komposisi khas.
- **HTML diunggah** → pastikan CDN p5 atau salin p5.js lokal; file harus tetap jalan offline
  bila diminta.

## Guardrail

- Jangan menghapus kontrol seed atau tombol aksi dari viewer (bagian "ALWAYS KEEP").
- Simpan semua logika generatif di dalam HTML (tanpa file .js eksternal) bila diminta portabel.
- Seed default dicatat di output; jangan mengklaim reproducible tanpa uji reload 2×.
- Jangan memakai `Math.random()` — itu merusak reproducibility.

## Kriteria selesai

- [ ] `philosophy.md` + `index.html` ada; HTML terbuka tanpa error konsol.
- [ ] Reload 2× dengan seed sama → hasil identik; seed lain → hasil beda.
- [ ] Minimal 3 parameter yang benar-benar mengubah keluaran (bukan hiasan UI).
- [ ] Tidak ada bagian FIXED viewer yang berubah.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://raw.githubusercontent.com/anthropics/skills/main/skills/algorithmic-art/SKILL.md
- https://p5js.org/reference/p5/randomSeed/
