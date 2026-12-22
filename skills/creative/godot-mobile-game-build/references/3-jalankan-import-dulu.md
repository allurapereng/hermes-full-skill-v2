## 3. JALANKAN — `--import` dulu

```bash
godot --headless --path game --import
```

**Ini langkah yang paling sering kelewat.** Cache nama kelas global hidup di
`game/.godot/` (`global_script_class_cache.cfg`); kalau folder itu tidak ada —
mis. karena kamu menghapusnya agar pohon "bersih" — runtime langsung gagal:

```
SCRIPT ERROR: Parse Error: Could not find type "CityLayout" in the current scope.
```

Skripnya **tidak salah**; yang belum ada hanya cache import. Buka lewat editor
(import otomatis) atau jalankan perintah `--import` di atas sekali.

**Konsekuensi deliverable:** ikutkan `.godot/` (ukurannya kecil, ~6 MB untuk
proyek kota penuh) supaya `godot --path game` jalan di hasil ekstrak, **dan**
tulis perintah `--import` di README untuk yang membangun dengan versi engine
berbeda. Verifikasi dua-duanya: jalan dingin dari pohon yang dikirim, dan
regenerasi setelah `.godot` dihapus.

