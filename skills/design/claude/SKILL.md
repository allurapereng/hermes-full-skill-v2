---
name: claude
description: 'Use when Anthropic warm paper-editorial brand look.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, claude, anthropic, editorial, serif, tokens]
triggers: ["Anthropic look", "Claude style", "warm paper", "editorial serif", "cream palette"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Claude — kertas hangat, huruf serif, dan satu aksen tanah

Claude tampil seperti jurnal riset yang dicetak di kertas ivory: teks slate di atas krem, pita hitam
penuh sebagai pemisah, serif untuk display, sans untuk UI, mono untuk metadata. Tidak ada gradien,
tidak ada ungu merek; ketenangannya disengaja.

## When to use

- Situs atau dokumen bernuansa riset, jurnal, buku putih, atau alat AI yang ingin terasa tenang.
- Brief menyebut "gaya Claude/Anthropic", "kertas hangat", "ivory", "serif editorial", atau
  "minimal hangat".
- Konten panjang dengan hierarki heading jelas dan butuh keterbacaan tinggi.
- Produk yang ingin dibedakan dari landing page AI berwarna neon dan gradien (`futuristic`).

Bukan untuk: konsol gelap padat data (`enterprise`); tampilan ekspresif/berani (`artistic`);
kartun atau ramah anak (`fiction`); tampilan futuristik neon (`futuristic`).

## Aturan inti (ambang, bukan selera)

1. **Kanvas ivory, tinta slate**: latar `#FAF9F5`, permukaan `#F0EEE6`, garis `#E8E6DC`; teks
   `#141413` (17.6:1 di atas ivory), teks sekunder `#5E5D59` (6.3:1), muted `#B0AEA5` hanya untuk
   dekorasi. Jangan memakai putih murni `#fff` sebagai latar utama.
2. **Satu aksen tanah**: clay `#D97757`. Di atas ivory kontrasnya hanya **2.96:1** dan di atas slate
   **5.9:1** — jadi clay hanya untuk bidang, ikon besar, atau teks ≥ 24px di atas gelap; untuk teks
   tautan pakai slate bergaris bawah.
3. **Tiga peran tipe**: Anthropic Serif untuk display dan body panjang (11 token 12–90px, bobot
   400–700), Anthropic Sans untuk navigasi/tombol, Anthropic Mono uppercase untuk eyebrow/metadata.
4. **Tanpa gradien, tanpa ungu merek**: pemisah bagian memakai pita hitam penuh (`#000`) atau garis
   tipis; satu pita hitam per 2–3 bagian, bukan tiap section.
5. **Radius lembut ±12–16px** (rata-rata 15px) untuk kartu, tombol, input; tidak ada sudut tajam
   pada elemen interaktif.
6. **Ritme section**: 96px desktop, 64px tablet, 48px ponsel; lebar baca 60–75 karakter.
7. **Kontras**: body ≥ 4.5:1; teks besar ≥ 3:1; jangan menaruh clay di atas ivory untuk teks kecil.

## Langkah kerja

1. Pasang token warna dan tiga font stack dengan fallback (Georgia/serif, Arial/system-ui, mono).
2. Atur skala tipe dari 12px sampai ±90px; tetapkan line-height 1.5–1.6 untuk body.
3. Susun halaman: hero tenang, lalu section dengan heading serif, paragraf, dan pita gelap sebagai
   jeda.
4. Tambahkan komponen: kartu radius 16, tombol primer slate, tombol sekunder outline, eyebrow mono.
5. Gunakan palet sekunder natural (Cloud, Oat, Manilla, Kraft, Olive, Cactus, Sky, Heather, Fig,
   Coral) hanya untuk ilustrasi/permukaan, bukan teks utama.
6. Uji di 360px, 768px, 1440px; cek kontras teks sekunder dan pastikan tidak ada gradien.

## Contoh

```css
:root {
  --ivory: #faf9f5;
  --ivory-2: #f0eee6;
  --line: #e8e6dc;
  --ink: #141413;            /* 17.6:1 di atas ivory */
  --ink-2: #5e5d59;          /* 6.3:1 di atas ivory */
  --clay: #d97757;           /* bidang/aksen, BUKAN teks kecil di ivory */
  --font-display: "Anthropic Serif", Georgia, "Times New Roman", serif;
  --font-body: "Anthropic Sans", Arial, system-ui, sans-serif;
  --font-mono: "Anthropic Mono", ui-monospace, "JetBrains Mono", Menlo, monospace;
  --radius: 16px;
}
body { background: var(--ivory); color: var(--ink); font: 400 18px/1.6 var(--font-body); }
h1, h2 { font-family: var(--font-display); font-weight: 500; letter-spacing: -0.01em; }
h1 { font-size: clamp(2.5rem, 6vw, 5.5rem); line-height: 1.05; }
.eyebrow { font: 500 12px/1 var(--font-mono); letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink-2); }
.band { background: #000; color: var(--ivory); padding: clamp(48px, 8vw, 96px) 24px; }
.card { background: var(--ivory-2); border: 1px solid var(--line); border-radius: var(--radius); padding: 24px; }
.btn { background: var(--ink); color: var(--ivory); border-radius: var(--radius); padding: 12px 20px; }
.prose { max-width: 68ch; margin-inline: auto; }

@media (max-width: 1024px) { .section { padding-block: 64px; } }
@media (max-width: 640px)  { .section { padding-block: 48px; } }
```

## Edge cases

- **Tautan di dalam paragraf**: jangan clay; pakai slate dengan underline dan `text-underline-offset`.
- **Tombol di atas ivory**: tombol primer slate `#141413` dengan teks ivory (17.6:1); tombol
  sekunder border 1px slate.
- **Gambar berwarna terang**: bingkai dengan garis `--line` atau letakkan di atas `--ivory-2`; jangan
  memberi bayangan berat.
- **Tabel**: garis horizontal tipis, header mono uppercase 12px, tanpa zebra strip berwarna.
- **Dark mode**: balik ke slate `#141413` sebagai latar, ivory `#FAF9F5` sebagai teks, clay tetap
  aksen bidang; jangan memakai hitam murni untuk latar halaman.
- **Font Anthropic tidak tersedia**: fallback Georgia/Arial; jaga ukuran dan line-height agar
  ritme tidak berubah.

## Guardrail

- Jangan memakai clay untuk teks body atau tautan di atas ivory (2.96:1).
- Jangan menambah gradien, bayangan berwarna, atau ungu merek.
- Jangan memakai lebih dari satu pita hitam dalam satu layar.
- Jangan memakai sudut 0px pada tombol/kartu; radius 12–16px.
- Jangan mencampur tiga peran tipe ke dalam satu blok teks.
- Jangan mengecilkan body di bawah 16px; jangan melebihi 75 karakter per baris.

## Kriteria selesai

- [ ] Latar ivory, teks slate 17.6:1, teks sekunder ≥ 6:1.
- [ ] Clay hanya untuk bidang/aksen besar; teks tautan memakai slate + underline.
- [ ] Tiga peran tipe (serif display/body, sans UI, mono eyebrow) dengan fallback.
- [ ] Tidak ada gradien; pita hitam maksimal satu per layar.
- [ ] Radius 12–16px pada semua elemen interaktif.
- [ ] Ritme section 96/64/48px dan lebar baca 60–75 karakter.

## Sumber

Dibuka 21 Des 2026. Query: "Claude Anthropic brand colors typography design system";
"\"Claude\" interface design warm paper serif background"; "Anthropic brand guidelines color palette".

- Brand Atoms — Anthropic brand guide (token ivory `#FAF9F5`, `#F0EEE6`, `#E8E6DC`; slate `#141413`,
  `#3D3D3A`, `#5E5D59`; palet natural Cloud/Oat/Manilla/Kraft/Olive/Cactus/Sky/Heather/Fig/Coral):
  https://brand-atoms.com/dist/brands/anthropic/1.0.0/markdown/brand-guide.md
- shadcn.io — Anthropic design system (slate di atas cream, pita hitam penuh, Anthropic Serif 12–90px
  11 token bobot 400–700, radius rata-rata 15px, tanpa gradien):
  https://shadcn.io/design/anthropic
- OpenDesign — Claude design system (aksen terakota, tata letak editorial, token `--surface-warm`
  `#e8e6dc`, spacing section 96/64/48px):
  https://open-design.ai/plugins/design-system-claude
