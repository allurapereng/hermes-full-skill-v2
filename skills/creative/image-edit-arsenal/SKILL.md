---
name: image-edit-arsenal
description: 'Use when editing photos: cutout, upscale, inpaint, vector.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Image Edit Arsenal — peta alat, resep per tugas, metrik nyata

"Arsenal" = daftar alat yang **benar-benar jalan di VPS ini** + resep per tugas + cara mengukur hasil.
Semua angka di bawah diukur pada 2026-12-07 dengan `/root/hermes3d/venv/bin/python` (CPU, tanpa GPU),
bukan dibaca dari README. Kalau sebuah alat belum diuji, ditulis "belum diuji" — jangan mengarang.

## When to Use

- User minta **hapus/ganti latar**, bikin PNG transparan, potong objek (cutout).
- User minta foto **lebih tajam/besar** ("upscale 2x/4x", "buang noise").
- User minta **perbaiki wajah** blur/tua, atau **inpaint** (hilangkan objek/tulisan/goresan).
- User minta **vektorisasi** (PNG → SVG/logo/cut-line).
- User minta **retouch massal** (ratusan file, satu resep, harus ada laporan angka).
**Bukan untuk:** membuat gambar dari nol → `creative/wiro-seedream`; merancang poster → `creative/hermes-artifex`;
  toolkit offline tangan-pertama ada di `creative/photo-edit-toolkit` (skill ini = peta keputusan + metrik + resep batch).

**Pemicu tambahan:**
- Ratusan file dengan satu resep dan butuh laporan angka (PSNR/acutance) per berkas.
- Vektorisasi logo/cut-line atau cutout PNG transparan yang alpha-nya harus utuh.

## Alur Kerja — urutan keputusan (jangan dibalik)

```
EDIT GENERATIF (ganti gaya, isi ulang area besar, "buat mirip X")  -> API: Wiro/Seedream dulu, Leonardo kedua
  skrip: /root/.hermes/skills/creative/wiro-seedream/scripts/wiro_image.py  (gen/edit)
         /root/.hermes/skills/creative/wiro-seedream/scripts/leo_edit.py    (cadangan)
  kunci 0600 di /root/.secrets/*.key — JANGAN pernah dicetak di chat/log/argumen.

EDIT DETERMINISTIK (cutout, resize, sharpen, inpaint cacat kecil, vektorisasi, batch)
  -> LOKAL di VPS ini, CPU, gratis, tanpa kirim foto klien ke pihak ketiga.

EDIT WAJAH berat / upscale neural nyata (Real-ESRGAN, GFPGAN, CodeFormer, IC-Light)
  -> TIDAK praktis di VPS ini (tanpa GPU; lihat "Yang gagal / batas").
     Pakai API Wiro/Leonardo, atau jalankan di mesin ber-GPU. Jangan janji ke user.
```

## Alat terverifikasi di VPS ini (diukur 2026-12-07)

Interpreter yang punya semua paket: **`/root/hermes3d/venv/bin/python`** (`python3` sistem tidak punya cv2/PIL).

| Alat | Versi | Fungsi | Uji nyata (hasil) |
|---|---|---|---|
| rembg + onnxruntime | 2.0.89 / 1.31.1 | cutout neural | **ya** — u2net 1280×720: **1,05 dtk** (model tersimpan), 113.699→29.990 B, mode RGBA, alpha (0,255) |
| vtracer (Rust) | 1.0.0 | vektorisasi raster→SVG | **ya** — 0,03 dtk, 44.172 B SVG, 53 `<path>`; pip hanya 1,2 MB |
| Pillow | 13.0.0 | resize, sharpen, EXIF/ICC, encode | **ya** — 2x LANCZOS+Unsharp(1,6/120/3): **1,0–1,1 dtk**/1280×720, acutance **+47,7%**, PSNR 33,3 dB |
| OpenCV (headless) | 5.0.0 | inpaint, GrabCut, PSNR | **ya** — Telea r3, mask 19.481 px: **0,026 dtk**, PSNR 31,95 dB |
| numpy | 2.5.4 | mask/dtype/metrik | **ya** |
| ffmpeg | 4.4.2 | urutan gambar↔video | ya |

Skrip siap pakai: **`scripts/retouch_batch.py`** (perbesar 2x + pertajam + lapor PSNR & acutance).
Terbukti jalan: 4 berkas batch (`4 ok, 0 gagal`, ±1,0 dtk/berkas) dan satu cutout RGBA (alpha tetap (0,255)).

## Yang gagal / batas tanpa GPU (ditulis apa adanya)

- **Model difusi berat tidak jalan tanpa GPU.** Real-ESRGAN (xinntao, BSD-3), GFPGAN, CodeFormer,
  IC-Light (Apache-2.0) berbasis PyTorch; torch belum terpasang dan install CPU-only berat, inference lama.
  Status di skill lama: "belum (butuh GPU agar praktis)". Tetap begitu.
- **`realesrgan-ncnn-vulkan` / Upscayl butuh GPU Vulkan** — VPS ini tanpa Vulkan → tidak bisa.
- **OpenCV 5.0.0 DNN GAGAL memuat ESPCN_x4.pb** (`DepthToSpaceLayer: blocksize is required`) saat uji
  2026-12-07; model super-res TF `.pb` (ESPCN/EDSR) belum terbukti di cv2 5.0. kontrib `cv2.dnn_superres`
  tidak ikut di opencv-python-headless. Jangan mengandalkan jalur ini tanpa uji ulang.
- Belum terpasang: ImageMagick, exiftool, libvips, potrace, darktable/RawTherapee. Jangan menulis perintah
  yang memanggilnya tanpa memasang dulu.

## Lisensi (ringkas — detail di references/alat-dan-lisensi.md)

MIT/Apache/BSD aman untuk pipeline internal: **rembg (MIT), Pillow, OpenCV, vtracer (MIT), Real-ESRGAN (BSD-3),
LaMa (Apache-2.0), IC-Light (Apache-2.0)**. Hati-hati: **Upscayl (AGPL-3.0)**, **darktable/RawTherapee (GPL-3.0)**
membawa kewajiban distribusi; bobot model `briaai/RMBG-1.4` non-komersial — jangan dipakai untuk produk klien.

## Gerbang keras (jangan dilewati)

1. **Asli tidak ditimpa.** Semua keluaran ke folder terpisah.
2. **Klaim kualitas butuh angka.** Cetak PSNR/acutance/ukuran/waktu; tanpa angka tulis "belum diukur".
3. **Buka ulang berkas hasil** untuk verifikasi mode/ukuran/alpha — jangan percaya objek di memori.
4. **Alpha diperiksa** untuk tiap cutout (lihat gerbang cutout).
5. **ICC/EXIF** disebut: diawetkan atau sengaja dibuang.
6. **Jangan kirim foto ke API** kalau user minta proses lokal/privat — sebutkan bahwa cutout/inpaint lokal tetap lokal.

## Jebakan

- **GEJALA** `ModuleNotFoundError: No module named 'filetype'` saat `rembg i`. **OBAT** `pip install "rembg[cli]"`
  (extra `cli`, bukan paket inti).
- **GEJALA** `python3: No module named cv2` / `PIL`. **OBAT** pakai `/root/hermes3d/venv/bin/python`, bukan `python3`.
- **GEJALA** cutout pertama menggantung lama. **OBAT** model default `bria-rmbg` 1,02 GB; pakai `-m u2net`,
  unduh sekali, model tersimpan di `~/.rembg/models`.
- **GEJALA** acutance terlihat "turun" padahal lebih tajam. **OBAT** metrik tepi **tidak sebanding antar resolusi** —
  bandingkan pada resolusi sama (LANCZOS-2x vs sharpen-2x), bukan sumber vs 2x.
- **GEJALA** hasil upscale "tajam" tapi halo. **OBAT** `UnsharpMask percent ≤ 150`, radius ≤ 2; turunkan kalau halo.
- **GEJALA** inpaint berkabut di area besar. **OBAT** Telea hanya untuk cacat <5% area; besar → LaMa/API.
- **GEJALA** warna berubah setelah resize/konversi. **OBAT** `ImageOps.exif_transpose` + bawa `icc_profile`.
- **GEJALA** `pip install vtracer` lalu `AttributeError: convert_image_to_svg_py`. **OBAT** API vtracer 1.0.0
  adalah `convert_file(in,out,Config(...))` — bukan `convert_image_to_svg_py`.

## Indeks berkas pendukung

- `references/alat-dan-lisensi.md` — tabel alat: repo, lisensi, status uji, catatan pemilihan.
- `references/resep-per-tugas.md` — resep konkret per tugas (kode siap tempel + angka acuan).
- `references/batas-cpu-api.md` — batas tanpa GPU + kapan pindah ke API Wiro/Leonardo.
- `scripts/retouch_batch.py` — **TERVERIFIKASI jalan** (upscale+sharpen+laporan PSNR/acutance).

## Perintah

```bash
/root/hermes3d/venv/bin/python -c "import PIL, cv2, numpy; print(PIL.__version__, cv2.__version__)"
/root/hermes3d/venv/bin/python scripts/retouch_batch.py --in ./in --scale 2 --out ./out --quality 92
/root/hermes3d/venv/bin/python scripts/retouch_batch.py --in cutout.png --out hasil/ --alpha
/root/hermes3d/venv/bin/python -c "from rembg import remove; print('rembg ok')"
/root/hermes3d/venv/bin/python -c "import vtracer; print('vtracer ok')"
du -sh out/ && ls out/ | wc -l
```

## Sumber

- https://github.com/danielgatis/rembg
- https://github.com/visioncortex/vtracer
- https://github.com/opencv/opencv
- https://github.com/Sanster/IOPaint

## Verifikasi

- Jalankan `scripts/retouch_batch.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/resep-per-tugas-2.md` — Resep per tugas
