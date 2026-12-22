# Alat edit gambar — repo, lisensi, status uji

Status uji = benar-benar dijalankan di VPS ini (CPU) pada **2026-12-07**, bukan hanya dibaca dari README.
Angka sumber (bintang/push) diverifikasi lewat GitHub/PyPI.

## Terpasang & TERVERIFIKASI di VPS ini

| Alat | Repo/PyPI | Lisensi | Fungsi | Hasil uji nyata |
|---|---|---|---|---|
| rembg 2.0.89 | danielgatis/rembg (23k★) | MIT | cutout neural | u2net 1280×720 **1,05 dtk** (cached), 113.699→29.990 B, RGBA, alpha (0,255) |
| vtracer 1.0.0 | visioncortex/vtracer | MIT | raster→SVG | **0,03 dtk**, 44.172 B, 53 path; wheel 1,2 MB, install 0,75 dtk |
| Pillow 13.0.0 | python-pillow/Pillow | HPND | resize/sharpen/EXIF/ICC/encode | 2x LANCZOS+Unsharp(1.6/120/3): acutance +47,7%, PSNR 33,3 dB, ±1,0 dtk/1280×720 |
| OpenCV 5.0.0 (headless) | opencv/opencv | Apache-2.0 | inpaint, GrabCut, PSNR | Telea r3 mask 19.481 px: **0,026 dtk**, PSNR 31,95 dB |
| numpy 2.5.4 | numpy/numpy | BSD-3 | mask/metrik | ya |
| onnxruntime 1.31.1 | microsoft/onnxruntime | MIT | backend rembg | ya |

Interpreter: **`/root/hermes3d/venv/bin/python`**. `python3` sistem tanpa cv2/PIL.

## Belum terpasang / tidak praktis di VPS ini (CPU, tanpa GPU)

| Alat | Repo | Lisensi | Kenapa belum | Opsi |
|---|---|---|---|---|
| Real-ESRGAN | xinntao/Real-ESRGAN (38k★) | BSD-3 | PyTorch; inference lama di CPU | mesin ber-GPU, atau API |
| GFPGAN | TencentARC/GFPGAN | NOASSERTION (cek LICENSE) | idem (face restore) | mesin ber-GPU, atau API |
| CodeFormer | sczhou/CodeFormer | NOASSERTION (cek LICENSE) | idem (face restore berat) | mesin ber-GPU, atau API |
| IC-Light (relight) | lllyasviel/IC-Light (8,6k★) | Apache-2.0 | diffusion, butuh GPU praktis | mesin ber-GPU / Gradio |
| LaMa (inpaint) | advimman/lama (10k★) | Apache-2.0 | butuh torch / Docker | Docker atau API |
| segment-anything (SAM) | facebookresearch (55k★) | Apache-2.0 | butuh torch untuk mask | mask manual (GrabCut) cukup untuk kebanyakan |
| ImageMagick | ImageMagick/ImageMagick | ImageMagick License | belum dipasang | `apt install imagemagick` bila perlu bulk klasik |
| vtracer-ncnn / waifu2x | nihui/waifu2x-ncnn-vulkan | MIT | butuh **Vulkan** (VPS tanpa GPU) | mesin ber-Vulkan |
| Upscayl | upscayl/upscayl (54k★) | **AGPL-3.0** | GUI + Vulkan | hati-hati lisensi untuk produk |

## Jalur API (bukan lokal) — sudah ada skripnya

| Provider | Skrip | Kunci (0600) | Kapan dipakai |
|---|---|---|---|
| Wiro / Seedream 5.5 | `creative/wiro-seedream/scripts/wiro_image.py` | `/root/.secrets/wiro.key` | UTAMA untuk gen & edit generatif |
| Leonardo (Phoenix) | `creative/wiro-seedream/scripts/leo_edit.py` | `/root/.secrets/leonardo.key` | CADANGAN bila Wiro 402/403/limit |

Aturan: kunci jangan pernah dicetak di chat/log/argumen perintah. Edit generatif = API; edit deterministik = lokal.

## Catatan pemilihan

- **Cutout produksi** → rembg `u2net` (cepat) / `isnet-general-use` (tepi lebih rapi); `birefnet-general` bila
  tepi rambut/objek transparan benar-benar dinilai user.
- **Upscale tanpa GPU** → Pillow LANCZOS + UnsharpMask. Neural upscale CPU = puluhan detik/gambar; ukur dulu.
- **Inpaint** → OpenCV Telea/NS (cacat kecil); LaMa (area besar) — IOPaint **diarsipkan 2025-04-29**, jangan fondasi baru.
- **Vektorisasi** → vtracer (MIT, pip). Potrace juga MIT tapi belum dipasang.
- **Lisensi**: AGPL (Upscayl) dan GPL (darktable, RawTherapee) = kewajiban distribusi bila kode ikut dikirim ke klien.
  Bobot `briaai/RMBG-1.4` non-komersial. MIT/Apache/BSD lebih aman untuk pipeline internal.
