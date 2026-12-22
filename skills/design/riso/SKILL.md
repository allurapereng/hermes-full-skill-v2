---
name: riso
description: 'Use when a two-ink risograph print look is the brief.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, riso, risograph, print, duotone, overprint, texture]
triggers: ["risograph", "riso", "dua warna cetak", "overprint", "poster zine"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Riso — dua tinta, satu kertas, banyak kejutan

Risograph mencetak **satu warna per lintasan**: drum diganti, kertas masuk lagi, tinta menimpa tinta.
Tintanya soy-based dan semi-transparan, jadi warna baru lahir dari overprint (bukan dari campuran
di palet). Karakter visualnya: warna terbatas, butir halus, dan **misregistration** yang jujur.

## When to use

- Poster, zine, sampul, undangan, atau identitas acara dengan anggaran warna ketat.
- Brief menyebut "risograph", "riso", "dua tinta", "duotone", "print grain".
- Desain akan dicetak di kertas uncoated atau disimulasikan secara digital.
- Butuh kesan handmade yang tetap grafis (bukan watercolor/foto).

Bukan untuk: foto berdetail halus atau gradasi kontinu; UI layar dengan teks kecil; brand mewah
dengan banyak warna (`premium`); desain yang butuh reproduksi warna akurat (CMYK).

## Aturan inti (ambang, bukan selera)

1. **Maks 3 tinta**: 2 tinta + warna kertas sebagai warna ketiga. Tinta lebih dari 3 mengaburkan
   hierarki dan sulit diregistrasi.
2. **Overprint**: tinta transparan; gunakan `mix-blend-mode: multiply` saat emulasi digital; area
   tumpang tindih menghasilkan hue ketiga, bukan warna keempat.
3. **Misregistration**: 1–3mm antar lintasan adalah ciri, bukan bug. Jangan "membersihkan" seluruh
   tepi; sisakan offset 1–2px di emulasi.
4. **Gradien**: ganti dengan halftone/pm/duotone; riso tidak mampu gradasi kontinu.
5. **Garis & teks**: garis ≥ 1px (cetak ≥ 0.5pt); teks ≥ 10–12pt untuk body; hindari detail
   1px yang hilang saat tinta meresap.
6. **Kertas**: uncoated (tinta soy butuh kertas uncoated agar kering dan menempel); warna kertas
   memengaruhi hue akhir.
7. **Emulasi digital**: layer `multiply`, grain 4–8%, offset 1–2px, tanpa bayangan/blur.

## Langkah kerja

1. Pilih 2 tinta dari palet spot (mis. fluorescent pink + blue) dan warna kertas; tulis urutan
   lintasan (terang dulu, gelap belakangan).
2. Pisahkan artwork jadi 2 layer spot 100% (tanpa anti-alias gradasi); cek tiap layer berdiri sendiri.
3. Tandai area overprint (bukan dibuat warna solid); saat digital pakai `multiply`.
4. Tambah grain/butir halus 4–8%; geser satu layer 1–2px untuk misregistration.
5. Siapkan file cetak: ukuran drum A3 (area cetak maks 291×413mm), margin aman 5mm, tanpa crop mark
   yang belum didukung browser (lihat `basic`).
6. Uji: kontras teks di warna overprint, keterbacaan di ukuran cetak, dan tiruan hitam-putih.
7. Minta proof cetak untuk memeriksa registrasi dan hue di kertas uncoated.

## Contoh

```css
.riso {
  --ink-1: #ff3d7f;   /* pink */
  --ink-2: #2b50c8;   /* blue */
  --paper: #f4efe2;
  background: var(--paper);
  color: var(--ink-2);
}
.riso-layer-1 { color: var(--ink-1); mix-blend-mode: multiply; }
.riso-layer-2 { color: var(--ink-2); mix-blend-mode: multiply; }
/* misregistration halus + butir, khusus emulasi */
.riso-layer-2 { transform: translate(1px, 0); }
.riso::after {
  content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .06;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}
```

## Edge cases

- **Tinta gelap di kertas gelap**: hampir tak terlihat; pilih kertas terang atau ganti urutan.
- **Teks kecil di area overprint**: dua tinta menumpuk menurunkan kontras; 4.5:1 tetap wajib.
- **Gradien halus**: pecah jadi 3–4 bidang halftone, bukan gradient CSS.
- **Registrasi**: artwork dengan garis tipis 1px akan terlihat ganda; naikkan ke 2px.
- **Kertas mengkilap**: tinta soy tidak menyerap; hasilnya lama kering dan mudah smudge.
- **Warna di layar**: monitor RGB tidak bisa menampilkan fluorescent; minta proof fisik.

## Guardrail

- Jangan memakai 4+ tinta lalu menyebutnya riso; itu cetak offset/CMYK.
- Jangan menghaluskan misregistration sampai nol; ciri khasnya hilang dan terlihat seperti poster
  digital biasa.
- Jangan menaruh teks body di atas area overprint gelap tanpa kontras.
- Jangan mengandalkan gradient/blur untuk menggambarkan tinta.
- Jangan menjanjikan warna akurat tanpa proof cetak di kertas sebenarnya.

## Kriteria selesai

- [ ] Maks 3 tinta (termasuk kertas); tiap layer spot berdiri sendiri.
- [ ] Overprint memakai multiply/transparansi; hue ketiga muncul dari tumpang tindih.
- [ ] Misregistration 1–3mm (atau 1–2px di emulasi); grain 4–8%.
- [ ] Teks body ≥ 10–12pt, garis ≥ 1px, kontras ≥ 4.5:1.
- [ ] File cetak sesuai area drum (A3 291×413mm), margin aman 5mm.
- [ ] Proof fisik atau simulasi hitam-putih sudah diperiksa.

## Sumber

Dibuka 21 Des 2026. Query: "risograph print two color design", "riso ink overprint multiply blend",
"risograph misregistration texture".

- RISOTTO Studio — satu warna dicetak per lintasan; warna banyak dibuat dengan mengganti drum dan
  overprinting; tinta soy-based, kertas uncoated;
  https://risottostudio.com/pages/what-is-risograph-printing
- Wikipedia — Risograph: drum dan area cetak (A3 291×413mm), tinta soy, tinta tembus pandang yang
  bisa dilapisis untuk hue baru, tersedia fluorescent/metallic;
  https://en.wikipedia.org/wiki/Risograph
- RISOTTO Studio — panduan membuat cetakan risograph (alur file & proof):
  https://risottostudio.com/pages/how-to-guides
