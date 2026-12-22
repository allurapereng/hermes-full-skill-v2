---
name: cafe
description: 'Use when warm café site: menu, hours, reservations.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, cafe, hospitality, menu, typography, css]
triggers: ["cafe website", "coffee shop", "menu board", "restaurant site", "warm palette"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Cafe — situs hangat yang menjawab "buka jam berapa dan ada apa di menu"

Situs kafe yang baik terasa seperti mejanya: kayu hangat, cokelat sangrai, tipografi ramah, dan
informasi penting (jam, lokasi, menu, reservasi) langsung terlihat. 77% orang memeriksa situs
restoran sebelum memutuskan tempat makan, jadi halaman pertama harus menjawab pertanyaan itu.

## When to use

- Situs kafe, kedai kopi, bakery, restoran kecil, atau katering.
- Brief menyebut "hangat", "cozy", "krem", "seperti kayu/meja", atau "menu board".
- Butuh papan menu (cetak atau layar) yang terbaca dari antrean.
- Halaman berisi jam buka, alamat, menu, dan tombol reservasi/pesan.

Bukan untuk: aplikasi pemesanan internal yang padat data (`ant`, `enterprise`); landing page
teknologi gelap (`futuristic`, `dramatic`); situs editorial bergaya majalah (`editorial`, `basic`).

## Aturan inti (ambang, bukan selera)

1. **Ukuran menu mengikuti jarak baca, bukan template**. Pedoman praktis: layar 55 inci 16:9
   lebarnya ±48 inci; gambar Full HD 1920px berarti ±40 px per inci, jadi huruf setinggi 2 inci
   butuh cap height ±80 px. Untuk papan cetak, ukuran umum 18×24 in dan 24×36 in, atau A1
   (594×841 mm) dan A0 (841×1189 mm).
2. **Hick's law**: waktu memilih bertambah seiring jumlah opsi. Kelompokkan menu ke **maksimal 5–6
   kategori** dan **≤ 6 item per kategori** di papan; jangan mengecilkan font untuk memuat semua.
3. **Harga di satu tempat konsisten** (rata kanan atau kolom sendiri), bukan menempel acak setelah
   nama item.
4. **Kontras minimum 4.5:1** untuk teks menu, terutama papan digital dan backlit. Latar gelap dengan
   teks terang atau sebaliknya; kapur/tulisan tangan hanya untuk "specials", bukan menu utama.
5. **Maksimal dua font**: satu untuk judul kategori, satu untuk item/harga. Hindari skrip ultra-tipis
   kecuali sebagai aksen logo.
6. **Foto makanan**: satu foto hero (minuman atau hidangan andalan) dan maksimal 3 foto menu; foto
   harus tetap hangat dan tidak mengalahkan keterbacaan harga.
7. **Informasi kritis di atas fold**: nama, jam buka hari ini, alamat singkat, dan tombol
   "Reservasi" / "Lihat menu" harus terlihat tanpa scroll di ponsel 360×640.

## Langkah kerja

1. Kumpulkan isi wajib: menu + harga, jam buka, alamat, telepon/WA, tautan peta, tombol reservasi.
2. Tetapkan palet hangat 4 warna: krem kertas, cokelat tua untuk teks, satu aksen (terakota/olive),
   dan satu warna sinyal (tombol).
3. Pilih pasangan font: heading serif hangat atau sans bulat, body sans bersih dengan fallback.
4. Rancang hero: foto suasana + jam buka hari ini + dua CTA; jangan carousel.
5. Susun menu sebagai daftar dua kolom (nama + harga) dengan pemisah titik atau garis halus; di
   ponsel satu kolom.
6. Uji papan menu dari jarak 3–5 meter (zoom-out layar atau cetak A4 berskala) dan uji ponsel 360px.

## Contoh

```css
:root {
  --paper: #f7f1e6;        /* krem susu */
  --ink: #2b2118;          /* di atas --paper: 14.0:1 */
  --muted: #6b5a48;        /* di atas --paper: 5.9:1 */
  --accent: #b4592f;       /* terakota untuk tombol/blok */
  --serif: "Fraunces", Georgia, serif;
  --sans: "Nunito Sans", system-ui, sans-serif;
}
.hero { background: var(--paper); color: var(--ink); padding: clamp(40px, 8vw, 96px) 20px; }
.hero h1 { font-family: var(--serif); font-size: clamp(2rem, 6vw, 3.75rem); line-height: 1.05; }
.hero .today { font: 600 1rem/1.5 var(--sans); color: var(--muted); }
.cta { background: var(--accent); color: #fff; padding: 12px 20px; border-radius: 999px; }
.menu { display: grid; grid-template-columns: 1fr; gap: 32px; max-width: 720px; margin: 48px auto; }
.menu h2 { font-family: var(--serif); font-size: 1.5rem; border-bottom: 1px solid #d9cbb8; padding-bottom: 6px; }
.menu li { display: flex; gap: 12px; align-items: baseline; font: 400 1rem/1.6 var(--sans); }
.menu li .dots { flex: 1; border-bottom: 1px dotted #c9b9a4; }
.menu li .price { font-variant-numeric: tabular-nums; font-weight: 600; }

@media (min-width: 768px) {
  .menu { grid-template-columns: 1fr 1fr; column-gap: 56px; }
}
```

```html
<!-- Papan menu layar: cap height dihitung dari jarak baca -->
<p class="board-note" style="font-size: 80px">ESPRESSO · 25</p>
```

## Edge cases

- **Menu panjang (lebih dari 30 item)**: pecah ke beberapa papan/halaman per kategori; jangan
  memaksa satu layar.
- **Papan backlit**: kontras rendah karena cahaya latar; uji di tempat, naikkan ketebalan huruf
  minimal 2px ekivalen dan hindari latar foto ramai.
- **Alergen dan keterangan**: letakkan legenda di bawah menu dengan ukuran minimal 14px dan kontras
  4.5:1; jangan hanya ikon tanpa teks.
- **Jam buka berubah saat libur**: sediakan blok "hari ini" yang mudah diperbarui dan tanggal
  pembaruan terakhir.
- **Tautan peta/WA**: tombol harus berfungsi tanpa aplikasi tambahan; sediakan nomor yang bisa
  disalin.
- **Foto gelap**: cerahkan dengan overlay hangat atau pilih foto dengan pencahayaan samping; hitung
  kontras teks di atasnya.

## Guardrail

- Jangan memakai lebih dari 2 font; jangan menaruh nama item dalam skrip tipis.
- Jangan membuat carousel hero; satu foto kuat + informasi kritis lebih baik.
- Jangan menaruh harga di dalam gambar; harga harus teks yang bisa dibaca dan diperbarui.
- Jangan memakai warna aksen untuk teks body di atas krem tanpa menghitung kontras.
- Jangan menambah musik autoplay.
- Jangan menyembunyikan jam buka di footer.

## Kriteria selesai

- [ ] Jam buka hari ini, alamat, dan CTA reservasi/menu terlihat di fold 360×640.
- [ ] Menu ≤ 6 kategori; kategori ≤ 6 item di papan; harga dalam satu kolom konsisten.
- [ ] Kontras teks menu ≥ 4.5:1; font maksimal 2.
- [ ] Papan menu terbaca dari 3–5 m (uji zoom-out/cetak skala).
- [ ] Tidak ada teks harga di dalam gambar; tidak ada carousel.
- [ ] Foto hangat, hero tunggal, dan ada versi tanpa foto untuk koneksi lambat.

## Sumber

Dibuka 21 Des 2026. Query: "cafe website design warm palette typography"; "coffee shop menu board
design contrast legibility"; "restaurant website design 2026 trends warm minimal".

- J-A-B Graphics — ukuran papan menu, skala font, dan jarak baca (layar 55 in ≈ 48 in; 1920px ≈
  40 px/in; huruf 2 in ≈ 80 px cap height; panel 18×24, 24×36 in; A1/A0):
  https://www.j-a-b.net/how-to-design-a-menu-board-for-a-coffee-shop-sizes-font-scale-and-reading-distance
- MenuHoster — desain papan menu kafe & menu digital (Hick's law, maks 2 font, kontras 4.5:1,
  kategori = teks terbesar, potong item daripada mengecilkan font):
  https://menuhoster.com/blog/how-to-design-a-coffee-shop-menu-board-and-digital-menu
- Block Agency — 16 contoh situs restoran 2026 (77% pelanggan memeriksa situs sebelum memutuskan;
  font ramah/bulat, serif elegan + sans bersih, latar susu dengan teks kontras tinggi):
  https://blockagency.co/blog/restaurant-website-design-examples
