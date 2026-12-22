## 2. Upscale + pertajam (Pillow, tanpa GPU)

```python
from PIL import Image, ImageFilter
im = Image.open("foto.jpg").convert("RGB")
up = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
up = up.filter(ImageFilter.UnsharpMask(radius=1.6, percent=120, threshold=3))
up.save("foto-2x.jpg", quality=92, subsampling=0, optimize=True)
```

Terukur: 900×650 (167.637 B) → 1800×1300 (1.107.177 B) dalam **0,14 dtk**. Unsharp berlebihan
menghasilkan halo — kalau `percent` > 150, turunkan.

Upscale neural (wajah/tekstur, butuh GPU agar praktis) — **belum diuji di VPS ini**:

- `Real-ESRGAN` (xinntao/Real-ESRGAN, BSD-3-Clause) — `python inference_realesrgan.py -n RealESRGAN_x4plus -i in -o out`
- `GFPGAN` (TencentARC/GFPGAN) untuk wajah, `CodeFormer` untuk wajah berat.

Jangan klaim "4x lebih tajam" tanpa angka; sebutkan resolusi akhir dan waktu prosesnya.

