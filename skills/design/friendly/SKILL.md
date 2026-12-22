---
name: friendly
description: 'Use when approachable product UI built on rounded corners.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, friendly, rounded, onboarding, shape, css]
triggers: ["friendly UI", "approachable design", "rounded corners", "onboarding", "shape tokens"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Friendly — sudut membulat yang konsisten, bukan sekadar lucu

Sudut membulat membuat bentuk terbaca sebagai **satu objek utuh**, sehingga cocok untuk tombol,
kartu, dan apa pun yang ingin disentuh; sudut tajam membuat garis rapat dan terasa presisi. Riset
menunjukkan preferensi umum pada bentuk bulat, tetapi masalah muncul saat radius tidak konsisten
atau melawan isi—bukan karena bulatnya sendiri.

## When to use

- Produk konsumen, onboarding, aplikasi keuangan ramah, atau alat kolaborasi untuk pengguna non-teknis.
- Brief menyebut "ramah", "approachable", "lembut", "rounded", atau "mudah didekati".
- Ingin menurunkan ketegangan saat pengguna pertama kali memakai produk.
- Butuh sistem radius dan bentuk yang bisa diwariskan ke banyak komponen.

Bukan untuk: tabel padat dan konsol operasi (`ant`, `enterprise`); gaya brutalist atau arsitektural
(`geometric`, `brutalism`); tampilan sinematik gelap (`dramatic`); dunia kartun yang ekspresif
(`fiction`).

## Aturan inti (ambang, bukan selera)

1. **Skala radius 4 lapis** mengikuti Windows 11: **8px** untuk kontainer level atas (jendela,
   flyout, dialog), **4px** untuk elemen dalam halaman (tombol, daftar), **0px** saat tepi lurus
   bertemu tepi lurus, dan **pil (999px)** khusus tombol aksi utama/badge. Jangan memakai 8 nilai
   radius berbeda.
2. **Radius bersarang**: radius anak = radius induk − padding, sehingga lengkungan konsentris. Jika
   induk 8px dan padding 8px, anak 0px atau tidak perlu radius.
3. **Kontainer vs isi**: radius besar untuk kartu dan dialog (12–16px), radius kecil untuk kontrol
   (4–8px). Jangan membulatkan tabel/grid data; itu menurunkan ketepatan.
4. **Target sentuh ≥ 24×24 px** (WCAG 2.5.8) dan **≥ 44×44 px** untuk tombol utama di ponsel.
5. **Kontras tetap WCAG AA**: body ≥ 4.5:1, teks besar ≥ 3:1; fokus terlihat sebagai ring 2px dengan
   offset 2px. Bentuk ramah bukan alasan menurunkan kontras.
6. **Warna lembut, satu aksen**: latar hangat/netral, teks bukan hitam murni (`#1f2430`), satu aksen
   untuk aksi; status memakai ikon + warna.
7. **Teks ramah**: sentence case, kata kerja langsung, pesan error menyebut apa yang bisa dilakukan
   (bukan menyalahkan); hindari istilah teknis di UI utama.

## Langkah kerja

1. Tetapkan token bentuk: radius 4/8/12/999, padding kelipatan 4, dan skala ruang 4/8/12/16/24/32.
2. Tentukan palet: latar hangat, permukaan lebih terang, tinta lembut, satu aksen.
3. Bangun komponen: tombol, input, kartu, dialog, toast; semua memakai radius dari skala.
4. Tambahkan state fokus/hover/active/disabled yang jelas; jangan hanya mengandalkan perubahan warna.
5. Tulis ulang microcopy: judul singkat, tombol kata kerja, error dengan solusi.
6. Uji di 360px dan dengan keyboard; cek target 24px dan radius bersarang.

## Contoh

```css
:root {
  --bg: #fbf8f4;
  --surface: #ffffff;
  --ink: #1f2430;          /* di atas surface: 15.5:1 */
  --muted: #5b6472;        /* di atas surface: 6.0:1 */
  --accent: #2563eb;
  --r-sm: 4px;
  --r-md: 8px;
  --r-lg: 12px;
  --r-pill: 999px;
}
body { background: var(--bg); color: var(--ink); font: 400 16px/1.55 "Inter", system-ui, sans-serif; }
.card { background: var(--surface); border-radius: var(--r-lg); padding: 24px; border: 1px solid #ebe4da; }
.field { border-radius: var(--r-md); padding: 10px 12px; border: 1px solid #cfc7bb; }
.field:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.btn { border-radius: var(--r-pill); padding: 12px 20px; background: var(--accent); color: #fff; min-height: 44px; }
.btn--ghost { background: transparent; color: var(--ink); border: 1px solid #cfc7bb; }
.toast { border-radius: var(--r-md); padding: 12px 16px; background: #e8f1ff; color: #17356b; }
.callout { border-radius: var(--r-lg); background: #fff4e5; color: #6b3f00; padding: 16px 20px; }
```

## Edge cases

- **Tabel di dalam kartu bulat**: beri tabel radius 4px saja atau biarkan sudut dalam; jangan
  membungkus tabel dengan radius 16px dan `overflow: hidden` yang memotong header.
- **Tombol kecil di samping input**: target 24px minimum; jangan mengecilkan ikon di bawahnya.
- **Dialog di ponsel**: radius 12–16px di semua sudut atau sheet dari bawah; jangan mencampur.
- **Gambar di kartu**: `overflow: hidden` pada kartu agar gambar mengikuti radius, tetapi pastikan
  fokus dan tooltip tidak terpotong.
- **Dark mode**: pakai permukaan `#1c1f26`, tinta `#f2f4f8`, border halus; jangan membalik aksen
  menjadi terlalu terang.
- **Konsol administratif di dalam produk**: izinkan mode "compact" dengan radius 4px dan baris rapat
  untuk pengguna lanjut.

## Guardrail

- Jangan memakai lebih dari empat nilai radius; jangan mencampur pil dan sudut tajam pada komponen
  serumpun.
- Jangan membulatkan tabel, grid data, atau grafik yang butuh perbandingan presisi.
- Jangan memakai radius besar (≥ 24px) untuk tombol di dalam toolbar sempit.
- Jangan menurunkan kontras demi kesan lembut.
- Jangan memakai teks bergaya "kawaii" atau emoji berlebihan di pesan error.
- Jangan menghilangkan fokus keyboard demi tampilan bersih.

## Kriteria selesai

- [ ] Radius hanya dari skala 4/8/12/999; bersarang konsentris.
- [ ] Target interaktif ≥ 24×24 px; tombol utama ≥ 44px di ponsel.
- [ ] Kontras body ≥ 4.5:1, fokus 2px terlihat.
- [ ] Satu aksen warna; latar hangat, teks bukan hitam murni.
- [ ] Microcopy sentence case; error menyebut langkah perbaikan.
- [ ] Tidak ada tabel/grid data yang dibulatkan.

## Sumber

Dibuka 21 Des 2026. Query: "friendly UI design approachable rounded"; "friendly design system
usability onboarding"; "approachable interface design principles rounded corners".

- Cieden — What does a rounded interface mean? (sudut membulat membuat UI terasa lembut dan
  mengundang; preferensi bentuk bulat didukung riset; contoh Material dan YouTube 2022):
  https://cieden.com/book/sub-atomic/shapes/rounded-interface
- UX Pickle — How rounded corners affect usability (bentuk bulat terbaca sebagai satu objek untuk
  tombol/kartu; sudut tajam untuk tabel/grid; bukan soal mana lebih usable, tetapi konsistensi):
  https://uxpickle.com/how-do-rounded-corners-affect-usability
- Microsoft Learn — Geometry in Windows 11 (8px kontainer level atas, 4px elemen dalam halaman, 0px
  saat tepi lurus bertemu, sudut bersarang, gutter konsisten):
  https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/geometry
