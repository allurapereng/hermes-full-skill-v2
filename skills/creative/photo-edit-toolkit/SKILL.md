---
name: photo-edit-toolkit
description: 'Use when retouching, cutting out, or upscaling photos.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Photo Edit Toolkit

Edit raster photos **offline** — cutout, retouch, upscale, inpaint, batch, format — with tools that are
installed and measured on this VPS. Tidak ada API berbayar di jalur inti; model neural hanya dipakai kalau
memang perlu (cutout/upscale), sisanya Pillow + OpenCV.

## When to Use

- User minta hapus background, ganti background, bikin PNG transparan, atau potong objek.
- User minta foto lebih tajam/besar, buang noise, perbaiki wajah blur, atau "upscale 2x/4x".
- User minta hilangkan objek/tulisan/watermark dari area foto (inpaint), atau tambal goresan.
- User minta konversi massal format/ukuran (JPG→WebP/AVIF, resize ribuan berkas, kompresi).
- User minta vektorisasi cutout/logo raster menjadi SVG (vtracer).
- BUKAN untuk membuat gambar dari nol (itu `comfyui`/`wiro-seedream`) dan bukan untuk merancang poster
  (itu `hermes-artifex`/`illustration-3d-master`); bukan untuk headshot bergaya yang menjaga wajah
  (itu `headshot-artist`).
- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.

## Alur kerja

1. Cek alat: `/root/hermes3d/venv/bin/python -c "import PIL,cv2,numpy,rembg,onnxruntime;print('ok')"`.
2. Pilih operasi: cutout (`rembg`), upscale (Pillow/neural), inpaint (OpenCV), format/batch (Pillow).
3. Baca EXIF orientation dulu (`ImageOps.exif_transpose`) sebelum crop/resize.
4. Simpan ke folder `out/`, jangan menimpa asli.
5. Ukur hasil: mode, ukuran, alpha extrema, PSNR, byte, waktu.
6. Laporkan angka; kalau belum diukur, tulis "belum diukur".

### 1. Cutout (rembg)

```bash
/root/hermes3d/venv/bin/rembg i -m u2net foto.jpg cutout.png
/root/hermes3d/venv/bin/rembg p -m u2net ./in ./out
```

Model: `u2net` 176 MB (default CPU), `isnet-general-use` ±170 MB, `birefnet-general` ±970 MB,
`bria-rmbg` 1,02 GB. Terukur 900×650: `u2net` 1,0 dtk setelah model tersimpan.
Gerbang cutout: mode `RGBA`, `alpha.getextrema() == (0, 255)`; `(255, 255)` = tidak memotong,
`(0, 0)` = semuanya terhapus.

### 2. Upscale (Pillow, tanpa GPU)

```python
from PIL import Image, ImageFilter
im = Image.open("foto.jpg").convert("RGB")
up = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
up = up.filter(ImageFilter.UnsharpMask(radius=1.6, percent=120, threshold=3))
up.save("foto-2x.jpg", quality=92, subsampling=0, optimize=True)
```

Terukur 900×650 → 1800×1300 dalam 0,14 dtk. `percent` > 150 = halo.

### 3. Inpaint (OpenCV)

```python
import cv2, numpy as np
img = cv2.imread("foto.jpg")
mask = np.zeros(img.shape[:2], np.uint8)
cv2.rectangle(mask, (300, 200), (450, 300), 255, -1)
out = cv2.inpaint(img, mask, 3, cv2.INPAINT_TELEA)
cv2.imwrite("inpaint.png", out)
print("psnr", cv2.PSNR(img, out))
```

Terukur mask 16.610 px → 0,03 dtk, PSNR 29,18 dB. Mask besar/tekstur rapat: Telea smear →
`cv2.INPAINT_NS` atau LaMa. IOPaint sudah diarsipkan jangan jadi fondasi baru.

## 4. Format, ukuran, metadata

```python
from PIL import Image, ImageOps
im = ImageOps.exif_transpose(Image.open("foto.jpg"))       # rotasi sesuai EXIF dulu
icc = im.info.get("icc_profile")                            # simpan profil warna
im.save("out.webp", quality=82, method=6, icc_profile=icc)
```

Fakta terukur yang sering mengejutkan: JPEG 167.637 B → WebP q82 **181.870 B** (lebih besar). WebP tidak
otomatis lebih kecil pada JPEG yang sudah dikompresi; ukur dulu, jangan menukar format sebagai "optimasi".

- EXIF orientation wajib diterapkan SEBELUM crop/resize, kalau tidak hasil bisa miring 90°.
- ICC profile: bandingkan `src.info.get("icc_profile") == out.info.get("icc_profile")`; kalau beda, warna bergeser.
- PNG transparan besar: `optimize=True` + `quantize` hanya kalau user menerima warna terbatas.

## 4b. Vektorisasi raster→SVG (vtracer — ditambah 2026-12-07)

```python
import vtracer
cfg = vtracer.Config(hierarchical="stacked", mode="spline",
                     filter_speckle=8, color_precision=6, corner_threshold=60, path_precision=3)
vtracer.convert_file("cutout.png", "cutout.svg", cfg)   # API 1.0.0: convert_file, bukan convert_image_to_svg_py
```

Terukur: cutout u2net → SVG **0,03 dtk**, 44.172 B, 53 `<path>`. Untuk logo/cut-line turunkan
`color_precision` (4–6); untuk foto penuh vektorisasi tidak masuk akal (SVG meledak). Potrace (MIT)
belum dipasang. Vektorisasi berguna untuk ikon/cut-line/stiker vektor, bukan pengganti foto.

## 5. Batch yang aman

1. Daftar berkas dulu, tulis ke `daftar.txt`, hitung `wc -l`.
2. Proses ke folder `out/`, **jangan menimpa asli**.
3. Setelah selesai, bandingkan jumlah: `find out -type f | wc -l` == jumlah input.
4. Satu kegagalan jangan menghentikan batch: `try/except` per berkas + tulis `gagal.txt`.

## Gerbang keras (jangan dilewati)

1. **Asli tidak ditimpa.** Semua keluaran ke folder terpisah.
2. **Klaim kualitas butuh angka.** PSNR/ukuran/waktu dicetak; tanpa angka tulis "belum diukur".
3. **Mode & ukuran diverifikasi** setelah simpan (buka ulang berkasnya, jangan percaya objek di memori).
4. **Alpha diperiksa** untuk cutout (lihat gerbang cutout).
5. **ICC/EXIF** disebut: diawetkan atau sengaja dibuang — jangan diam-diam hilang.

## Perintah verifikasi

```bash
/root/hermes3d/venv/bin/python - <<'PY'
from PIL import Image
im = Image.open("cutout.png")
print(im.mode, im.size, im.getchannel("A").getextrema() if im.mode == "RGBA" else "no alpha")
PY
/root/hermes3d/venv/bin/python -c "import PIL,cv2,numpy,rembg,onnxruntime;print('ok',PIL.__version__,cv2.__version__)"
```

## Jebakan

- Mask ber-blur dipakai sebagai batas keras → inpaint butuh 0/255; baca grayscale lalu
  `(mask > 127).astype("uint8") * 255`.
- Foto ber-EXIF orientation dipotong sebelum transpose → hasil miring 90°.
- Menukar JPEG ke WebP tanpa mengukur → bisa lebih besar (167.637 B → 181.870 B).
- Neural upscale di CPU bisa puluhan detik per gambar; ukur sebelum menjanjikan batch besar.
- Model neural mengunduh bobot ke `~/.rembg/models` (BRIA 1,02 GB) — hitung disk dulu.
- Lisensi: AGPL (Upscayl), GPL (darktable, RawTherapee, ComfyUI) membawa kewajiban distribusi;
  MIT/Apache/BSD (rembg, Real-ESRGAN, Pillow, OpenCV, LaMa) lebih aman untuk pipeline internal.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil).
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda
  (mis. cutout tanpa alpha harus ketahuan dari gerbang `alpha.getextrema()`).
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/danielgatis/rembg
- https://pillow.readthedocs.io/en/stable/
- https://github.com/opencv/opencv
- https://github.com/visioncortex/vtracer

## Detail references
- `references/sumber-repo.md` — repo sumber (bintang, lisensi, commit terakhir, status uji) untuk setiap alat di atas
- `references/pitfalls.md` — Pitfalls

## Rujukan lanjutan

- `references/1-cutout-hapus-background-rembg.md`
- `references/alat-terpasang-diukur-2026-12-07-di-vps-ini.md`
- `references/2-upscale-pertajam-pillow-tanpa-gpu.md`
- `references/3-inpaint-buang-objek-opencv.md`
- `references/alat-terpasang-terverifikasi-uji-ulang-2026-.md`
