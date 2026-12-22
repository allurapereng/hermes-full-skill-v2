## Alat & sumber terverifikasi (7 Des 2026 — lihat juga skill `illustration-arsenal`)

- **Vektorisasi PNG→SVG**: `pip install vtracer` (Rust, jalan di py3.14). Uji nyata pada ilustrasi flat
  Wiro 1024²: `--colors 16` → SVG **12%** ukuran PNG (1466 path, 16 warna, 0,5 s); `--colors 8` → **9%**.
  Foto/gradien MEMBENGKAK (screenshot 1280×720 mode-P → **373%**, 946 warna) — jangan vektorkan foto.
- **Aset vektor gratis**: Iconify API (**289 set** ikon terverifikasi), OpenMoji (emoji SVG, CC BY-SA 4.0),
  unDraw (ilustrasi, tanpa atribusi), SVGRepo. Pengambil siap pakai:
  `creative/illustration-arsenal/scripts/sources.py`. Ilustrasi orisinal **flat-3D**:
  Wiro/Seedream 5.5 ($0.028, 19 s) dengan prompt "solid colors, minimal gradients, plain white background, no text".
- Alur maksimum: Wiro (flat-3D) → `vectorize.py --colors 8..16` → SVG asli → raster-ulang → `vision`.

Pelajaran baru (uji 7 Des):
- Ilustrasi bergaya "3D" tetap tajam bila gradiennya minim → vektorkan, lalu verifikasi dengan `vision`
  setelah raster-ulang 300 px (jangan percaya angka vision).
- vtracer preset `poster`/`photo` **bukan** untuk aset web: 4229 path pada 1024² (terlalu berat);
  pakai `mode=polygon, hierarchical=cutout`.

