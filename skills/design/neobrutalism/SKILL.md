---
name: neobrutalism
description: 'Use when bold borders and hard shadows fit the brand.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, neobrutalism, css, shadow, borders]
triggers: ["neo brutalism", "neobrutalism UI", "border hitam tebal", "hard shadow"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Neobrutalism — berani, terbaca, tidak berantakan

Ciri: border hitam tebal, bayangan offset solid tanpa blur, sudut kecil, warna flat terang,
tipografi tebal. Kuncinya konsistensi token dan aksesibilitas — bukan asal tempel border.

## When to use

- Produk/portfolio/event yang ingin terlihat berani, playful, dan mudah diingat.
- Landing indie, tools kreatif, katalog yang butuh penekanan pada tombol dan kartu.
- Brief menyebut "brutalist", "neo-brutalism", "kotak hitam tebal", "shadow keras".

Bukan untuk: aplikasi keuangan/kesehatan yang butuh ketenangan (`minimal`), halaman jurnalistik
(`editorial`), atau UI kaca (`glassmorphism`). Bukan juga alasan untuk layout rusak.

## Token (angka yang dipakai)

- Border: 2px solid `#000` (3px untuk tombol utama). Radius 5px; jangan campur 0/5/12.
- Shadow: `4px 4px 0 0 #000` (x/y 4px, blur 0, spread 0). Hover: `2px 2px 0 0`;
  aktif: `0 0 0 0` + `translate(4px, 4px)`.
- Bobot: heading 700-800, badan 500. Jangan 300-400 (terlihat tipis di samping border tebal).
- Warna: 1 warna utama (mis. `#88AAEE`), 1 bg terang (`#DFE5F2`), 1 aksen sekunder; hitam dan
  putih untuk teks/permukaan. Maks 3 warna chromatic.
- Dark mode: `--bg:#272933`, `--surface:#212121`, `--text:#e6e6e6`; border/shadow tetap hitam
  atau putih penuh, bukan abu-abu.

## Langkah kerja

1. Set token di `:root` (CSS vars) — border, radius, shadow x/y, bobot, bg/surface/text.
2. Terapkan ke semua komponen, tidak hanya tombol: kartu, input, modal, badge, tab. Yang belum
   kena border+shadow akan terlihat seperti tema lain.
3. State wajib: `:hover` (shadow mengecil), `:active` (shadow nol + geser), `:focus-visible`
   (ring 2px di luar border, offset 2-3px), `:disabled` (border abu, shadow hilang).
4. Kontras: teks hitam di atas warna utama; jika warna utama gelap, ganti teks putih dan cek 4.5:1.
5. Grafik/ikon: garis 2px, sudut sama; hindari gradient dan blur (bertabrakan dengan gaya).
6. Uji keyboard penuh, 360px (shadow 4px bisa memicu overflow horizontal — beri padding wadah),
   dan mode gelap.

## Contoh

```css
:root {
  --main: #88aaee; --bg: #dfe5f2; --surface: #fff; --ink: #000;
  --border-radius: 5px; --bx: 4px; --by: 4px;
  --shadow: var(--bx) var(--by) 0 0 var(--ink);
  --font: "Inter", system-ui, sans-serif;
}
.btn {
  font: 700 .95rem/1 var(--font);
  background: var(--main); color: var(--ink);
  border: 2px solid var(--ink); border-radius: var(--border-radius);
  box-shadow: var(--shadow); padding: 12px 18px; cursor: pointer;
  transition: transform .08s ease, box-shadow .08s ease;
}
.btn:hover { box-shadow: 2px 2px 0 0 var(--ink); transform: translate(2px, 2px); }
.btn:active { box-shadow: 0 0 0 0 var(--ink); transform: translate(4px, 4px); }
.btn:focus-visible { outline: 2px solid var(--ink); outline-offset: 3px; }
.btn:disabled { border-color: #6b7280; box-shadow: none; color: #374151; background: #e5e7eb; }
```

## Edge cases

- **Overflow horizontal di mobile**: shadow 4px + border di elemen lebar 100% melebihi viewport;
  bungkus dengan padding atau `max-width: calc(100% - 8px)`.
- **Tabel/data padat**: border 2px di setiap sel jadi berisik; pakai 1px pemisah dalam, border
  2px hanya di bingkai tabel.
- **Kontras**: kuning/oranye terang dengan teks putih gagal; gunakan teks hitam.
- **Dark mode**: shadow hitam di atas bg gelap hilang; ganti warna shadow ke putih atau tambah
  border terang, jangan pakai opacity.
- **Animasi**: jangan tambahkan bounce/spring pada hover; cukup geser 2-4px.

## Guardrail

- Jangan pakai blur, gradient, atau glassmorphism di komponen yang sama — campuran gaya = rusak.
- Jangan mengorbankan target sentuh: tombol tetap >= 44px walau border tebal.
- Jangan mengandalkan warna saja untuk status; teks/ikon tetap ada.
- Jangan menyalin token dari situs lain tanpa cek kontras di palet sendiri.

## Kriteria selesai

- [ ] Semua komponen interaktif memakai token border, radius, shadow yang sama.
- [ ] State hover/active/focus-visible/disabled ada dan terlihat; fokus keyboard jelas.
- [ ] Teks >= 4.5:1 terhadap latar; <= 3 warna chromatic; tidak ada blur/gradient.
- [ ] 360px tanpa overflow; dark mode tidak kehilangan batas komponen.

## Sumber

Dibuka 21 Des 2026 (query dork: "neobrutalism web design CSS",
"neo brutalism design system border shadow", "neobrutalism accessibility usability critique"):

- neobrutalism.dev — Styling (token CSS vars: radius 5px, shadow 4/4, bobot 500/700, palet dark):
  https://v3.neobrutalism.dev/docs/styling
- Idevie — New brutalism and web accessibility (kritik kontras & fokus):
  https://idevie.com/design/ux/new-brutalism-and-web-accessibility-what-you-need-to-know
- Referensi pendukung: https://neobrutalism.com/docs/installation
