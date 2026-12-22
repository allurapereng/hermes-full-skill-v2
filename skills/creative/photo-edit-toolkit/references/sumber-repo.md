# Sumber repo — photo editing

Diverifikasi lewat GitHub REST API (`/repos/<owner>/<repo>`) pada **2026-12-07**. Kolom "uji" = benar-benar
dijalankan di VPS ini, bukan hanya dibaca dari README.

| Repo | Bintang | Lisensi | Push terakhir | Fungsi | Uji |
|---|---:|---|---|---|---|
| danielgatis/rembg | 26.032 | MIT | 2026-12-04 | cutout / hapus background (U2Net, ISNet, BiRefNet, BRIA) | **ya** |
| python-pillow/Pillow | 14.048 | HPND (NOASSERTION) | 2026-12-07 | resize, sharpen, EXIF/ICC, encode | **ya** |
| opencv/opencv | 91.882 | Apache-2.0 | 2026-12-07 | inpaint, GrabCut, PSNR, morfologi | **ya** (cv2 5.0.0.93) |
| visioncortex/vtracer | 7.717 | MIT | 2026-12-05 | vektorisasi raster→SVG | **ya** (vtracer 1.0.0, 0,03 dtk) |
| xinntao/Real-ESRGAN | 38.018 | BSD-3-Clause | 2024-08-06 | upscale neural 4x | belum (butuh GPU agar praktis) |
| TencentARC/GFPGAN | 37.727 | NOASSERTION (lihat LICENSE repo) | 2024-07-26 | restore wajah | belum |
| sczhou/CodeFormer | 18.284 | NOASSERTION (lihat LICENSE repo) | 2025-11-18 | restore wajah berat | belum |
| Sanster/IOPaint | 23.283 | Apache-2.0 | 2025-04-29 | GUI inpaint (LaMa/SD) | **repo diarsipkan** — jangan fondasi baru |
| advimman/lama | 10.438 | Apache-2.0 | 2025-02-05 | inpainting resolusi besar | belum |
| facebookresearch/sam2 | 20.302 | Apache-2.0 | 2026-05-30 | segmentasi prompt-able untuk mask | belum |
| facebookresearch/segment-anything | 55.233 | Apache-2.0 | 2024-09-18 | SAM v1 (mask dari titik/box) | belum |
| libvips/libvips | 11.866 | LGPL-2.1 | 2026-12-07 | resize/convert streaming untuk ribuan gambar | belum (tidak terpasang) |
| ImageMagick/ImageMagick | 18.031 | ImageMagick License | 2026-12-07 | `convert`/`magick` batch klasik | belum (tidak terpasang) |
| darktable-org/darktable | 13.578 | GPL-3.0 | 2026-12-07 | RAW develop, `darktable-cli` | belum |
| RawTherapee/RawTherapee | 4.325 | GPL-3.0 | 2026-11-29 | RAW develop alternatif | belum |
| upscayl/upscayl | 53.973 | AGPL-3.0 | 2026-12-06 | GUI upscale (AGPL — hati-hati untuk produk komersial) | belum |
| nihui/waifu2x-ncnn-vulkan | 3.527 | MIT | 2026-04-13 | upscale anime/line-art via Vulkan | belum |
| lllyasviel/IC-Light | 8.595 | Apache-2.0 | 2025-02-20 | relighting (ubah arah cahaya) | belum |
| LiheYoung/Depth-Anything | 8.266 | Apache-2.0 | 2024-07-17 | depth map (untuk bokeh/parallax) | belum |
| XPixelGroup/BasicSR | 8.437 | Apache-2.0 | 2024-07-21 | SwinIR/ESRGAN toolkit riset | belum |

## Catatan pemilihan

- **Cutout produksi** → rembg `u2net` (cepat, 176 MB) atau `isnet-general-use`; `birefnet-general` hanya bila
  tepi rambut/objek transparan benar-benar dinilai user.
- **Upscale tanpa GPU** → Pillow LANCZOS + UnsharpMask (terukur 0,14 dtk untuk 2x pada 900×650). Neural
  upscale di CPU bisa puluhan detik per gambar; ukur dulu sebelum menjanjikan batch besar.
- **Inpaint** → OpenCV Telea/NS untuk cacat kecil; LaMa untuk area besar; jangan pakai IOPaint (arsip).
- **Lisensi**: AGPL (Upscayl) dan GPL (darktable, RawTherapee, ComfyUI) membawa kewajiban distribusi kalau
  kode ikut dikirim ke produk klien. MIT/Apache/BSD (rembg, Real-ESRGAN, Pillow, OpenCV, LaMa) lebih aman
  untuk pipeline internal.
- Model neural mengunduh bobot ke `~/.rembg/models` (BRIA 1,02 GB) — hitung disk sebelum batch.
