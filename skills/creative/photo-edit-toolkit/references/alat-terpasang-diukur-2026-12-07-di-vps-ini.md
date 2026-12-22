## Alat terpasang (diukur 2026-12-07 di VPS ini)

| Alat | Versi | Catatan |
|---|---|---|
| Pillow | 13.0.0 | resize, sharpen, EXIF, ICC, WebP/AVIF encode |
| OpenCV (headless) | 5.0.0.93 | inpaint, GrabCut, morfologi, PSNR |
| numpy | 2.5.4 | mask/dtype |
| rembg + onnxruntime | 2.0.89 / 1.31.1 | cutout neural, CPU |
| ffmpeg | 4.4.2 | urutan gambar ↔ video, warna/scale |
| vtracer | 1.0.0 | vektorisasi raster→SVG (pip 1,2 MB, install 0,75 dtk) — ditambah 2026-12-07 |

Interpreter yang punya semua paket di atas: **`/root/hermes3d/venv/bin/python`**.
`python3` sistem TIDAK punya cv2/PIL — jangan pakai untuk skill ini.

Kalau venv hilang, buat ulang (sekali, ±1 menit + unduhan model):

```bash
/root/.hermes/tools/python-3.14.7+20260901-linux-x64/bin/python3 -m venv --system-site-packages /root/hermes3d/venv
/root/hermes3d/venv/bin/pip install "rembg[cli]" onnxruntime trimesh fast-simplification
```

Tidak terpasang di VPS ini: ImageMagick, exiftool, jpegtran, cjxl, avifenc. Jangan menulis perintah yang
memanggilnya tanpa memasang dulu.

