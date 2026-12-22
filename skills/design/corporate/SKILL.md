---
name: corporate
description: 'Use when brand-aligned enterprise design systems.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, corporate, design-system, tokens, enterprise, accessibility]
triggers: ["corporate", "brand perusahaan", "design system enterprise", "token brand", "halaman perusahaan"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Corporate — sistem, bukan halaman tunggal

Corporate adalah bahasa visual perusahaan: satu set token, komponen yang dapat dipakai ulang, dan
aturan yang membuat 40 halaman terasa satu brand. NN/g mendefinisikan design system sebagai
standar untuk mengelola desain dalam skala besar; kekuatannya ada pada **governance**, bukan pada
logo besar di hero.

## When to use

- Situs perusahaan, portal internal, produk B2B, atau dokumen brand yang butuh konsistensi lintas tim.
- Brief menyebut "corporate", "brand perusahaan", "enterprise", "design system", "brand guideline".
- Ada banyak halaman/komponen yang harus memakai token dan pola yang sama.
- Perlu bukti aksesibilitas dan aturan kontribusi untuk tim lain.

Bukan untuk: kampanye ekspresif satu halaman (`bold`, `expressive`); eksperimen visual tanpa
sistem (`neobrutalism`, `riso`); UI yang sengaja imut dan bertema (`cafe`, `fantasy`).

## Aturan inti (ambang, bukan selera)

1. **Token berlapis**: global (`--blue-600`), semantik (`--color-action`, `--color-surface`),
   komponen (`--button-bg`). Komponen hanya memakai token semantik/komponen, bukan hex mentah.
2. **Kontras**: teks ≥ 4.5:1, teks besar ≥ 3:1, ikon/border/fokus ≥ 3:1. Ukur di setiap state.
3. **Target sentuh**: ≥ 24×24 CSS px (WCAG 2.2 SC 2.5.8, Level AA); bila lebih kecil, beri ruang
   sehingga lingkaran 24px tidak menabrak target lain.
4. **State lengkap**: default, hover, focus-visible, active, disabled, loading, error. Focus ring
   minimal 2px dan tidak dihapus.
5. **Grid**: 12 kolom, max-width 1200–1280px, gutter 24px; konten 8 kolom; margin samping 24px mobile.
6. **Motion token**: durasi kategori (instant/quick/slow) dan easing token; hormati
   `prefers-reduced-motion`; motion tidak boleh menunda aksi.
7. **Dokumentasi**: setiap komponen punya anatomi, varian, state, aturan a11y, dan contoh salah.

## Langkah kerja

1. Inventaris komponen dan halaman yang ada; catat hex, spasi, radius, dan font yang dipakai liar.
2. Bentuk token 3 lapis; beri nama semantik berdasarkan peran, bukan tampilan (`--color-danger`,
   bukan `--red`).
3. Tetapkan skala spacing (4/8/12/16/24/32/48/64), radius (0/4/8/12), dan 2 keluarga font.
4. Tulis spesifikasi komponen: anatomi, state, ukuran target, perilaku keyboard, dan varian.
5. Tetapkan aturan governance: siapa boleh menambah token, bagaimana deprecation, cara review.
6. Buat halaman dokumentasi + contoh kode; pasang cek kontras dan target size di CI/review.
7. Uji lintas halaman: navigasi, formulir, tabel, error, dan print.

## Contoh

```css
:root {
  --blue-600: #1d4ed8;
  --color-action: var(--blue-600);
  --color-surface: #ffffff;
  --color-text: #111827;        /* 16.1:1 di atas surface */
  --color-danger: #b91c1c;      /* 6.4:1 di atas surface */
  --space-2: 8px; --space-3: 12px; --space-4: 16px;
  --radius-sm: 4px; --radius-md: 8px;
  --duration-quick: 150ms; --ease-out: cubic-bezier(.2, .8, .2, 1);
}
.btn {
  min-height: 44px; min-width: 44px; padding: 0 var(--space-4);
  border-radius: var(--radius-md); background: var(--color-action); color: #fff;
  transition: background var(--duration-quick) var(--ease-out);
}
.btn:focus-visible { outline: 2px solid var(--color-text); outline-offset: 2px; }
```

## Edge cases

- **Ikon 16px**: lolos 24px hanya bila ada spacing; jangan menaruh dua ikon berdempetan tanpa gap.
- **Tabel padat**: baris ≥ 24px tetapi sel tetap butuh target; jangan mengecilkan tombol aksi
  menjadi 16px.
- **Brand refresh**: ubah token global, bukan komponen; cek halaman yang memakai hex langsung
  (utang teknis).
- **Dark mode**: token semantik berubah, nama tetap; jangan `filter: invert()`.
- **Error state**: warna saja tidak cukup; sertakan ikon + teks.
- **Motion**: tim sales minta animasi berat di halaman legal; tolak di level token, bukan per
  halaman.

## Guardrail

- Jangan menambah token baru untuk satu halaman; itu tanda komponen belum lengkap.
- Jangan memakai hex mentah di komponen; review harus menolak.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan membuat 3 gaya tombol primer; satu primer, satu sekunder, satu destruktif.
- Jangan mengklaim aksesibilitas tanpa mengukur kontras dan target di semua state.

## Kriteria selesai

- [ ] Token 3 lapis terdokumentasi; komponen tidak memuat hex mentah.
- [ ] Semua target ≥ 24×24 CSS px atau punya spacing setara (WCAG 2.5.8).
- [ ] 7 state ada; focus-visible 2px terlihat di semua latar.
- [ ] Kontras teks 4.5:1 / besar 3:1 / non-teks 3:1 terukur.
- [ ] Halaman dokumentasi memuat anatomi, varian, a11y, contoh salah.
- [ ] Aturan governance tertulis: tambah/ubah/deprecate token.

## Sumber

Dibuka 21 Des 2026. Query: "corporate web design system guidelines",
"design tokens brand accessibility enterprise", "WCAG 2.2 target size 24px".

- NN/g — Design Systems 101: design system = standar untuk mengelola desain dalam skala besar;
  fondasi (styles, tokens, guidelines), komponen/pola, dan cara mengelolanya:
  https://www.nngroup.com/articles/design-systems-101/
- W3C WCAG 2.2 SC 2.5.8 Target Size (Minimum), Level AA — target minimal 24×24 CSS px, atau
  spacing exception dengan lingkaran 24px:
  https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- Salesforce Lightning Design System — Kinetics: bahasa motion sebagai bagian design system
  (guidelines, patterns, best practices, tools):
  https://www.lightningdesignsystem.com/kinetics/overview/
