---
name: ai-studio-image
description: 'Use when generating images with Gemini AI Studio.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [gemini, ai-studio, image-generation, nano-banana, google-genai, python]
triggers:
  - ingin membuat gambar atau foto dengan API Gemini/AI Studio
  - menyiapkan GEMINI_API_KEY dan skrip generate gambar
  - memilih model image (Imagen / Nano Banana) dan resolusi
dependencies:
  - python >= 3.10
  - google-genai >= 1.0, Pillow >= 10, python-dotenv >= 1
  - GEMINI_API_KEY dari https://aistudio.google.com/apikey
metadata:
  hermes:
    category: software-development
    tags: [gemini, ai-studio, image-generation, nano-banana, google-genai, python]
---

# AI Studio image — generate gambar humanis via Gemini API

Skill ini memakai `google-genai` SDK dan skrip `scripts/generate.py` untuk
membuat gambar dari prompt, template, atau referensi foto, dengan kontrol
mode (influencer/educacional), humanisasi, pencahayaan, format, dan resolusi.
Kunci disimpan di `GEMINI_API_KEY` (env atau `.env`). Semua gambar Gemini
membawa watermark SynthID.

## When to use

- Perlu menghasilkan gambar/foto (termasuk kilasan "foto influencer" dan
  "imagem humanizada") lewat Google AI Studio / Gemini API.
- Ingin memilih model image yang tepat (Nano Banana 3/2.1/2 Lite/2/Pro,
  Imagen 4) dan resolusi 1K–4K.
- Perlu batch dengan variasi (`--variations`), referensi gambar, atau format
  aspect ratio tertentu.
- Ingin menganalisis prompt/template sebelum mengeluarkan biaya.

**Bukan untuk:** mengedit gambar dengan alat lokal (Photoshop/ImageMagick);
menerbitkan ke media sosial (skill `instagram` menangani publish + caption);
membuat video; memakai API lain (OpenAI/Stability) dengan kunci berbeda;
menjanjikan output gratis dari model berbayar.

## Langkah kerja

1. Ambil API key di https://aistudio.google.com/apikey, lalu set:

```bash
export GEMINI_API_KEY="..."        # Linux/Mac
set GEMINI_API_KEY=...             # Windows cmd
# atau tulis GEMINI_API_KEY=... di .env (jangan di-commit)
```

2. Pasang dependensi (venv disarankan):

```bash
pip install -r "$SKILL_DIR/scripts/requirements.txt"
```

3. Lihat model dan format yang dikenali:

```bash
python3 "$SKILL_DIR/scripts/generate.py" --list-models
python3 "$SKILL_DIR/scripts/generate.py" --list-formats
```

4. Generate:

```bash
python3 "$SKILL_DIR/scripts/generate.py" \
  --prompt "foto produk di meja kayu, cahaya pagi" \
  --format portrait --resolution 1K \
  --humanization natural --lighting morning --shot-type close-up \
  --model gemini-flash-image --variations 2
```

   Flag penting: `--template`, `--custom`, `--mode {influencer,educacional}`,
   `--format` (square/portrait/landscape/stories/widescreen/ultrawide atau
   rasio seperti `4:5`, `16:9`), `--skip-humanization`, `--reference-images`,
   `--person-generation {dont_allow,allow_adult,allow_all}`, `--analyze`,
   `--json`, `--output`.

5. Kontrol biaya: `--model` default `gemini-2-flash-exp` (gratis), sedangkan
   model berbayar (`imagen-4`, `imagen-4-ultra`, `imagen-4-fast`,
   `gemini-flash-image`, `gemini-pro-image`) ditolak tanpa `--force-paid` oleh
   `safety_check_model`. Cek harga terbaru di halaman pricing Gemini sebelum
   memakai model berbayar.

6. Hasil tersimpan di `data/outputs/` dengan metadata `.meta.json` bila
   `save_metadata` aktif. Verifikasi file ada, ukuran > 0, dan bisa dibuka
   (Pillow).

7. Untuk kode langsung (di luar skrip), API Gemini bergerak ke **Interactions
   API**; contoh resmi text-to-image:

```python
from google import genai
import base64
client = genai.Client()  # membaca GEMINI_API_KEY
interaction = client.interactions.create(
    model="gemini-nano-banana-3",
    input="Create a picture of a nano banana dish in a fancy restaurant",
)
with open("generated_image.png", "wb") as f:
    f.write(base64.b64decode(interaction.output_image.data))
```

   Jalur lama `client.models.generate_content(..., response_modalities=["IMAGE"])`
   masih dipakai skrip untuk `gemini-2.5-flash-image` dan model sejenis;
   `client.models.generate_images` untuk keluarga Imagen.

## Contoh

Model per Februari 2026 (menurut docs): `gemini-nano-banana-3` (terbaru,
resolusi 1K–8K, alpha/layer), `gemini-nano-banana-2.1`, `gemini-3.1-flash-lite-image`
(termurah/tercepat), `gemini-3.1-flash-image`, `gemini-3-pro-image` (premium),
`gemini-2.5-flash-image` (legacy). Nama model bisa berubah — cek `--list-models`
dan halaman docs sebelum produksi.

## Edge case

- Tanpa `GEMINI_API_KEY`: skrip keluar dengan instruksi; jangan menaruh kunci
  di argumen command line (bisa terlihat di `ps`).
- Model lama (`gemini-2.0-flash-exp-image-generation`) tidak mendukung
  `aspect_ratio`/`ImageConfig`; `--resolution 2K` hanya untuk model yang
  mendukung (kode menolak kombinasi tidak valid).
- `--person-generation` memengaruhi apa yang diizinkan untuk wajah; default
  aman, ubah hanya bila perlu.
- Referensi gambar bisa gagal bila format/ukuran tidak didukung; perkecil dulu.
- Output base64 bisa `None` bila prompt diblokir safety filter — tangani dan
  jangan mengklaim gambar dibuat.
- Harga dan daftar model berubah cepat; angka "gratis" hanya untuk model
  eksperimental dan bisa berubah tanpa pemberitahuan.
- Rate limit/quota 429: backoff dan kurangi `--variations`.

## Guardrail

- Jangan melewati `safety_check_model`/`--force-paid` tanpa tahu biaya; ini
  gerbang anggaran, bukan sekadar saran.
- Jangan mencetak atau meng-commit `GEMINI_API_KEY`.
- Jangan mengklaim output lolos filter atau bebas watermark SynthID.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
  `--person-generation`.
- Jangan menimpa file output yang sudah ada tanpa nama baru; simpan metadata
  untuk reproduksibilitas.

## Kriteria selesai

- `--list-models` dan `--list-formats` sudah dicek; model yang dipilih ada.
- Generate berjalan (exit 0), file gambar valid dan bisa dibuka; metadata
  tersimpan.
- Biaya/model gate dipatuhi (`--force-paid` hanya bila sengaja).
- Prompt, model, format, dan seed/parameter tercatat.

## Sumber

- https://ai.google.dev/gemini-api/docs/image-generation — Nano Banana, nama model, Interactions API, resolusi, SynthID
- https://aistudio.google.com/docs/get-started — AI Studio/API key dan memulai
- `scripts/generate.py --help`, `scripts/config.py` — flag, model, gerbang biaya (dijalankan lokal)
