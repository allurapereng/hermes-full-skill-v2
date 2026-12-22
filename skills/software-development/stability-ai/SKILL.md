---
name: stability-ai
description: "Use when generating or editing images via Stability AI."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Stability AI

Generasi dan edit gambar lewat REST API Stability AI (SD 3.5, Stable Image
Ultra/Core): text-to-image, img2img, upscale, inpaint, remove-background,
search-and-replace, erase.

## When to Use

- When the user mentions "stability ai", "stable diffusion", "sd3.5",
  "gerar arte", "gerar ilustracao", "image to image", upscale, atau remove background.
- When an image task needs reproducibility (seed), negative prompt, aspect ratio,
  atau control strength.
- When Gemini/ai-studio-image gives a photo-like result but the job is stylized art.
- Bukan untuk: foto humanized/editing ringan yang lebih cocok `ai-studio-image`;
  bukan untuk video; bukan untuk hosting model lokal (pakai `stable-diffusion`/ComfyUI).

## Alur kerja

1. Buat akun di **platform.stability.ai** (ada kuota gratis), salin API key.
2. Taruh key di `.env`: `STABILITY_API_KEY=***` (boleh tambah backup
   `STABILITY_API_KEY_2`, `STABILITY_API_KEY_3`; `scripts/config.py` mencoba
   key primer lalu backup).
3. `pip install -r scripts/requirements.txt`.
4. Cek model/estilo: `python scripts/generate.py --list-models`, `--list-styles`.
5. Pilih mode: `generate` (SD3.5 Large), `ultra` (kualitas maksimal),
   `core` (cepat/iterasi), `img2img`, `upscale`, `upscale-creative`, `remove-bg`,
   `inpaint`, `search-replace`, `erase`.
6. Jalankan satu gambar dulu dengan `--seed` agar bisa diulang, lalu variasi.
7. Bila perlu, `--analyze` memberi saran aspect/style sebelum generasi.

## Perintah nyata

```bash
export STABILITY_API_KEY=sk-...

# dasar
python scripts/generate.py --prompt "mountain sunset" --mode generate
# kualitas maksimal, rasio lebar
python scripts/generate.py --prompt "epic portrait" --mode ultra --aspect-ratio 16:9
# iterasi cepat
python scripts/generate.py --prompt "product shot" --mode core --seed 42
# img2img + gaya
python scripts/generate.py --prompt "watercolor style" --mode img2img \
  --image foto.jpg --strength 0.6 --style watercolor
# edit
python scripts/generate.py --mode upscale --image foto.jpg
python scripts/generate.py --mode remove-bg --image produto.jpg
python scripts/generate.py --mode inpaint --image foto.jpg --mask mask.png \
  --prompt "ganti langit"
# utility
python scripts/generate.py --list-models
python scripts/generate.py --list-styles
python scripts/generate.py --prompt "retrato fantasy" --analyze --json
```

Panggilan REST langsung (tanpa skrip):

```bash
curl -s -X POST "https://api.stability.ai/v2beta/stable-image/generate/sd3" \
  -H "Authorization: Bearer $STABILITY_API_KEY" \
  -H "Accept: image/*" \
  -F prompt="a mountain sunset" -F aspect_ratio="16:9" \
  -F output_format="png" -o out.png
```

## Aturan kerja

- Prompt: tulis subjek, medium, gaya, pencahayaan, komposisi; gunakan
  `--negative-prompt` untuk hal yang harus dihindari.
- `--aspect-ratio` menerima rasio (`16:9`) atau alias (`square`, `wide`, `ig`).
- `--style` memakai preset di `scripts/styles.py`; `--raw` mematikan preset.
- Quotas dan harga ditentukan layanan/akun; jangan menyimpulkan dari Community
  License. Cek dashboard.
- Kontador lokal gambar (default 100/hari) bersifat informatif: tidak atomik
  antar proses dan bukan jaminan batas biaya. Jalankan satu generasi per waktu.
- Retry hanya untuk 429; kegagalan POST yang ambigu tidak diulang otomatis
  (bisa menggandakan biaya).
- Klasifikasi error: 401 auth, 402 kredit habis, 422 konten difilter/parameter.
- Fallback key hanya untuk rotasi kredensial, bukan untuk mengakali kuota.

## Jebakan

- **Key muncul di log/shell history** — jangan `echo $STABILITY_API_KEY`.
- **Mengulang POST setelah timeout** bisa menagih dua kali; cek dashboard dulu.
- **Mask harus seukuran gambar** untuk inpaint/erase; kalau tidak, 422.
- **Strength terlalu tinggi** di img2img menghilangkan kemiripan sumber.
- **Mode `ultra` lebih mahal**: pakai `core` untuk eksplorasi komposisi.
- **Nama file keluaran** memakai timestamp; simpan `--output` ke direktori proyek.

## Verifikasi

- `python scripts/generate.py --list-models` exit 0 dan mencetak model.
- Satu mode dijalankan dengan `--seed` dua kali; file hasil ada dan ukurannya > 0.
- Uji satu input salah (gambar tidak ada); harus gagal dengan pesan jelas.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/api-reference.md
- references/prompt-engineering.md
- references/setup-guide.md
- scripts/config.py
- scripts/generate.py
- scripts/styles.py
- scripts/requirements.txt

## Sumber

- https://platform.stability.ai/docs/api-reference — base URL, auth, endpoint, rate limit.
- https://stability.ai/news/introducing-stable-diffusion-3-5 — keluarga model SD 3.5.
- https://platform.stability.ai/llms.txt — indeks dokumentasi API terbaru.
