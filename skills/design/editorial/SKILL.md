---
name: editorial
description: 'Use when a page must read like a magazine spread.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, editorial, typography, layout, grid]
triggers: ["layout majalah", "editorial web design", "serif headline", "long read page"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Editorial — tipografi yang membawa cerita

Gaya editorial meminjam halaman majalah: kicker kecil, headline serif berkarakter, lead yang
menjelaskan kenapa harus dibaca, foto dengan caption, drop cap, pull quote, dan margin lebar.
Pekerjaan utamanya dilakukan tipografi dan grid, bukan efek.

## When to use

- Long read, studi kasus, profil, blog media, laporan tahunan yang dinilai dari keterbacaan.
- Brief minta "seperti majalah", "terasa jurnalistik", "headline besar berkarakter".
- Satu cerita butuh perlakuan berbeda dari template artikel lain (kicker + byline + caption).

Bukan untuk: landing produk yang aksinya konversi (`minimal`), dashboard padat data, atau UI
yang butuh kedalaman kaca (`glassmorphism`).

## Anatomi halaman

1. **Kicker** — 11-12px uppercase, tracking 0.08em, menyebut rubrik/konteks ("LAPORAN KHUSUS").
2. **Headline** — serif display, 40-72px desktop / 28-36px mobile, line-height 1.05-1.15,
   maks 2-3 baris; <= 60 karakter lebih aman.
3. **Dek/lead** — 1-2 kalimat, 18-20px, menjelaskan isi dan taruhan; bukan ringkasan basa.
4. **Byline + rule** — nama, tanggal, garis 1px; boleh plus waktu baca.
5. **Foto utama + caption** — caption 13-14px, menyebut siapa/apa/tempat; kredit bila perlu.
6. **Badan** — serif teks 18-20px, line-height 1.6, panjang baris 60-72ch, paragraf 4-6 baris.
7. **Drop cap** — hanya di paragraf pertama; 3-4 baris; jangan di artikel < 4 paragraf.
8. **Pull quote** — 1 per 800-1000 kata, dekat paragraf yang ia kutip, boleh full-bleed di
   desktop; bukan hiasan.

## Langkah kerja

1. Tentukan pasangan huruf: serif display (Playfair/Newsreader/Fraunces) + grotesque badan
   (Inter/IBM Plex Sans) ATAU serif badan + sans untuk label. Maks 2 keluarga + 1 mono.
2. Tetapkan grid: 12 kolom, gutter 24px, margin halaman 5-8vw; artikel 6-8 kolom, media boleh
   bleed ke 12.
3. Tetapkan skala tipe & baseline: body 20px/32px (rasio 1.6), heading turun dari 64/48/32/24;
   semua margin heading kelipatan 8 agar ritme vertikal konsisten.
4. Terapkan anatomi di atas; kicker dan caption memakai sans, badan memakai serif.
5. Aksesibilitas: tetap satu `h1`; pull quote yang menduplikasi teks diberi `aria-hidden="true"`
   pada versi dekoratif atau ditulis sebagai `blockquote` semantik tanpa duplikasi; drop cap
   `::first-letter` jangan memotong kata yang diawali tanda kutip.
6. Uji 360px: headline turun ke 28-32px, pull quote jadi blok biasa, caption tetap terlihat.
7. Audit: panjang baris (ch), kata per paragraf, jumlah pull quote, kontras teks di atas foto.

## Contoh

```css
:root { --serif: "Newsreader", Georgia, serif; --sans: "Inter", system-ui, sans-serif; }
.article { max-width: 68ch; margin-inline: auto; font: 400 20px/1.6 var(--serif); }
.article > p + p { margin-top: 1.25rem; }
.kicker { font: 600 11px/1 var(--sans); letter-spacing: .08em; text-transform: uppercase; }
.headline { font: 700 clamp(2rem, 5vw, 4rem)/1.1 var(--serif); letter-spacing: -.01em; }
.lead { font: 400 1.25rem/1.5 var(--sans); color: #374151; }
.article p:first-of-type::first-letter {
  float: left; font-size: 4.2em; line-height: .82; padding: .06em .12em 0 0; font-weight: 700;
}
.pullquote { border-block: 1px solid #111; padding: 1.5rem 0; font: 500 1.75rem/1.2 var(--serif); }
```

## Edge cases

- **Headline sangat panjang**: turunkan minimum `clamp` atau minta judul lebih pendek; jangan
  `text-overflow` elipsis pada judul.
- **Gambar tanpa caption/kredit**: tulis caption dari konteks yang bisa diverifikasi; jangan
  mengarang nama orang atau tempat.
- **Aksara dengan tanda kutip** (`"…`, `«…`): `::first-letter` bisa salah; bungkus huruf pertama
  dengan `<span class="dropcap">`.
- **Mobile**: drop cap dan pull quote sering merusak ritme; matikan drop cap di < 480px.
- **Kontras di atas foto**: caption di atas gambar butuh scrim 40-60% atau pindah ke bawah gambar.

## Guardrail

- Jangan memakai serif dekoratif ber-x-height kecil untuk badan teks di bawah 16px.
- Jangan menumpuk drop cap + pull quote + ornamen sekaligus; pilih dua yang punya fungsi.
- Jangan menyalin teks artikel ke dalam gambar; teks harus tetap HTML untuk SEO dan pembaca layar.
- Jangan mengubah kutipan/ejaan narasumber agar "terlihat rapi".

## Kriteria selesai

- [ ] Satu `h1`, hierarki heading berurutan, tidak ada heading dipakai untuk gaya.
- [ ] Panjang baris 60-72ch di desktop; ritme heading/paragraf kelipatan 8px.
- [ ] Caption/kredit ada untuk setiap media; pull quote tidak diduplikasi untuk pembaca layar.
- [ ] 360px: headline 28-36px, tanpa overflow, drop cap mati bila perlu.

## Sumber

Dibuka 21 Des 2026 (query dork: "editorial web design layout grid typography",
"magazine layout css grid baseline typography", "editorial design hierarchy pull quotes drop cap"):

- Rimma — Editorial style in web design (kicker, headline, lead, drop cap, pull quote):
  https://rimma.dev/library/design-styles/editorial
- Smashing Magazine — CSS Baseline: The Good, The Bad And The Ugly (ritme vertikal):
  https://www.smashingmagazine.com/2012/12/css-baseline-the-good-the-bad-and-the-ugly/
- Referensi pendukung: https://madegooddesigns.com/editorial-design-guide/
