---
name: retro-16bit-engine
description: 'Use when building 16-bit pixel scenes or sprite sheets.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# RETRO 16-BIT ENGINE — kanvas 256×224, palet terbatas, dithering, integer scale

Untuk menghasilkan scene/sprite bergaya SNES–Genesis yang **benar** secara teknis (bukan filter
"pixelate" pada gambar modern).

## When to Use

- Membuat screenshot/art game bergaya 16-bit untuk bounty make.fun.
- Butuh sprite sheet, tileset, atau background parallax yang konsisten palet.
- Ingin bukti teknis: jumlah warna, integer scaling, dithering terdeteksi.

- Bukan untuk: ilustrasi vektor/editorial (`illustration-arsenal`, `editorial-illustration`), mockup UI (`sketch`), atau render 3D/GLB (`blender-modeler`); skill ini hanya kanvas piksel 2D.

## Fakta terukur dari harness sendiri (`scripts/scene16.py`)

```
kanvas internal 256×224 → output 1280×1120 NEAREST ×5
warna unik 28 (palet 34) · integer scale 57.344/57.344 blok 5×5 seragam (100%)
dithering 77/90 baris langit memuat campuran warna
penilaian vision (standar SNES): 6/10 — "kompeten tapi belum dipoles"
```

**Cacat yang disebut vision, dan itu benar:**
1. Dithering 4×4 penuh terlihat seperti grid; SNES memakai dither hanya di zona transisi.
   → perbaikan yang sudah diterapkan: dither hanya bila f∈(0,25…0,75), sisanya warna solid.
2. Tanah datar & berulang → butuh 3–5 varian tile 16×16 + objek (batu, semak, pagar) + bayangan.
3. Sprite 16×20 terlalu sederhana → `scripts/sprite16.py` sudah membuat 24×32 prosedural:
   3 shade + outline 1 px + rim light + 4 frame jalan + 1 idle. Terukur: 11 warna/frame,
   siluet 30/32 px, integer ×6 100%. Vision: **7/10 → 8/10** setelah kaki dibuat 3 segmen
   (paha–betis–cakar) dan idle disejajarkan ke baseline frame 0.
   Cacat yang **belum** tertutup: bayangan tanah di bawah sprite (tanpa itu karakter terlihat melayang).

## Hukum teknis (jangan dilanggar)

- **Integer scale saja.** NEAREST ×3/×4/×5; tidak ada bilinear/antialias (kecuali untuk foto, bukan pixel art).
- **Palet ≤64 warna** untuk seluruh scene; sprite ≤16 warna. Tulis palet di satu tabel, jangan hardcode RGB.
- **Font bitmap 3×5 atau 5×7**, kelipatan integer; jangan font sistem.
- **Parallax 3–5 layer**, makin jauh makin gelap & kurang kontras (atmospheric perspective).
- **Dithering** hanya di transisi (Bayer 4×4 dengan zona), bukan di seluruh gradien.
- Verifikasi wajib: (`warna unik`, `blok integer seragam`, `baris dither`) — kalau tidak dicetak, jangan klaim 16-bit.

## Alur kerja

1. Tentukan resolusi internal (SNES 256×224 / Genesis 320×224) dan skala keluaran.
2. Susun palet (langit 8–10, gunung 6, tanah 6, aksen 3–4, ink 2, putih 2).
3. Background: gradien ber-zona + dither + 3 ridge parallax + awan blok.
4. Ground: tile 16×16 bervariasi (minimal 3 pola) + objek + bayangan di bawah sprite.
5. Sprite: 24×32, outline ink, 3 shade, mata 1–2 px, 4 frame jalan (kontak–angkat–lewat–angkat).
6. HUD: bitmap font, skor kiri atas, waktu kanan atas, bar nyawa bila perlu.
7. Render → ukur 3 metrik → kalau skor vision <8, kerjakan cacat yang disebut, bukan menambah elemen.

## Perintah

```bash
python3 scripts/scene16.py /tmp/scene16.png
# cetak: kanvas, warna unik, integer scale %, baris dither, ukuran berkas
# contoh keluaran: 256×224 → 1280×1120 (NEAREST ×5), 28 warna (palet 34), 100.0% blok 5×5, dither 77/90 baris
```

```bash
python3 scripts/sprite16.py /tmp/sprite16-sheet.png
# sheet 720×192 (5 frame 24×32 @ ×6), 11 warna/frame (palet 13), siluet 30/32 px, integer 100.0%
```

```bash
file /tmp/sprite16-sheet.png
python3 -c "from PIL import Image; im=Image.open('/tmp/sprite16-sheet.png'); print(im.size, im.mode, len(im.getcolors(4096) or []))"
```

`scene16.py` dan `sprite16.py` mencetak metrik ke stdout dan exit 0; metrik itu yang dipakai sebagai bukti, bukan perkiraan. `sprite16.py` menerima path keluaran sebagai argumen pertama (default `/tmp/sprite16-sheet.png`).

## Kesalahan mahal

- Menyebut "16-bit" padahal hanya memperbesar gambar 8-bit dengan NEAREST (palet & dither tidak ada).
- Dither 4×4 di seluruh langit → pola grid yang justru membuat gambar terlihat murah.
- Sprite 16×16 tanpa outline → hilang di latar sibuk.
- Skala non-integer (×2,5) → piksel tidak rata, terbaca sebagai blur.
- Sprite tanpa bayangan tanah → terbaca melayang walau outline & shading sudah benar (vision 8/10 menunjuk ini).
- Kaki 1 segmen (garis lurus) → animasi terlihat "peg leg"; minimal 3 segmen + 3 jari.
- Memakai path default `/tmp/sprite16-sheet.png` lalu mengira berkas hilang; selalu beri argumen keluaran.
- Klaim "palet ≤64" tanpa menghitung: `getcolors()` bisa mengembalikan >64 karena warna hasil kompresi PNG.

## Verifikasi

- Jalankan `scripts/scene16.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://en.wikipedia.org/wiki/Ordered_dithering — Bayer 4×4 dan kapan dither dipakai.
- https://en.wikipedia.org/wiki/Pixel_art — batas palet, resolusi internal, dan integer scaling.
- https://en.wikipedia.org/wiki/Super_Nintendo_Entertainment_System — spesifikasi 256×224 / 15-bit warna.
- https://lospec.com/palette-list — palet terbatas siap pakai (SNES/Genesis).
