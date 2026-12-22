# Batas tanpa GPU + kapan pindah ke API

VPS ini: Linux, **TANPA GPU** (tanpa CUDA, tanpa Vulkan). RAM ±16 GB, disk longgar.
Konsekuensi: model difusi berat **tidak** dijalankan di sini. Ditulis apa adanya — jangan mengarang.

## Yang TIDAK jalan tanpa GPU

| Kebutuhan | Alat berat | Kenapa tak jalan | Ganti dengan |
|---|---|---|---|
| Upscale neural foto | Real-ESRGAN | PyTorch; CPU puluhan detik/gambar | Pillow LANCZOS+Unsharp (lokal) atau API |
| Restore wajah | GFPGAN, CodeFormer | PyTorch + model besar | mesin ber-GPU / API edit Wiro/Leonardo |
| Relighting | IC-Light | latent diffusion, GPU | API generatif |
| Upscale via ncnn | realesrgan-ncnn-vulkan, Upscayl, waifu2x | butuh **Vulkan** (VPS tanpa GPU) | tidak dipakai |

## Yang TETAP jalan (CPU, lokal, gratis) — inilah jalur default

- **rembg** cutout neural (u2net/isnet) — 1,05 dtk/1280×720.
- **Pillow** resize/sharpen/EXIF/ICC/encode — sub-detik.
- **OpenCV** inpaint cacat kecil, GrabCut, PSNR — puluhan milidetik.
- **vtracer** vektorisasi — 0,03 dtk.
- **ffmpeg** urutan gambar↔video.

## Kapan pindah ke API

- Edit **generatif**: ganti latar/stil/isi ulang area besar, "buat mirip X", stiker transparan dari nol.
- Restore/upscale neural yang benar-benar dituntut kualitas sinematik.
- Urutan: **Wiro / Seedream 5.5 dulu**, **Leonardo cadangan** (402/403/limit).
  Skrip: `creative/wiro-seedream/scripts/wiro_image.py`, `.../leo_edit.py`. Kunci 0600 di `/root/.secrets/`.
- Sebut provider yang BENAR-BENAR dipakai di laporan (jangan klaim Leonardo kalau yang jalan Wiro).

## Definisi "terbukti jalan"

1. Perintah/pip benar-benar dijalankan di VPS ini; kegagalan ditulis apa adanya (mis. cv2 5.0 GAGAL memuat ESPCN_x4.pb).
2. Ada angka: waktu, ukuran sebelum→sesudah, sha256, dan metrik kualitas (PSNR/acutance) bila menyangkut "lebih tajam".
3. Berkas hasil dibuka ulang untuk verifikasi mode/ukuran/alpha.
4. Kalau tidak bisa diverifikasi, tulis **"belum diuji"** — bukan klaim.

## Temuan negatif yang sudah tercatat (jangan diulang)

- **OpenCV 5.0.0 DNN**: memuat `ESPCN_x4.pb` → `DepthToSpaceLayer: blocksize is required` (GAGAL).
  `cv2.dnn_superres` tidak ada di opencv-python-headless. Jalur super-res .pb belum terbukti di cv2 5.0.
- **IOPaint (Sanster)**: repo GitHub diarsipkan 2025-04-29; jangan jadikan fondasi pekerjaan baru.
- **WebP** pada JPEG terkompresi bisa **lebih besar** (167.637→181.870 B). Ukur sebelum tukar format.
