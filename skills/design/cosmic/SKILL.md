---
name: cosmic
description: 'Use when sci-fi dark UI with clipped corners and glow.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, cosmic, sci-fi, dark-mode, hud, clip-path, css]
triggers: ["sci-fi ui", "cosmic", "hud", "dark futuristik", "cyberpunk panel"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Cosmic — panel sci-fi gelap dengan sudut terpotong

Cosmic adalah UI gelap bergaya sci-fi: latar malam, panel berpotongan sudut (clipped corner),
garis tipis, dan glow sebagai aksen. Yang membedakannya dari sekadar "dark mode" adalah **geometri
HUD** dan disiplin kontras: glow tidak boleh menggantikan keterbacaan.

## When to use

- Dashboard sci-fi, game HUD, landing page teknologi, atau panel kontrol bertema luar angkasa.
- Brief menyebut "sci-fi", "cosmic", "HUD", "cyberpunk", "futuristik gelap".
- Elemen perlu sudut terpotong, bracket, atau border bercahaya tanpa gambar per sudut.
- Tema gelap adalah default, bukan pilihan.

Bukan untuk: aplikasi enterprise yang harus netral (`corporate`); UI terang pastel (`claymorphism`);
tampilan retro arcade (`pacman`, `sega`); konten panjang yang butuh fokus baca (`basic`).

## Aturan inti (ambang, bukan selera)

1. **Latar**: `#0b0f1a`–`#121826`; jangan `#000` murni dengan teks `#fff` murni (halasi).
   Teks utama `#e6eaf2`; sekunder maksimum `#aab2c5`.
2. **Kontras**: teks ≥ 4.5:1, teks besar ≥ 3:1, border/ikon/fokus ≥ 3:1. Glow tidak dihitung
   sebagai kontras; ukur warna inti (bukan halo).
3. **Sudut terpotong**: pakai `clip-path: polygon(...)` atau `data-augmented-ui` (150+ custom
   property, 250.000+ bentuk); sediakan fallback `border-radius: 0` bila clip-path gagal.
4. **Border**: 1px `rgba(120, 180, 255, .28)`; jangan 3px neon di semua sisi. Aksen 1 warna
   (cyan `#5ee7ff` atau magenta `#ff5ea8`), bukan keduanya sebagai informasi.
5. **Glow**: `box-shadow: 0 0 24px rgba(94,231,255,.22)` hanya untuk status/aktif; jangan pada body.
6. **Gerak**: bintang/parallax/scanline maksimum `opacity`/`transform`; wajib
   `prefers-reduced-motion: reduce` → matikan animasi dan tampilkan versi statis.
7. **Tema**: `:root { color-scheme: dark; }` + `<meta name="color-scheme" content="dark">` agar
   form control dan scrollbar ikut gelap; `prefers-color-scheme` untuk varian.

## Langkah kerja

1. Tetapkan 3 tingkat permukaan (`--bg`, `--panel`, `--elevated`) dan 2 tingkat teks.
2. Pilih satu aksen; hitung kontras aksen terhadap `--panel`; pastikan ≥ 3:1 untuk ikon/border.
3. Bangun panel: border 1px, clip-path sudut 12–16px, atau `data-augmented-ui="tl-clip br-clip"`.
4. Tambah bracket HUD sebagai pseudo-element `::before/::after`, `pointer-events: none`.
5. Tambah state hover/active/focus; fokus memakai outline 2px solid (bukan hanya glow).
6. Tambah latar bintang statis (SVG/gradient), lalu animasi opsional dengan reduced-motion.
7. Uji: 360/768/1440, zoom 200%, mode kontras tinggi, dan `prefers-reduced-motion`.

## Contoh

```css
:root {
  color-scheme: dark;
  --bg: #0b0f1a; --panel: #121826; --line: rgba(120, 180, 255, .28);
  --text: #e6eaf2; --muted: #aab2c5; --accent: #5ee7ff;
}
.panel {
  background: var(--panel); color: var(--text);
  border: 1px solid var(--line);
  clip-path: polygon(16px 0, 100% 0, 100% calc(100% - 16px), calc(100% - 16px) 100%, 0 100%, 0 16px);
  box-shadow: 0 0 24px rgba(94, 231, 255, .22);
}
.panel:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { .starfield, .scanline { animation: none; } }
```

```html
<!-- augmented-ui: sudut sci-fi tanpa gambar per sudut -->
<div data-augmented-ui="tl-clip br-clip" class="panel">…</div>
```

## Edge cases

- **Glow teks**: teks 14px dengan `text-shadow` neon tidak menaikkan kontras; warna inti tetap
  harus 4.5:1.
- **Clip-path memotong fokus**: outline mengikuti kotak persegi dan bisa terlihat di luar bentuk;
  beri `outline-offset` dan pastikan masih terlihat.
- **Panel di atas bintang**: bintang di belakang teks menurunkan kontras; beri scrim `rgba(11,15,26,.85)`.
- **`color-scheme: dark`** memengaruhi form control/scrollbar; jangan lupa meta tag agar tidak
  berkedip terang saat load.
- **Print**: UI gelap boros tinta; `@media print` → latar putih, teks hitam, matikan glow.
- **Kontras tinggi/forced-colors**: clip-path dan glow hilang; pastikan border fallback muncul.

## Guardrail

- Jangan memakai dua aksen neon sebagai pembawa arti; satu aksen, sisanya netral.
- Jangan menaruh glow di sekitar teks body atau tabel data.
- Jangan menganimasikan `box-shadow`/`filter: blur()` untuk bintang; itu memaksa repaint tiap frame.
- Jangan membuat setiap panel terpotong sudut; sisakan panel datar untuk hierarki.
- Jangan mengandalkan warna untuk status; tambah ikon/teks.

## Kriteria selesai

- [ ] Latar `#0b0f1a`–`#121826`, teks utama bukan `#fff` murni.
- [ ] Kontras teks ≥ 4.5:1, besar 3:1, border/ikon 3:1 (diukur tanpa halo).
- [ ] Satu aksen; clip-path/`data-augmented-ui` punya fallback.
- [ ] `:focus-visible` 2px terlihat di semua panel.
- [ ] `prefers-reduced-motion` mematikan bintang/scanline; `color-scheme: dark` + meta.
- [ ] Test 360px dan print: tidak ada potongan/halaman hitam penuh.

## Sumber

Dibuka 21 Des 2026. Query: "cosmic sci-fi web design dark UI",
"dark mode contrast accessibility 4.5:1", "prefers-reduced-motion starfield CSS".

- augmented-ui v2 — `data-augmented-ui`, 150+ custom property, 250.000+ bentuk, clip-path sudut
  sci-fi tanpa gambar per sudut; http://augmented-ui.com/docs/
- MDN — `prefers-reduced-motion`: mendeteksi preferensi minimize motion; animasi scaling/panning
  objek besar dapat memicu gangguan vestibular;
  https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- MDN — `color-scheme`: `:root { color-scheme: light dark; }`, `prefers-color-scheme`, `light-dark()`,
  dan pengaruh pada form control/scrollbar;
  https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme
