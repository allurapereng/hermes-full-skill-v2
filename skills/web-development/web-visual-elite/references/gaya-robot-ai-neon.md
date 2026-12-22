# Gaya "robot AI agent" (gelap neon) — untuk situs produk/brand operator

Dipakai saat briefnya berbunyi "keren seperti agent AI robotik", "modern simple", "banyak warna", "seperti hidup",
atau saat halaman itu menjual produk kita (katalog, beranda produk, panel demo). Ini gaya yang DITERIMA dua kali
untuk `data-bot.my.id` (beranda + katalog) — kebalikan dari resep editorial krem/serif yang dipakai untuk halaman
berita.

## Kapan gaya mana

| Brief | Gaya |
|---|---|
| Berita/editorial/data harian | kertas krem + serif Didone (resep juara news) |
| Produk, brand, agen AI, "keren/modern/robotik" | **gelap neon** (berkas ini) |
| "jangan kuno", "kekinian", "seperti startup" | **gelap neon** |

Operator menyebut gaya krem/serif/kolom koran **"kuno"** untuk halaman produk — jangan kirim gaya editorial saat
briefnya minta modern.

## Token warna (satu palet, dipakai konsisten)

```
--bg #05060d   --panel rgba(255,255,255,.035)   --line rgba(255,255,255,.10)
--txt #eaf0ff  --muted #9aa7c7  --faint #6b7699   (deskripsi kartu jangan lebih redup dari #bcc7e4)
--cyan #00e5ff  --blue #3b82f6  --violet #8b5cf6  --pink #ff4ecd  --lime #a6ff00  --amber #ffb020
--grad linear-gradient(100deg,#00e5ff,#3b82f6 28%,#8b5cf6 52%,#ff4ecd 76%,#ffb020)
```
Judul = teks gradien berjalan (`background-clip:text` + `background-size:250%` + keyframes `geser`);
angka/statistik = angka besar bergradien; badge kategori = warna berbeda per kelas.

## Lapisan latar (urutan: aurora → rajut → konten)

1. `.aurora` = wadah `position:fixed;inset:0;overflow:hidden;contain:paint` berisi 3–4 blob
   `radial-gradient` + `mix-blend-mode:screen` + `filter:blur(70px)` per blob, animasi `melayang` 22–24 dtk
   dengan `animation-delay` berbeda.
2. `.rajut` = grid 54 px `mask-image:radial-gradient(...)`, opacity ~0,18.
3. Partikel canvas 40–60 titik, warna bergantian dari palet, naik pelan (`requestAnimationFrame`).
   Lebih murah daripada library apa pun dan tetap "hidup" saat direkam.

**Jebakan keras:** blob dengan `inset:-20vmax` di wadah `fixed` TIDAK terklip dan menambah lebar dokumen
(terukur 50 px luber di 390 px) meski `body{overflow-x:hidden}`. Klip di wadah + `html{overflow-x:clip}`,
lalu buktikan `scrollWidth-clientWidth == 0`.

## Robot SVG yang terasa hidup (tanpa aset luar, satu berkas)

Elemen minimum yang membuatnya "bernyawa" — semua CSS/SVG, 0 byte gambar:
- **mata mengikuti kursor** (JS `mousemove`/`touchmove` menggeser `cx`/`cy` pupil) + **kelopak berkedip**
  (`<animate attributeName="r" keyTimes="0;.86;.9;1">`);
- **antena berdenyut** (r + opacity), **reaktor dada** `radialGradient` berdenyut, **mulut bergerak** (4 batang
  yang tingginya beranimasi beda durasi = efek bicara);
- badan mengapung (keyframes `mengapung` translateY ±13–16 px) dan **cincin orbit putus-putus** + 2 titik
  mengelilinginya (`animateTransform rotate`) — ringkas saja rx≈132 agar tidak mendekati kolom teks;
- `prefers-reduced-motion: reduce` mematikan semua animasi (wajib, kalau tidak screenshot bisa menangkap kosong).

Latar belakang robot diberi halo `radial-gradient` di wadahnya supaya tidak terlihat "terapung" sendirian.

## Komposisi halaman yang diterima

- Header lengket: merek (ikon robot kecil + nama + subjudul), menu teks, satu tombol gradien.
- Hero dua kolom (teks kiri, robot kanan) + **pita statistik 4 kotak** berisi angka nyata (jumlah produk,
  harga termurah, jumlah rantai, jumlah terindeks) — bukan slogan.
- Kartu fitur/kategori: kaca gelap, radius 18, garis gradien muncul saat hover (`mask-composite`), ikon SVG
  garis tipis 22 px.
- Halaman katalog/toko: kotak pencarian besar + chip kategori berhitung + saring harga + urut + penghitung hasil
  + kartu produk (nama mono, badge kategori berwarna, harga besar, 3 baris deskripsi, chip parameter, tombol
  aksi) + panel detail dengan perintah curl siap salin.

## Bahasa & aksesibilitas

- Label/tombol **bahasa Indonesia** konsisten ("Lihat & salin", "Demo gratis", "Buka endpoint", "mulai dari").
- Tombol aksi ≥ 38 px tinggi; di kolom sempit biarkan melebar penuh.
- Deskripsi kartu jangan lebih redup dari `#bcc7e4` (di bawah itu sulit dibaca di monitor gelap).

## Verifikasi (wajib sebelum lapor)

`shot_halaman.py` (di `web-build-ship`) di 1440 px **dan** 390 px: luber 0, galat konsol 0, canvas/robot ada.
Kirim kedua PNG ke chat (`MEDIA:`) dan sebut angkanya; operator menilai dari gambar, lalu minta revisi bertahap
sampai puas.
