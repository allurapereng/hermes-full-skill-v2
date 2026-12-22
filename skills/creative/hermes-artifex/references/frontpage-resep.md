# Resep frontpage 30+ cerita (Pillow, tanpa dependensi luar)

Tujuan: menutup jarak dengan pemenang (35 cerita / 9 region / 14 bidang) tanpa kehilangan keterbacaan.

## Kanvas
- 1600×2000 px (portrait) atau 2000×1600 (landscape). >1400 px sisi panjang agar teks terbaca.
- Margin luar 48 px, gutter 20 px, grid 12 kolom.

## Zona (atas → bawah)
1. **Masthead** (tinggi 190 px): nama karya KAPITAL + tanggal penuh + `<Hari>`; garis tebal 6 px di bawah.
2. **Ringkasan angka** (60 px): `N DATED STORIES · M REGIONS · K FIELDS` — angka harus sama dengan isi gambar.
3. **Hero** (tinggi 520 px): satu cerita terbesar + ilustrasi/hero image (bukan ikon), judul 54–64 px, isi 24 px.
4. **Grid utama** (3 kolom × 6 baris = 18 cerita): tiap sel judul 26–30 px, isi 18 px, tag kategori + lokasi 14 px.
5. **Brief** (2 kolom × 8 butir = 16 cerita pendek): 16–18 px, satu baris per butir, lokasi di depan.
6. **Footer**: sumber + `reported <tanggal>` 14 px abu.

## Tipografi & palet
- Pasangan font: serif tebal untuk masthead/judul, sans untuk isi (mis. DejaVuSerif-Bold + DejaVuSans).
- Palet: dasar putih (#FFFFFF) / tinta (#111111), satu aksen per kategori (maks 6 warna), abu (#6B7280) untuk meta.
- Kontras teks ≥ 7:1 untuk judul, ≥ 4,5:1 untuk isi.

## Aturan isi
- Setiap item: `LOKASI · KATEGORI · HEADLINE · satu kalimat isi`.
- Semua item bertanggal (tanggal sama = hari itu) dan wajib nyata dari umpan berita hari itu.
- Hitung ulang: jumlah headline harus sama dengan N di ringkasan dan N di judul.

## Iterasi wajib
1. Render v1 → ukur metrik (`scripts/analisis_karya.py`) → nilai rubrik 10 komponen.
2. Ubah **satu** variabel (mis. cerita 24 → 32), render v2, bandingkan skor.
3. Simpan hasil ke `references/pelajaran-visual.md`.
