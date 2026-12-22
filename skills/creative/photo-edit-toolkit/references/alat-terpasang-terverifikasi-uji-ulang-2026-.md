## Alat terpasang & terverifikasi (uji ulang 2026-12-07 di VPS ini)

Baris di bawah = benar-benar dijalankan hari ini dengan `/root/hermes3d/venv/bin/python`, ada angka:

| Alat | Hasil uji nyata |
|---|---|
| rembg u2net | 1280×720 → **1,05 dtk** (model tersimpan), 113.699→29.990 B, RGBA alpha (0,255) |
| vtracer 1.0.0 | cutout → SVG **0,03 dtk**, 44.172 B, 53 `<path>` |
| Pillow 2x LANCZOS+Unsharp(1.6/120/3) | acutance **+47,7%** (1,386→2,048), PSNR 33,3 dB, ±1,0 dtk |
| OpenCV inpaint Telea r3 | mask 19.481 px → **0,026 dtk**, PSNR 31,95 dB |

Skrip batch siap pakai (upscale+sharpen+laporan metrik) sekarang ada di skill **`image-edit-arsenal`**
(`scripts/retouch_batch.py`); skill itu juga memuat peta alat + resep per tugas + batas tanpa GPU.
Skill ini tetap jalur tangan-pertama offline; `image-edit-arsenal` jalur keputusan + metrik.

