---
name: geometric
description: 'Use when Bauhaus grid: primaries, circles, zero radius.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, geometric, bauhaus, grid, shapes, css]
triggers: ["Bauhaus", "geometric design", "grid system", "primary colors", "shapes"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Geometric — bentuk dasar, grid terlihat, sudut nol

Geometric adalah disiplin Bauhaus: lingkaran, segitiga, persegi; grid modular yang terlihat; garis
hitam tebal; warna primer datar tanpa gradien; dan huruf yang diperlakukan sebagai bentuk. Semua
keputusan harus bisa dijelaskan secara fungsional—dekorasi tanpa alasan tidak punya tempat.

## When to use

- Situs arsitektur, studio desain, galeri, poster digital, atau identitas visual yang tegas.
- Brief menyebut "Bauhaus", "geometric", "grid", "bentuk dasar", "primary colors", atau "modernis".
- Butuh layout yang terasa matematis dan presisi, dengan tipografi sebagai elemen grafis.
- Ingin membedakan diri dari tren gradien dan sudut membulat.

Bukan untuk: UI ramah konsumen (`friendly`, `fiction`); dasbor kerja (`ant`, `enterprise`); gaya
sinematik gelap (`dramatic`); dokumen baca panjang (`basic`).

## Aturan inti (ambang, bukan selera)

1. **Palet primer terbatas**: merah `#D62828`, kuning `#F2C14E`, biru `#1D4ED8`, plus hitam `#111`
   dan kertas `#F4F1EA`. Maksimal 3 warna + 2 netral. Warna datar, **tanpa gradien dan tanpa shading**.
2. **Bentuk dasar saja**: lingkaran, persegi, segitiga, garis. Maksimal 4 jenis bentuk per layar;
   setiap bentuk harus punya peran (penanda, pembatas, penyeimbang).
3. **Grid terlihat**: 12 kolom, gutter 24px, margin 24–48px; tampilkan garis grid sebagai elemen
   desain (1px) atau potong bidang warna tepat di jalur grid. Semua elemen snap ke grid.
4. **Sudut 0px**: tidak ada radius pada kartu, tombol, atau gambar. Konsistensi ini yang membuat
   gaya dikenali; membulatkan sudut menghapus bahasa Bauhaus.
5. **Garis hitam tebal**: border 2–4px atau rule 3px untuk memisahkan wilayah; jangan memakai
   bayangan untuk hierarki.
6. **Kontras ukuran**: headline besar (`clamp(2.5rem, 8vw, 6rem)`) berdampingan dengan body kecil
   15–17px; skala tipe rasio 1.25–1.333.
7. **Kontras warna ≥ 4.5:1** untuk body; kuning di atas kertas hanya untuk bidang, bukan teks;
   hitam di atas kertas `#F4F1EA` ± 16:1.

## Langkah kerja

1. Tetapkan grid 12 kolom + margin; gambar garis grid di atas kertas untuk melihat ritme.
2. Pilih 3 warna primer + hitam + kertas; tentukan peran tiap warna.
3. Susun komposisi dari bentuk dasar: satu bentuk dominan per section, sisanya pendukung.
4. Pilih tipografi sans geometris (mis. Inter/Jost/Futura-like) dengan weight tegas; jadikan
   headline sebagai bidang.
5. Tambahkan garis pemisah 3px dan nomor section besar sebagai penanda.
6. Uji di 360px (grid queda ke 4 kolom), cek kontras, dan pastikan tidak ada radius/gradien.

## Contoh

```css
:root {
  --paper: #f4f1ea;
  --ink: #111111;          /* di atas paper: 16.7:1 */
  --red: #d62828;
  --yellow: #f2c14e;
  --blue: #1d4ed8;
  --gutter: 24px;
}
body { background: var(--paper); color: var(--ink); font: 400 17px/1.5 "Inter", system-ui, sans-serif; }
.wrap { display: grid; grid-template-columns: repeat(12, 1fr); gap: var(--gutter); padding: 32px; }
.hero { grid-column: 1 / span 8; }
.hero h1 { font-size: clamp(2.75rem, 8vw, 6rem); line-height: 0.95; letter-spacing: -0.02em; margin: 0; }
.shape-circle { grid-column: 9 / span 4; aspect-ratio: 1; background: var(--red); border-radius: 50%; }
.shape-square { inline-size: 96px; block-size: 96px; background: var(--blue); }
.rule { border: 0; border-top: 3px solid var(--ink); margin: 32px 0; }
.btn { background: var(--yellow); color: var(--ink); border: 3px solid var(--ink); border-radius: 0; padding: 12px 20px; font-weight: 700; }
.card { border: 3px solid var(--ink); border-radius: 0; padding: 20px; background: var(--paper); }
@media (max-width: 640px) {
  .wrap { grid-template-columns: repeat(4, 1fr); gap: 12px; padding: 20px; }
  .hero, .shape-circle { grid-column: 1 / -1; }
  .shape-circle { max-inline-size: 180px; }
}
```

## Edge cases

- **Kuning untuk teks**: `#F2C14E` di atas kertas kontrasnya rendah; pakai sebagai bidang dengan
  teks hitam.
- **Pola berlatar teks**: garis/grid di belakang body menurunkan keterbacaan; matikan grid di area
  teks atau beri panel kertas solid.
- **Gambar berwarna**: jadikan hitam-putih atau bingkai hitam 3px; jangan menambah gradien.
- **Tabel**: tanpa radius, header biru dengan teks kertas atau hitam; baris 40px.
- **Animasi**: hanya gerak struktural (geser bidang, reveal garis); tanpa easing kenyal.
- **Ponsel**: grid 4 kolom; jangan memaksa 12 kolom yang membuat kolom 30px.

## Guardrail

- Jangan memakai radius, gradien, atau bayangan blur.
- Jangan memakai lebih dari 3 warna primer + 2 netral.
- Jangan menutupi grid dengan dekorasi yang tidak punya fungsi.
- Jangan memakai kuning sebagai teks di atas kertas.
- Jangan mencampur font dekoratif/script; sans geometris saja.
- Jangan mengorbankan kontras dan ukuran body demi komposisi.

## Kriteria selesai

- [ ] Radius 0 di semua komponen; tanpa gradien/shadow blur.
- [ ] Maksimal 3 warna primer + hitam + kertas; warna datar.
- [ ] Grid 12 kolom terlihat dan semua elemen snap; 4 kolom di ponsel.
- [ ] Maksimal 4 jenis bentuk; tiap bentuk punya peran.
- [ ] Body ≥ 4.5:1; kuning hanya bidang.
- [ ] Skala tipe 1.25–1.333; headline dan body kontras ukuran.

## Sumber

Dibuka 21 Des 2026. Query: "geometric web design bauhaus grid shapes"; "geometric design system
shapes patterns"; "geometric pattern UI design accessibility".

- Chris Lemke — Bauhaus design reference (lingkaran/segitiga/persegi; grid modular ketat; garis hitam
  tebal; warna primer datar tanpa gradien; tipe sebagai elemen grafis; Weimar 1919–1933):
  https://chrislemke.github.io/website_designs/designs/Bauhaus.html
- Gradiently — Geometric design guide (bentuk reguler di atas grid; margin, kolom, gutter; pola CSS):
  https://gradiently.design/guide/geometric-design
- SkillsUI — Bauhaus web design (grid terlihat, sudut 0, palet terbatas, tipe geometris tegas,
  kontras ukuran besar-kecil; menghindari pembulatan, gradien, dan menyembunyikan struktur):
  https://skillsui.app/blog/bauhaus-web-design
