---
name: imagen
description: 'Use when generating images with Gemini Imagen API.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Imagen

## When to use

- User requests image generation ("generate an image of...", "create a picture...") dan `GEMINI_API_KEY` tersedia.
- Frontend development butuh placeholder/aset visual; dokumentasi butuh ilustrasi atau diagram.
- Membuat ikon, logo, atau visual konsep/arsitektur.

- Bukan untuk: edit foto, upscale, atau inpainting (pakai `image-edit-arsenal`/`fal-ai-media`), model lokal (pakai `comfyui`), atau tanpa model Gemini yang didukung.

## Alur kerja

1. Pastikan `GEMINI_API_KEY` diset dan model dipilih eksplisit lewat `GEMINI_MODEL` atau `--model`; default model sengaja `None`.
2. Pilih ukuran valid: `1K` (default), `2K`, atau `4K`.
3. Tulis prompt deskriptif; sertakan gaya, komposisi, dan rasio yang diminta.
4. Jalankan skrip dengan output path baru di dalam workspace.
5. Periksa exit code, file ada, ukuran (`ls -lh`), dan buka gambar untuk cek hasil.
6. Bila 429, tunggu lalu retry; bila 400, cek nama model dan `--size`.

## Perintah kunci

```
# Basic usage
python scripts/generate_image.py --model "$GEMINI_MODEL" "A futuristic city skyline at sunset" "./generated-image.png"

# With custom output path
python scripts/generate_image.py "A minimalist app icon for a music player" "./assets/icons/music-icon.png"

# With custom size
python scripts/generate_image.py --size 2K "High resolution landscape" "./wallpaper.png"
```

## Jebakan

- Helper hanya stdlib (Python 3.10+), tidak perlu pip install.
- Tanpa `--model`/`GEMINI_MODEL` skrip gagal; jangan mengarang ID model.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Model availability dan harga berubah; verifikasi di dokumen resmi sebelum panggilan berbayar.
- Gambar hasil tetap butuh pemeriksaan visual; jangan klaim sesuai brief tanpa melihatnya.

## Verifikasi

- Jalankan `scripts/generate_image.py` pada satu contoh, cek exit code 0 dan file PNG nyata.
- Ulangi dengan model salah: harus error jelas, bukan file kosong.
- Buka file hasil dan cek dimensi (`file generated-image.png`).
- Klaim selesai hanya setelah keluaran alat diperiksa.

## Sumber

- https://ai.google.dev/gemini-api/docs/image-generation
- https://ai.google.dev/api/generate-content
- https://ai.google.dev/gemini-api/docs/pricing
