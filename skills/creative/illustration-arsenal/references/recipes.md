# Resep ilustrasi (flat-3D, editorial, ikon set, vektorisasi, konsistensi palet)

Angka di bawah = hasil uji nyata di VPS ini (7 Des 2026), bukan perkiraan.

## 1. Flat 3D bergaya (isometrik, solid color) — via Wiro lalu vektorkan

Prompt (terbukti, task 7599462): *"flat isometric 3D vector illustration of a cargo ship
with stacked containers at a port, clean solid colors, soft ambient occlusion shadows,
minimalist business style, plain white background, no text"*.

Alur:
1. `wiro_image.py gen --prompt "<resep di atas>" --aspect 1:1 --resolution 1k --out illo.png`
   → $0.028 · 19 s · PNG 1024×1024 (1,46 MiB, 118.524 warna).
2. `vectorize.py illo.png illo.svg --colors 16` → **11,9% ukuran PNG** (173,8 KiB),
   1466 path, 16 warna, 0,52 s. `--colors 8 --speckle 8` → **9%** (125 KiB), 698 path.
3. Vision memverifikasi hasil: ilustrasi kapal kontainer isometrik, ~10–12 warna solid.

Jurus prompt yang membuat vektorisasi bagus: **"solid colors", "minimal gradients",
"plain white background", "no text"**. Gradien & bayangan halus = ribuan warna = SVG membengkak.

## 2. Ilustrasi editorial / orang / adegan — aset jadi

1. `sources.py undraw search "team"` → salin URL `media` apa adanya.
2. `sources.py undraw get "<media-url>" ill.svg` (lisensi bebas, tanpa atribusi).
3. Recolor: ganti `fill` utama ke warna aksen halaman agar menyatu (lihat §5).
   unDraw default ungu `#6c63ff`; ganti ke palet kita, jangan biarkan default.

## 3. Ikon set konsisten (berita/kartu)

1. Pilih SATU set (jangan campur set): `material-symbols`, `mdi`, `tabler`, `solar`.
2. Cari: `sources.py iconify search "container"` (limit diabaikan <32 oleh API).
3. Ambil: `sources.py iconify get mdi/container out.svg`.
4. Samakan ukuran (viewBox 24) dan warna (ganti `currentColor` → aksen) sebelum diraster.
5. Untuk emoji penuh warna: `sources.py openmoji 1F680 rocket.svg` (72×72 viewBox).

## 4. Vektorisasi (raster → SVG asli) — angka terukur

Tool: `pip install vtracer` (binding Rust, wheel siap; terpasang di py3.14) dan
`pip install potracer` (potrace murni-python untuk biner).

| kasus | konfigurasi | hasil |
|---|---|---|
| **ilustrasi flat** (Wiro 1024², 118k warna) | `--colors 16` | 173,8 KiB = **12%**, 1466 path, 16 warna, 0,52 s |
| ilustrasi flat | `--colors 8 --speckle 8` | 125 KiB = **9%**, 698 path |
| **screenshot/mode P** (1280×720, 255 warna) | default warna | 406 KiB = **373%** (MEMBENGKAK!), 1119 path, 946 warna |
| screenshot → line-art | `--binary` | 20,7 KiB = **19%**, 137 path, 2 warna, 0,24 s |
| vtracer preset `poster` (gen-misil 1024²) | — | 1775 KiB, **4229 path** (terlalu berat) |

Aturan: **foto/gradien/screenshot JANGAN vektorkan** (bisa 3–4× lebih besar).
Untuk itu pakai `--colors 8..16` (flat) atau `--binary` (line-art). vtracer preset
`poster`/`photo` hanya cocok untuk material cetak, bukan aset web.

## 5. Konsistensi palet lintas aset

1. Tetapkan palet inti (mis. navy `#0C2A46`, merah `#C53417`, mustard `#E0B23A`,
   hijau `#1F6B3A`, biru `#3884BD`, krem `#F7F2E4`).
2. Untuk SVG: cari-ganti semua `fill="#..."` dan `stroke="#..."` ke palet (regex).
   `vectorize.py` sudah membatasi jumlah warna, jadi peta warna → palet tinggal sedikit.
3. Periksa kontras teks/blob ≥4,5:1 pada HASIL RENDER (bukan di desain).
4. Satu aksen per halaman; aksen hanya untuk satu jenis elemen.

## 6. Menyeragamkan ikon ke satu warna (shell)

```bash
# jadikan semua fill satu warna (mis. aksen merah-berita)
sed -i 's/fill="[^"]*"/fill="#C53417"/g' *.svg
```
