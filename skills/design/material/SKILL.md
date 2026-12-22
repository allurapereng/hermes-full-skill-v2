---
name: material
description: 'Use when Material 3 roles and state layers are required.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, material-design, tokens, color-roles, elevation, typography]
triggers: ["material design 3", "m3 tokens", "color roles", "android material", "material you"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Material 3 — peran warna, tipe, dan lapisan state

Material 3 (M3) bukan kumpulan bayangan; ia sistem peran: 26 color role dalam 6 grup, skala tipe
15 gaya, dan state layer yang menandai interaksi. Pakai token, bukan hex acak di komponen.

## When to use

- Aplikasi Android/Flutter/Web yang memakai komponen M3 atau theme Material You.
- Butuh skema dinamis (light/dark dari satu tonal palette) dan pemetaan peran ke komponen.
- Brief menyebut "Material 3", "M3", "token warna", atau "state layer".

Bukan untuk: desain datar tanpa elevasi (`flat`); sistem enterprise non-Material (`clean`);
halaman editorial cetak (`editorial`, `paper`).

## Aturan inti (ambang, bukan selera)

1. **Color roles**: pakai 6 grup — primary, secondary, tertiary, error, surface, outline (26 role
   standar). Jangan pakai `primary` untuk teks di atas `surface` tanpa cek pasangannya
   (`on-surface` / `on-primary-container`).
2. **Skema**: pilih static (baseline) atau dynamic; hasilkan light + dark dari tonal palette yang
   sama; jangan menyalin warna terang ke dark mode.
3. **Tipe**: 15 gaya = 5 grup (display, headline, title, body, label) x 3 ukuran. Gunakan `body-*`
   untuk isi, `label-*` untuk tombol/chip; line-height mengikuti token, bukan ditebak.
4. **State layer**: lapisan `on-surface` di atas komponen; opacity M3 — hover 8%, focus 10%,
   pressed 10%, dragged 16% (`md.sys.state.*-state-layer-opacity`). Jangan pakai warna solid baru
   untuk hover.
5. **Elevation**: level 0-5; naikkan level hanya saat urutan lapisan berubah (dialog, menu, sheet),
   bukan untuk hiasan. Shadow M3 adalah kombinasi key + ambient, bukan satu drop shadow.
6. **Shape**: satu keluarga radius (0/4/8/12/16/28) yang dipetakan ke komponen; jangan mencampur
   radius baru di tiap komponen.
7. **Aksesibilitas**: teks >= 4.5:1, kontrol/ikon >= 3:1; state tidak boleh hanya berupa warna;
   target sentuh >= 48px untuk komponen sentuh.

## Langkah kerja

1. Tentukan skema (static/dynamic) dan sumber warna brand; bangun tonal palette 0-100.
2. Petakan role: primary/secondary/tertiary/error + surface + outline + pasangan `on-*`.
3. Buat token CSS/Sass: `--md-sys-color-*`, `--md-sys-typescale-*`, `--md-sys-state-*`.
4. Terapkan ke komponen: tombol (filled/tonal/outlined/text), field, card, dialog, navigation.
5. Tambahkan state layer + focus indicator; uji hover/focus/pressed/disabled.
6. Uji light/dark, font scale 200%, 360px, dan pemeriksaan kontras otomatis.

## Contoh

```css
:root {
  --md-sys-color-primary:#6750a4;
  --md-sys-color-on-primary:#ffffff;
  --md-sys-color-surface:#fef7ff;
  --md-sys-color-on-surface:#1d1b20;
  --md-sys-color-outline:#79747e;
  --md-sys-state-hover-opacity:.08;
  --md-sys-state-focus-opacity:.10;
  --md-sys-state-pressed-opacity:.10;
  --md-sys-state-dragged-opacity:.16;
}
.button {
  position:relative; overflow:hidden;
  background:var(--md-sys-color-primary); color:var(--md-sys-color-on-primary);
  border-radius:20px; min-height:48px; padding:0 24px;
}
.button::after { /* state layer */
  content:""; position:absolute; inset:0;
  background:var(--md-sys-color-on-primary); opacity:0;
}
.button:hover::after { opacity:var(--md-sys-state-hover-opacity); }
.button:focus-visible::after { opacity:var(--md-sys-state-focus-opacity); }
.button:focus-visible { outline:3px solid var(--md-sys-color-primary); outline-offset:2px; }
```

## Edge cases

- **Brand color tidak tersedia di tonal palette**: pertahankan hue, atur tone agar lolos kontras;
  jangan memakai warna brand mentah sebagai `primary` jika `on-primary` gagal 4.5:1.
- **Dynamic color di perangkat**: uji skema monokrom dan warna sumber yang tidak terduga; jangan
  mengunci teks ke putih kecuali di `on-*` yang sesuai.
- **Desktop web**: target 48px terasa besar; pertahankan tinggi minimum dan rapatkan padding,
  jangan mengecilkan target di bawah 44px.
- **Tabel padat**: `body-small` + `label-small` boleh, tapi jangan turunkan kontras; pertahankan
  garis pemisah `outline-variant`.
- **Elevation di dark mode**: bayangan hampir hilang; andalkan perubahan surface tone + border,
  bukan shadow lebih pekat.

## Guardrail

- Jangan memakai hex langsung di komponen; semua lewat token peran.
- Jangan mencampur state layer dengan perubahan warna solid pada waktu yang sama.
- Jangan menyalin nilai state layer dari ingatan; ambil dari token `md.sys.state.*`.
- Jangan memakai 6+ level elevasi dekoratif; elevasi adalah informasi lapisan.

## Kriteria selesai

- [ ] Semua warna lewat `md.sys.color.*`; light dan dark dari palette yang sama.
- [ ] 15 gaya tipe dipetakan; body/label tidak tertukar.
- [ ] State layer 8/10/10/16% terpasang; focus ring 3px terlihat.
- [ ] Kontras teks >= 4.5:1, kontrol >= 3:1; target sentuh >= 48px.
- [ ] Elevasi hanya berubah saat lapisan berubah; shape konsisten.

## Sumber

Dibuka 21 Des 2026 (query: "material design 3 tokens color roles", "m3 material design typography scale",
"material design 3 elevation state layers"):

- M3 Color roles — 26 role dalam 6 grup (primary, secondary, tertiary, error, surface, outline):
  https://m3.material.io/styles/color/roles
- M3 Typography — type scale & tokens: https://m3.material.io/styles/typography/type-scale-tokens
- M3 States — state layers: https://m3.material.io/foundations/interaction/states/state-layers
- Token opacity terverifikasi (hover .08, focus .10, pressed .10, dragged .16):
  https://github.com/material-components/material-web/blob/main/tokens/versions/latest/sass/_md-sys-state.scss
- M3 Elevation: https://m3.material.io/styles/elevation
