---
name: gemini-omni-flash-api
description: "Use when generating or editing video with Gemini Omni."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [gemini, video, omni, google-genai, editing]
triggers: ["generate video with Gemini Omni", "edit existing video Gemini", "first-frame to video", "gemini-omni-1.2-flash", "scripts/video/generate_video.py"]
dependencies: ["Python >= 3.10", "google-genai >= 2.10.0", "ffmpeg/ffprobe", "GEMINI_API_KEY atau Vertex credentials"]
metadata:
  hermes:
    category: software-development
    related_skills: ["gemini-api-dev", "gemini-deep-research", "gemini-omni-flash-api"]
---

# Gemini Omni Flash API

## When to use

- **Text to video** — membuat klip dari prompt teks, termasuk audio bawaan model.
- **First-frame to video** — menganimasikan satu gambar awal.
- **Image-referenced generation** — memakai gambar referensi gaya, karakter, atau objek (hingga 6 gambar referensi pada Omni 1.2 Flash).
- **Video editing and refinement** — mengedit video yang ada (durasi maksimum 10 detik pada alur CLI; dokumentasi model mengiklankan hingga 15 detik), melakukan inpainting/outpainting, atau mengubah gaya.
- **Conversational editing** — melanjutkan edit antar-giliran memakai Interactions API.
- **Bukan untuk:** transkripsi audio saja, pembuatan gambar statis, atau video panjang di luar batas model; gunakan alur Veo/Imagen yang sesuai.

## Alur kerja

1. **Analisis permintaan** — tentukan target tugas (text-to-video, first-frame, reference-guided, edit) dan inventarisasi aset masukan.
2. **Siapkan dependensi** — Python >= 3.10 dan `google-genai >= 2.10.0` (wajib untuk atribut `interactions`).
3. **Unggah aset** bila memakai gambar/video lokal, lalu catat URI/handle yang dikembalikan.
4. **Jalankan skrip SDK** dengan model `gemini-omni-1.2-flash`; atur `--aspect-ratio` (`16:9`, `9:16`) dan `--duration` (integer 3–10 pada skrip CLI).
5. **Ambil dan proses keluaran** — file tersimpan di `media/`; periksa dengan `ffprobe`, lalu laporkan path media ke pengguna.
6. **Untuk batch paralel**, pakai file prompt per baris atau konfigurasi JSON; untuk ringkasan terstruktur pakai keluaran JSON `ffprobe`, bukan teks bebas.

## Perintah nyata

```bash
pip install -U google-genai

# unggah gambar/video referensi
python3 scripts/upload_file.py path/to/image.png

# text to video
python3 scripts/video/generate_video.py "A close-up of a cat drinking tea" \
  --output media/cat_tea.mp4 --aspect-ratio 16:9 --duration 5

# edit video yang ada (contoh alur skrip)
python3 scripts/video/generate_video.py "Make it look like a rainy night" \
  --input media/source.mp4 --output media/edited.mp4
```

Panggilan SDK langsung (sesuai dokumentasi Omni 1.2 Flash):

```python
import base64
from google import genai

client = genai.Client()
interaction = client.interactions.create(
    model="gemini-omni-1.2-flash",
    input="A marble rolling fast on a chain reaction style track, continuous smooth shot.",
)
with open("marble.mp4", "wb") as f:
    f.write(base64.b64decode(interaction.output_video.data))
```

Verifikasi keluaran:

```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height -of json media/cat_tea.mp4
```

## Jebakan

- `gemini-omni-1.1-flash` sudah deprecated dan request-nya diarahkan ke `gemini-omni-1.2-flash` dengan tarif baru; perbarui string model.
- SDK lama tanpa atribut `interactions` akan gagal; upgrade `google-genai`, jangan menambal dengan REST manual.
- Batas durasi berbeda antara skrip CLI (3–10 detik) dan dokumentasi model (hingga 15 detik). Jangan menjanjikan 15 detik lewat CLI tanpa menguji.
- Mode edit audio: pertahankan audio asli atau regenerate seluruh audio — pilih eksplisit; jangan campur.
- Jangan menimpa berkas sumber saat mengedit; tulis ke path keluaran baru.
- Untuk batch, batasi konkurensi agar tidak terkena rate limit; catat setiap pasangan prompt→output.

## Verifikasi

- Jalankan `scripts/upload_file.py` pada satu contoh; exit code 0 dan handle/URI nyata.
- Jalankan `scripts/video/generate_video.py` dua kali dengan argumen sama; path keluaran valid dan dapat diputar.
- `ffprobe` harus melaporkan durasi/resolusi sesuai permintaan; untuk edit, cek audio stream ada bila diminta.
- Uji satu kasus salah (durasi di luar rentang atau path masukan tidak ada); perintah harus gagal jelas, bukan menghasilkan video kosong.

## Sumber

- https://ai.google.dev/gemini-api/docs/omni — Gemini Omni Flash, Interactions API, teks/gambar/video ke video, 6 reference images.
- https://ai.google.dev/gemini-api/docs/video — ringkasan generasi video di Gemini API.
- https://docs.cloud.google.com/gemini/platform/models/video/generate-videos-from-text — alur text-to-video platform Gemini.
- https://googleapis-python-genai-70.mintlify.app/api/models/generate-videos — tanda tangan `generate_videos` SDK Python.
