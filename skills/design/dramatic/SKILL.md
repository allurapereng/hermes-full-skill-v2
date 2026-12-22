---
name: dramatic
description: 'Use when cinematic dark stage with oversized display type.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, dramatic, cinematic, dark, typography, css]
triggers: ["cinematic dark", "dramatic hero", "film title", "dark landing page", "oversized type"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Dramatic — layar gelap seperti ruang teater: satu cahaya, satu kalimat

Dramatic memperlakukan halaman seperti adegan film: latar hampir hitam, satu headline raksasa,
satu warna yang menyala, dan ruang kosong yang membuat semuanya terasa punya berat. Efeknya berasal
dari skala dan kontras, bukan dari banyak ornamen.

## When to use

- Hero landing page, peluncuran film/musik/acara, atau halaman kampanye dengan satu pesan utama.
- Brief menyebut "dramatis", "sinematik", "seperti judul film", "gelap", "high contrast", "teatrikal".
- Ada satu headline atau angka besar yang harus mendominasi layar.
- Halaman boleh bergerak (parallax/autoplay) tetapi tetap harus bisa dibaca.

Bukan untuk: dashboard kerja (`ant`, `enterprise`); dokumen panjang (`basic`, `claude`); UI ramah
anak (`fiction`, `friendly`); tampilan neon teknis (`futuristic`).

## Aturan inti (ambang, bukan selera)

1. **Latar `#09090B`, teks `#FAFAFA`** (19.06:1). Hindari `#000` murni untuk permukaan besar agar
   lapisan tetap terbaca; hitam murni hanya untuk pita/letterbox.
2. **Skala display 96–140px di desktop**, satu baris sebisa mungkin; body tetap 16–18px. Rasio
   body→display minimal 1.333 (misal 18 → 96) supaya lompatannya terasa disengaja.
3. **Satu hue dominan + dua aksen**: primer violet `#8B5CF6` (4.7:1 di atas `#09090B`), sekunder
   rose `#F43F5E` (5.42:1), dan satu aksen kampanye (misal `#FF2D8E`). Tiga blok berwarna penuh
   sekaligus = kebisingan; satu hue memimpin, sisanya kecil.
4. **Grid 12 kolom, gutter 32px**; jarak antar-section 120–160px. Nav fixed dengan
   `backdrop-filter: blur(12px)` saat konten bergulir di belakangnya.
5. **Kontras**: body ≥ 4.5:1, display ≥ 3:1; jangan memakai gradient text untuk headline utama
   (kontras berubah per huruf). Jika memakai teks di atas gambar, beri scrim dan ukur.
6. **Gerak**: satu momen besar (entrance/parallax), durasi 400–800ms, easing lambat; hormati
   `prefers-reduced-motion` dan jangan autoplay video bersuara.
7. **Jangan menumpuk tiga warna teks**: headline terang, body sedikit redup (`#D4D4D8`), aksen hanya
   untuk penanda.

## Langkah kerja

1. Pilih satu kalimat/angka sebagai bintang; tulis versi pendek untuk ponsel.
2. Tetapkan latar, dua warna teks, dan dua aksen; hitung kontrasnya.
3. Susun hero penuh viewport: eyebrow kecil, display, satu paragraf pendek, satu CTA.
4. Tambahkan satu lapisan visual: foto gelap, video loop pendek, atau bentuk geometris bercahaya.
5. Pasang pita/letterbox hitam dan nav transparan ber-blur.
6. Uji di ponsel (display turun ke 44–64px, maks 3 baris), cek reduced-motion, dan uji di layar redup.

## Contoh

```css
:root {
  --bg: #09090b;
  --ink: #fafafa;            /* 19.06:1 di atas --bg */
  --ink-2: #d4d4d8;
  --violet: #8b5cf6;         /* 4.70:1 di atas --bg */
  --rose: #f43f5e;           /* 5.42:1 di atas --bg */
  --accent: #ff2d8e;
}
body { background: var(--bg); color: var(--ink); font: 400 18px/1.6 "Inter", system-ui, sans-serif; }
.hero { min-height: 100svh; display: grid; align-content: center; padding: clamp(48px, 10vh, 120px) 24px; }
.hero h1 {
  font-family: "Outfit", "Inter", sans-serif;
  font-size: clamp(3rem, 9vw, 8.75rem);   /* 48px → 140px */
  line-height: 0.92;
  letter-spacing: -0.03em;
  max-width: 14ch;
}
.hero p { max-width: 46ch; color: var(--ink-2); font-size: 1.125rem; }
.cta { background: var(--violet); color: #fff; padding: 14px 28px; border-radius: 4px; font-weight: 600; }
.cta:hover { background: #7c3aed; }
nav { position: fixed; inset: 0 0 auto 0; backdrop-filter: blur(12px); background: rgb(9 9 11 / 0.6); }
.section { padding-block: clamp(80px, 12vh, 160px); }
@media (max-width: 640px) {
  .hero h1 { font-size: clamp(2.75rem, 13vw, 4rem); }
  .section { padding-block: 80px; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```

## Edge cases

- **Headline terlalu panjang**: pecah menjadi 2–3 baris dengan `text-wrap: balance` dan `max-width:
  14ch`; jangan mengecilkan di bawah 48px di desktop — potong kalimatnya.
- **Video latar**: sediakan poster dan versi gambar statis; jangan autoplay audio; kompres di bawah
  5 MB untuk hero.
- **Teks di atas video terang**: scrim `linear-gradient(180deg, rgb(0 0 0 /.7), rgb(0 0 0 /.2))`
  dan uji frame paling terang.
- **CTA violet di atas hitam**: aman 4.7:1; jika tombol memakai rose, teks putih 5.42:1.
- **Mode terang**: dramatic tidak cocok dipaksa terang; sediakan versi "stage light" (kertas gelap
  kebiruan) atau tolak permintaan dengan menjelaskan batasnya.
- **Animasi panjang di perangkat lemah**: gunakan `transform`/`opacity` saja; hindari animasi
  `filter` dan `box-shadow`.

## Guardrail

- Jangan memakai tiga warna aksen penuh dalam satu layar.
- Jangan memakai gradient text untuk headline utama.
- Jangan animasi lebih dari satu elemen besar pada saat yang sama.
- Jangan menaruh body di atas latar gambar tanpa scrim terukur.
- Jangan memakai hitam murni `#000` untuk seluruh halaman; gunakan `#09090B`.
- Jangan mengorbankan ukuran body (< 16px) demi ruang untuk headline.

## Kriteria selesai

- [ ] Latar `#09090B`, teks `#FAFAFA`; body ≥ 4.5:1, display ≥ 3:1.
- [ ] Display 96–140px desktop dan turun ke 44–64px di ponsel.
- [ ] Satu hue dominan, maksimal dua aksen; tidak ada tiga blok penuh.
- [ ] Grid 12 kolom gutter 32px; section 120–160px.
- [ ] Nav blur berfungsi; satu gerakan besar dengan `prefers-reduced-motion`.
- [ ] Headline maks 3 baris di 360px tanpa terpotong.

## Sumber

Dibuka 21 Des 2026. Query: "dramatic web design high contrast theatrical"; "dark landing page design
oversized type drama"; "high contrast editorial design bold drama".

- TypeUI — Dramatic design skill (surface `#09090B`, teks `#FAFAFA` kontras > 19:1, primary
  `#8B5CF6`, secondary `#F43F5E`): https://typeui.sh/design-skills/dramatic
- Mintlify (awesome-claude-design) — Cinematic dark (kanvas hitam, hero penuh viewport, display
  96–140px, grid 12 kolom gutter 32px, section 120–160px, nav `backdrop-filter: blur(12px)`):
  https://mintlify.wiki/rohitg00/awesome-claude-design/families/cinematic-dark
- ChromaBrew — Maximalist editorial (rasio tipe 1.333, satu hue dominan, tiga blok penuh = noise,
  body di permukaan terang solid, teks bertumpuk) :
  https://chromabrew.com/blog/maximalist-editorial-design-system
