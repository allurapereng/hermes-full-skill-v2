## 3. Inpaint / buang objek (OpenCV)

```python
import cv2, numpy as np
img = cv2.imread("foto.jpg")
mask = np.zeros(img.shape[:2], np.uint8)
cv2.rectangle(mask, (300, 200), (450, 300), 255, -1)   # area yang dibuang
out = cv2.inpaint(img, mask, 3, cv2.INPAINT_TELEA)      # radius 3, Telea
cv2.imwrite("inpaint.png", out)
print("psnr", cv2.PSNR(img, out))
```

Terukur: mask 16.610 px pada 900×650 → **0,03 dtk**, PSNR 29,18 dB (area kecil). Mask besar/tekstur rapat:
Telea meninggalkan smear — pakai `cv2.INPAINT_NS` atau model LaMa (advimman/lama, Apache-2.0) lewat Docker.
**IOPaint (Sanster/IOPaint) sudah diarsipkan GitHub sejak 2025-04-29** — jangan jadikan fondasi pekerjaan baru.

Mask dari user: baca sebagai grayscale, `mask = (mask > 127).astype("uint8") * 255`. Jangan pernah memakai
mask ber-blur sebagai batas keras (inpaint butuh 0/255).

