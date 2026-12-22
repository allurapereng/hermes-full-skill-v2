---
name: stitch-ui-design
description: 'Use when prompting Google Stitch for UI designs.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [stitch, google, ui-design, prompting, figma, html-css]
triggers:
  - menulis prompt untuk Google Stitch (text-to-UI / sketch-to-UI)
  - meminta variasi desain, theme, atau penyempurnaan layar di Stitch
  - mengekspor desain Stitch ke HTML/CSS atau Figma
dependencies:
  - browser untuk membuka https://stitch.withgoogle.com (akun Google)
  - prompt yang memuat struktur, vibe, dan konten
  - tidak butuh API key (produk web)
metadata:
  hermes:
    category: software-development
    tags: [stitch, google, ui-design, prompting, figma, html-css]
---

# Stitch UI design — prompt yang menghasilkan antarmuka layak pakai

Stitch (Google) mengubah prompt teks, sketsa, atau screenshot menjadi UI
high-fidelity yang bisa diekspor ke Figma dan HTML/CSS. Kuncinya adalah
**framework 3 lapis**: Anatomy (struktur/layout), Vibe (aesthetic, kata sifat),
Content (data/konteks). Mulai dari konsep luas untuk aplikasi kompleks, lalu
perbaiki layar per layar — satu atau dua perubahan per prompt.

## When to use

- Ingin menghasilkan desain UI dari deskripsi teks (dashboard, onboarding,
  halaman produk) dengan Stitch.
- Perlu mengubah sketsa/wireframe/screenshot menjadi UI yang bisa diedit.
- Ingin menyempurnakan hasil generate: ubah tombol, warna, tema, tambah
  komponen, atau membuat varian layar.
- Ingin mengekspor hasil ke HTML/CSS atau ke Figma untuk diteruskan ke tim.

**Bukan untuk:** aplikasi produksi yang butuh kode teruji (Stitch menghasilkan
draf; verifikasi dan refactor); desain sistem yang butuh token aksesibilitas
ketat tanpa audit; menggambar ilustrasi kompleks/3D; menggantikan riset
pengguna.

## Langkah kerja

1. Susun prompt 3 lapis:

```
Anatomy: Split-screen dashboard dengan sidebar kiri dan kartu statistik.
Vibe: clean SaaS, sage green accents, generous white space, rounded cards.
Content: pembelajaran online — modul kursus, progress bar, feed komunitas.
```

   - **Anatomy** — layout fisik (bento grid, split-screen, card-based).
   - **Vibe** — kata sifat emosional (playful, industrial, Japandi,
     retro-futurist, glassmorphism, neo-brutalism).
   - **Content** — muatan data nyata (listing properti, ticker kripto).

2. Mulai high-level untuk aplikasi kompleks, lalu drill-down per layar.
   Untuk hasil spesifik, sebutkan fungsi inti di prompt awal.

3. Iterasi satu layar/komponen per prompt:

```
"Perbesar tombol CTA di layar login dan pakai biru utama brand."
"Tambahkan search bar di header, jangan ubah bagian lain."
```

   Sebutkan apa yang berubah dan bagaimana; periksa seluruh hasil untuk
   perubahan tak sengaja.

4. Kontrol tema: minta warna spesifik ("primary #1B4D3E, accent amber") atau
   deskripsi mood ("warm and inviting"). Untuk konsistensi lintas layar,
   tetapkan tema di awal, bukan per layar.

5. Gunakan input gambar: unggah sketsa (sketch-to-UI) atau screenshot
   (image-to-UI) lalu jelaskan bagian yang ingin dipertahankan/diubah.

6. Ekspor: HTML/CSS untuk prototipe web, atau Figma untuk kolaborasi desain.
   Di Stitch, hasil bisa dinilai per layar; minta varian untuk membandingkan.

7. Verifikasi hasil: cek hierarki, kontras teks, konsistensi spacing, dan
   perilaku responsif di preview sebelum diekspor. Jangan menganggap output
   sebagai final.

## Contoh

Prompt lemah: `Create a dashboard` → hasil generik.

Prompt lebih baik: `Member dashboard with course modules grid, progress
tracking bar, and community feed sidebar using purple theme and card-based
layout`.

Prompt produk: `E-commerce product page with hero image gallery, add-to-cart
CTA, reviews section, and related products carousel. Clean minimalist design
with sage green accents and generous white space`.

## Edge case

- Prompt terlalu abstrak → hasil generik; tambahkan Anatomy + Content.
- Terlalu banyak perubahan dalam satu prompt → perubahan liar; pecah.
- Tema diubah per layar → aplikasi tidak konsisten; kunci tema global.
- Teks panjang: Stitch lebih kuat untuk layout/gambar; verifikasi tipografi
  dan pemenggalan kata.
- Sketsa buram mengurangi akurasi; kirim gambar dengan kontras cukup.
- Ekspor HTML/CSS adalah draf — struktur DOM dan CSS perlu dirapikan untuk
  produksi; jangan langsung deploy.
- Nama/alamat domain berubah (stitch.google.com vs stitch.withgoogle.com);
  kedua URL mengarah ke produk yang sama.

## Guardrail

- Jangan mengklaim hasil Stitch lolos WCAG tanpa audit kontras/fokus.
- Jangan memasukkan data sensitif (kredensial, data pribadi) ke prompt atau
  screenshot yang diunggah.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menganggap output Figma/HTML identik dengan aplikasi akhir; uji
  terpisah.
- Jangan mengulang prompt yang sama berharap hasil berbeda — ubah satu
  variabel.

## Kriteria selesai

- Prompt memuat struktur, vibe, dan konten; layar utama ter-generate.
- Iterasi terarah (satu–dua perubahan per prompt) dan hasil diperiksa ulang.
- Tema konsisten di semua layar; ekspor Figma/HTML tersedia.
- Keterbatasan draf dicatat sebelum diserahkan ke pengembangan.

## Sumber

- https://stitch.withgoogle.com/llms.txt — kemampuan, framework 3 lapis, prompt guide
- https://discuss.ai.google.dev/t/stitch-prompt-guide/83844 — panduan prompting resmi
- https://developers.googleblog.com/stitch-a-new-way-to-design-uis/ — pengumuman & fitur
