## 1. Cutout / hapus background (rembg)

```bash
cd /root/hermes3d/cache/scratch
/root/hermes3d/venv/bin/rembg i -m u2net foto.jpg cutout.png
# batch satu folder:
/root/hermes3d/venv/bin/rembg p -m u2net ./in ./out
```

Pilihan model (ukuran unduhan pertama):

| `-m` | Unduhan | Pakai untuk |
|---|---|---|
| `u2net` | 176 MB | default CPU, batch cepat, rambut kasar |
| `isnet-general-use` | ±170 MB | objek umum, tepi lebih rapi |
| `birefnet-general` | ±970 MB | kualitas terbaik, lambat di CPU |
| `bria-rmbg` (default baru) | 1,02 GB | komersial-grade; jangan dipakai batch CPU tanpa perlu |

Ukuran nyata: 900×650 px dengan `u2net` → **3,5 dtk pada run pertama** (termasuk unduh 176 MB) dan
**1,0 dtk** setelah model tersimpan di `~/.rembg/models`. `bria-rmbg` → 25,9 dtk termasuk unduh 1,02 GB.
Output RGBA alpha 0–255; PNG hasil 585.063 B untuk 900×650.

API Python (kalau butuh alpha matting / mask saja):

```python
from rembg import remove, new_session
from PIL import Image
ses = new_session("u2net")
out = remove(Image.open("foto.jpg"), session=ses, post_process_mask=True)
out.save("cutout.png", optimize=True)
```

**Gerbang cutout:** mode harus `RGBA`; `alpha.getextrema() == (0, 255)`; kalau `(255, 255)` model gagal
(tidak ada yang dipotong), kalau `(0, 0)` semuanya terhapus — jangan kirim, ganti model.

