---
name: neon
description: 'Use when neon glow on dark must still pass contrast.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, neon, glow, dark-mode, contrast, css]
triggers: ["neon glow", "cyberpunk ui", "glow di latar gelap", "synthwave"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Neon — glow sebagai dekorasi, kontras dari glyph

Neon bekerja di latar nyaris hitam dengan inti warna terang dan halo. Jebakannya: halo membuat
warna terlihat terang padahal kontras glyph gagal. Aturannya: ukur kontras pada warna inti tanpa
halo, beri bobot cukup, dan jadikan glow aksen — bukan satu-satunya pembawa arti.

## When to use

- Landing game, event musik, produk developer, atau brand malam yang butuh getaran listrik.
- Brief minta "neon", "cyberpunk", "synthwave", "glow di dark mode".
- Satu-dua elemen hero yang boleh bersinar; sisanya gelap dan tenang.

Bukan untuk: antarmuka kerja seharian (`clean`, `material`); halaman cetak terang (`paper`);
brutalism tanpa dekorasi (`brutalism`); neon-brutalist dengan border tebal (`neobrutalism`).

## Aturan inti (ambang, bukan selera)

1. **Kontras diukur pada inti**: >= 4.5:1 untuk teks, tanpa menghitung halo; halo = dekorasi.
   Contoh terukur di latar `#0b0b12`: `#22d3ee` 10.85:1, `#f472b6` 7.4:1, `#a3e635` 13.0:1,
   `#facc15` 12.8:1. Warna lebih gelap turun cepat — hitung ulang.
2. **Bobot**: minimal 400-500 untuk teks kecil; hindari hairline/300 — bloom menutup stroke dan
   menurunkan legibilitas.
3. **Glow berlapis**: 2-3 lapis `text-shadow`/`box-shadow` dengan warna yang sama, mis.
   `0 0 4px`, `0 0 12px`, `0 0 24px`; jangan 6+ lapis (mahal dan kabur).
4. **Fokus**: ring `2px solid` offset 2px; glow tidak memenuhi SC 2.4.13 karena tepi blur tidak
   bisa memegang batas 3:1.
5. **Gerak**: kedip/pulse hanya pada elemen kecil; `prefers-reduced-motion: reduce` berhenti di
   kondisi glow penuh (jangan redup ke 0).
6. **Palet**: latar `#08080f`-`#11111a`; 1 warna neon utama + 1 sekunder; netral untuk 80% UI.
7. **Arti**: jangan pakai warna neon saja untuk status; tambahkan label/ikon.

## Langkah kerja

1. Pilih 1-2 elemen hero yang boleh menyala (heading, CTA, garis pembatas).
2. Tetapkan token `--bg`, `--neon`, `--neon-2`, `--ink`, `--muted`; hitung kontras inti.
3. Terapkan glow berlapis hanya pada elemen itu; sisanya flat dengan border tipis.
4. Naikkan bobot teks neon ke 500+; uji di 16px dan 360px.
5. Tambahkan focus ring solid dan state hover yang tidak mengandalkan glow.
6. Uji reduced motion, dark/light (neon umumnya dark-only), dan performa scroll.

## Contoh

```css
:root {
  --bg:#0b0b12; --neon:#22d3ee; --neon-2:#f472b6; --ink:#e6f6fa; --muted:#8b9bb4;
}
body { background:var(--bg); color:var(--ink); }
.neon-title {
  color:var(--neon); font-weight:600; letter-spacing:.01em;
  text-shadow: 0 0 4px var(--neon), 0 0 12px var(--neon), 0 0 24px color-mix(in oklch, var(--neon) 70%, transparent);
}
.neon-btn { background:transparent; color:var(--neon); border:1px solid var(--neon); border-radius:8px; }
.neon-btn:hover { background:color-mix(in oklch, var(--neon) 14%, transparent); }
.neon-btn:focus-visible { outline:2px solid var(--ink); outline-offset:2px; } /* solid, bukan glow */
@media (prefers-reduced-motion: reduce) { .pulse { animation:none; opacity:1; } }
```

## Edge cases

- **Teks neon di atas foto**: halo bercampur dengan variasi foto; tambahkan scrim solid/gelap.
- **Heading panjang**: glow 24px pada paragraf membuat kabur; batasi glow ke display <= 6 kata.
- **Proyektor/terang**: neon di layar terang hampir tak terbaca; sediakan varian terang dengan inti
  gelap dan tanpa glow.
- **Banyak elemen menyala**: matikan glow pada 80% elemen; hanya CTA dan heading utama.
- **Performa**: `box-shadow` besar pada elemen besar yang dianimasikan memicu paint; animasikan
  `opacity` pada lapisan pseudo, bukan blur.

## Guardrail

- Jangan menilai kontras dengan mata; halo menipu. Ukur warna inti dengan alat.
- Jangan memakai glow sebagai focus indicator atau state disabled.
- Jangan memakai teks neon untuk isi form, tabel, atau pesan error panjang.
- Jangan mematikan animasi reduced-motion dengan meredupkannya; tampilkan glow penuh.

## Kriteria selesai

- [ ] Semua teks neon >= 4.5:1 pada warna inti, halo tidak dihitung.
- [ ] Bobot teks >= 400-500; tidak ada hairline untuk teks kecil.
- [ ] Glow maks 3 lapis dan hanya pada 1-2 elemen; focus ring solid 2px.
- [ ] Reduced motion berhenti di glow penuh; tidak ada flicker tanpa kontrol.
- [ ] Palet <= 2 neon + netral; arti status punya label.

## Sumber

Dibuka 21 Des 2026 (query: "neon glow css text-shadow best practices",
"cyberpunk neon ui design contrast risks", "neon color accessibility dark interface glow"):

- Accessible Neon on Dark Backgrounds — 4.5:1 pada core colour, bahaya hairline/300, focus ring
  2px, reduced motion ke glow penuh: https://codefronts.com/design-styles/css-neon/accessible-neon-on-dark-backgrounds/
