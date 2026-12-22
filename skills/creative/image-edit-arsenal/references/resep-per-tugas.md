# Resep per tugas (kode siap tempel + angka acuan)

Semua contoh pakai **`/root/hermes3d/venv/bin/python`** (`python3` sistem tanpa cv2/PIL).
Angka acuan = hasil terukur 2026-12-07 di VPS ini. Asli **tidak pernah** ditimpa.

## 1. Hapus latar (cutout)

```bash
cd /root/.hermes/cache/scratch
/root/hermes3d/venv/bin/rembg i -m u2net foto.jpg cutout.png     # satu berkas
/root/hermes3d/venv/bin/rembg p -m u2net ./in ./out              # batch folder
# unduh model sekali supaya run pertama tidak lambat:
/root/hermes3d/venv/bin/rembg d u2net
```

API Python (butuh mask saja / alpha matting):

```python
from rembg import remove, new_session
from PIL import Image
ses = new_session("u2net")
out = remove(Image.open("foto.jpg"), session=ses, post_process_mask=True)
out.save("cutout.png", optimize=True)
print(out.mode, out.getchannel("A").getextrema())   # harus RGBA, (0,255)
```

Acuan: u2net 1280×720 → **1,05 dtk** (model tersimpan) / ±1,8 dtk run pertama; 113.699→29.990 B.
Gerbang: `RGBA` & alpha `(0,255)`. `(255,255)`=tak ada yang dipotong; `(0,0)`=semua terhapus → ganti model.

## 2. Perbesar + pertajam (CPU, tanpa GPU)

```python
from PIL import Image, ImageFilter
im = Image.open("foto.jpg").convert("RGB")
up = im.resize((im.width*2, im.height*2), Image.LANCZOS)
up = up.filter(ImageFilter.UnsharpMask(radius=1.6, percent=120, threshold=3))
up.save("foto-2x.jpg", quality=92, subsampling=0, optimize=True)
```

Acuan: 1280×720 → 2560×1440, acutance **+47,7%** (1,386→2,048), PSNR 33,3 dB, ±1,0 dtk.
`percent > 150` → halo. Untuk batch + laporan angka: `scripts/retouch_batch.py`.

## 3. Perbaiki wajah (blur/tua)

**Tidak praktis di VPS ini (butuh GPU).** GFPGAN / CodeFormer / Real-ESRGAN = PyTorch. Pilihan:
(a) jalankan di mesin ber-GPU; (b) API Wiro/Leonardo edit dengan prompt "restore this face, keep identity".
Jangan mengklaim bisa merestorasi wajah di CPU VPS ini tanpa bukti.

## 4. Inpaint / buang objek (cacat kecil)

```python
import cv2, numpy as np
img = cv2.imread("foto.jpg")
mask = np.zeros(img.shape[:2], np.uint8)
cv2.rectangle(mask, (200,120), (360,240), 255, -1)        # 0/255 keras, jangan blur
out = cv2.inpaint(img, mask, 3, cv2.INPAINT_TELEA)         # atau cv2.INPAINT_NS
cv2.imwrite("inpaint.png", out)
print("psnr", cv2.PSNR(img, out))
```

Acuan: mask 19.481 px pada 1280×720 → **0,026 dtk**, PSNR 31,95 dB.
Mask dari user: `mask = (mask > 127).astype("uint8") * 255`. Area besar/tekstur rapat → LaMa atau API generatif.

## 5. Vektorisasi (raster → SVG)

```python
import vtracer
cfg = vtracer.Config(hierarchical="stacked", mode="spline",
                     filter_speckle=8, color_precision=6,
                     corner_threshold=60, path_precision=3)
vtracer.convert_file("cutout.png", "cutout.svg", cfg)   # API 1.0.0: convert_file, BUKAN convert_image_to_svg_py
```

Acuan: 44.172 B SVG, 53 `<path>`, **0,03 dtk**. Untuk logo/cut-line: turunkan `color_precision` (4–6),
naikkan `filter_speckle`. Untuk foto penuh vektorisasi tidak masuk akal (ukuran SVG meledak).

## 6. Retouch batch (resep paling sering)

```bash
/root/hermes3d/venv/bin/python scripts/retouch_batch.py \
    --in ./in --out ./out --scale 2 --quality 92 --report report.json
# PNG transparan (cutout):
/root/hermes3d/venv/bin/python scripts/retouch_batch.py --in cutout.png --out out/ --alpha
```

Terbukti: 4 berkas → `4 ok, 0 gagal`, ±1,0 dtk/berkas, alpha tetap (0,255). Laporan JSON memuat
bytes/sebelum-sesudah, acutance (lanczos vs sharpened), PSNR, waktu, sha256.

## 7. Format, ukuran, metadata

```python
from PIL import Image, ImageOps
im = ImageOps.exif_transpose(Image.open("foto.jpg"))   # terapkan EXIF SEBELUM crop/resize
icc = im.info.get("icc_profile")
im.save("out.webp", quality=82, method=6, icc_profile=icc)
```

Fakta terukur: JPEG 167.637 B → WebP q82 **181.870 B** (lebih besar!). WebP tidak otomatis lebih kecil
pada JPEG yang sudah dikompresi — ukur dulu, jangan tukar format sebagai "optimasi".
