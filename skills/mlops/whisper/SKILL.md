---
name: whisper
description: 'Use when transkripsi audio 99 bahasa dengan Whisper.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, whisper, speech, asr, transcription, faster-whisper]
triggers:
  - transkripsi audio
  - whisper turbo
  - faster-whisper
  - subtitle srt
  - speech to text
dependencies:
  - python>=3.9
  - openai-whisper>=20250625
  - faster-whisper>=1.2
metadata:
  hermes:
    category: mlops
---

# Whisper - Robust Speech Recognition

Model speech recognition multibahasa OpenAI. Ada dua pintu: paket `openai-whisper` (CLI + Python,
mudah) dan `faster-whisper` (CTranslate2, ~4× lebih cepat, hemat VRAM, batched + VAD). Versi PyPI saat
run: `openai-whisper` 20250625, `faster-whisper` 1.2.1.

## When to use

- Speech-to-text 99 bahasa, podcast/video, subtitle SRT/VTT, notulen rapat.
- Audio berisik atau panjang yang perlu VAD (filter hening) dan pemrosesan batch.
- Terjemahan audio non-Inggris ke teks Inggris (wajib pakai model multilingual `large`, bukan `turbo`).

Bukan untuk: diarisasi pembicara (Whisper tidak punya; pakai pyannote/AssemblyAI), live captioning
latensi rendah (pakai Deepgram/streaming ASR), atau audio >30 menit tanpa pemotongan/chunking.
Untuk audio 1 file cepat, `faster-whisper` lebih hemat waktu.

## Langkah kerja

1. Pilih paket. CLI klasik: `pip install -U openai-whisper` (butuh `ffmpeg` di PATH).
   Untuk produksi: `pip install faster-whisper` (butuh CUDA 12 + cuDNN 9 untuk GPU; CPU pakai `compute_type="int8"`).
2. Pilih model: `tiny`, `base`, `small`, `medium`, `large`, atau `turbo` (= `large-v3-turbo`).
   `turbo` adalah default dan terbaik untuk kecepatan Inggris; ia **tidak** dilatih untuk translation.
3. Transkripsi satu file lewat CLI: `whisper audio.mp3 --model turbo --language id --output_format srt`.
4. Untuk batch/streaming, pakai `WhisperModel(...).transcribe(...)` dari faster-whisper; aktifkan
   `vad_filter=True` dan `BatchedInferencePipeline` untuk file panjang.
5. Simpan keluaran (`txt`/`srt`/`json`), lalu verifikasi timestamp dan cek bagian yang terpotong/chunk.
6. Untuk terjemahan, ganti model ke `large` dan `--task translate`; jangan pakai `turbo`.

## Contoh

```bash
# CLI klasik: subtitle + teks
whisper audio.mp3 --model turbo --language id --task transcribe --output_format srt
whisper audio.mp3 --model large --task translate --output_format txt
```

```python
# openai-whisper: GPU otomatis, fallback CPU eksplisit
import whisper
model = whisper.load_model("turbo", device="cuda")   # device="cpu" untuk paksa CPU
result = model.transcribe("audio.mp3", language="id", fp16=True)
print(result["text"])

# faster-whisper: batched + VAD (inflight ~4x lebih cepat)
from faster_whisper import WhisperModel, BatchedInferencePipeline
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
batched = BatchedInferencePipeline(model=model)
segments, info = batched.transcribe("audio.mp3", batch_size=16, vad_filter=True)
for s in segments:
    print(f"[{s.start:.1f} -> {s.end:.1f}] {s.text}")
```

## Performance (perkiraan, ukur sendiri)

| Model | RTF CPU | RTF GPU | VRAM |
|---|---|---|---|
| tiny | ~0.32 | ~0.01 | ~1 GB |
| base | ~0.16 | ~0.01 | ~1 GB |
| turbo | ~0.08 | ~0.01 | ~6 GB |
| large | ~1.0 | ~0.05 | ~10 GB |

RTF 0.1 = 10× lebih cepat dari real-time. Bahasa terkuat: en, es, fr, de, it, pt, ru, ja, ko, zh (99 bahasa
total). Batasan: halusinasi saat hening, akurasi long-form turun >30 menit, tanpa diarization, aksen/noise
mempengaruhi akurasi, tidak untuk live captioning.

## Edge case

- **Turbo untuk terjemahan** menghasilkan salah/ngawur — ganti ke `large` (atau `medium`).
- **CUDA/cuDNN mismatch** pada faster-whisper: ctranslate2 modern butuh CUDA 12 + cuDNN 9; untuk CUDA 11
  turunkan `ctranslate2` (lihat README) atau pakai `compute_type="int8"` di CPU.
- **Halusinasi** pada hening/musik: aktifkan `vad_filter=True`; hening >2 detik dibuang default,
  atur `vad_parameters=dict(min_silence_duration_ms=500)`.
- **Audio >30 menit**: potong per 20–30 menit atau pakai batched pipeline; akurasi long-form turun dan
  timestamp bisa bergeser.
- **Media di `--model turbo` default**: tidak ada diarization; jangan klaim label pembicara.
- **Format aneh**: konversi dulu ke WAV 16 kHz mono (`ffmpeg -i in.m4a -ar 16000 -ac 1 out.wav`).

## Guardrail

- Konversi tidak menimpa berkas sumber; tulis keluaran ke folder baru dan cek nama sebelum batch besar.
- Batasi ukuran batch/chunk sesuai RAM/VRAM; pantau `nvidia-smi` sebelum menaikkan `batch_size`.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Teks yang dihasilkan model bisa salah; jangan jadikan transkripsi mentah sebagai kutipan final tanpa cek.

## Kriteria selesai

- Berkas keluaran (`txt`/`srt`/`json`) ada dan bisa dibaca, jumlah segmen > 0.
- Satu sampel timestamp dicek manual terhadap audio (kata di detik itu cocok).
- Bahasa/terjemahan diverifikasi pada 2–3 kalimat; model yang dipakai tercatat.
- Perintah kunci dijalankan ulang dan hasilnya stabil (bukan satu kali jalan).

## Detail references

- `references/languages.md`
- `references/transcription-options.md`
- `references/integration-with-other-tools.md`
- `references/model-sizes.md`
- `references/quick-start.md`

## Sumber (dibuka saat run)

- https://github.com/openai/whisper (README: model `turbo`, default, larangan translation)
- https://pypi.org/pypi/openai-whisper/json (versi 20250625)
- https://github.com/SYSTRAN/faster-whisper (BatchedInferencePipeline, VAD, CUDA/cuDNN)
- https://pypi.org/pypi/faster-whisper/json (versi 1.2.1)
- https://arxiv.org/abs/2212.04356
