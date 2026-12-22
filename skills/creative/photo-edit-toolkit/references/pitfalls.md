# Pitfalls

## Pitfalls

- **GEJALA** `ModuleNotFoundError: No module named 'filetype'` saat `rembg i`.
  **OBAT** `pip install "rembg[cli]"` (extra `cli`, bukan paket inti).
- **GEJALA** cutout pertama menggantung lama sekali. **OBAT** model default `bria-rmbg` 1,02 GB; pakai
  `-m u2net` untuk batch, unduh model sekali dengan `rembg d u2net`.
- **GEJALA** hasil upscale "tajam" tapi bergerigi/halo. **OBAT** `UnsharpMask(percent=120)` maksimal, radius
  ≤ 2; turunkan kalau ada halo di tepi kontras tinggi.
- **GEJALA** inpaint menghasilkan kabut di area besar. **OBAT** Telea hanya untuk cacat kecil (<5% area); area
  besar → LaMa, atau minta user menyediakan foto area sekitar.
- **GEJALA** warna berubah setelah resize/konversi. **OBAT** `ImageOps.exif_transpose` + bawa `icc_profile`.
- **GEJALA** `python3: No module named cv2`. **OBAT** pakai `/root/hermes3d/venv/bin/python`, bukan `python3`.
- **GEJALA** `pip install vtracer` lalu `AttributeError: convert_image_to_svg_py`. **OBAT** API vtracer 1.0.0 =
  `vtracer.convert_file(in, out, vtracer.Config(...))`; `convert_image_to_svg_py` tidak ada di wheel ini.
- **GEJALA** upscale neural via OpenCV DNN gagal memuat model `.pb`. **OBAT** di cv2 5.0.0 uji 2026-12-07
  `ESPCN_x4.pb` ditolak (`DepthToSpaceLayer: blocksize is required`); `cv2.dnn_superres` tidak ikut di
  opencv-python-headless. Jalur super-res `.pb` belum terbukti — pakai Pillow atau mesin ber-GPU.
- **GEJALA** acutance "turun" padahal gambar lebih tajam. **OBAT** metrik tepi **tidak sebanding antar resolusi**;
  bandingkan LANCZOS-2x vs sharpened-2x (resolusi sama), bukan sumber vs 2x.

