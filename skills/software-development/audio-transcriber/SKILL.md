---
name: audio-transcriber
description: 'Use when transcribing audio to text, SRT or minutes.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [audio, transcription, whisper, speech-to-text, subtitles]
triggers:
  - audio atau video perlu diubah jadi teks
  - butuh SRT/VTT atau catatan rapat dari rekaman
  - memilih whisper.cpp, faster-whisper, atau OpenAI Whisper
dependencies:
  - ffmpeg
  - whisper.cpp ATAU faster-whisper ATAU openai-whisper
  - python3
metadata:
  hermes:
    category: software-development
    tags: [audio, transcription, whisper, subtitles]
---

# Audio transcriber — rekaman jadi teks

Tiga jalur: `whisper.cpp` (lokal, CPU/GPU, tanpa Python), `faster-whisper`
(Python, cepat, GPU opsional), `openai-whisper` (Python, referensi). Pilih satu,
jangan pasang tiga-tiganya.

## When to use

- User memberi file audio/video dan minta transkrip atau catatan rapat.
- Perlu subtitle `.srt`/`.vtt` dari audio.
- Rekaman panjang perlu ringkasan berbasis transkrip.

**Bukan untuk:** diarisasi pembicara (tidak dibundel; butuh tool terpisah),
terjemahan real-time, atau audio tanpa izin/consent untuk diproses.

## Langkah kerja

1. Cek input dan durasi: `ffprobe -v error -show_entries format=duration -of csv=p=0 file.mp3`.
2. Format yang didukung `whisper-cli`: flac, mp3, ogg, wav. Kalau beda, konversi:
   `ffmpeg -i input.m4a -ar 16000 -ac 1 out.wav`.
3. Pilih tool:
   - **whisper.cpp** (lokal, cepat di CPU):
     ```bash
     ./build/bin/whisper-cli -m models/ggml-base.bin -f out.wav -osrt -otxt -of hasil
     ```
     `-osrt`/`-otxt` menulis `hasil.srt`/`hasil.txt`; `-of` tanpa ekstensi.
   - **faster-whisper** (Python):
     ```python
     from faster_whisper import WhisperModel
     model = WhisperModel("small", device="cpu", compute_type="int8")
     segments, info = model.transcribe("out.wav")
     with open("hasil.txt", "w") as f:
         for s in segments: f.write(s.text.strip() + "\n")
     ```
   - **openai-whisper**: `whisper out.wav --model small --output_format srt`.
4. Untuk catatan rapat, minta ringkasan terstruktur (keputusan, action item,
   penanggung jawab) **dari transkrip**, bukan dari ingatan model.
5. Verifikasi: buka file keluaran, cek timestamp SRT berurutan dan teks tidak
   kosong; hitung segmen vs durasi.

## Edge case

- Audio > 30 menit: potong per segmen (`ffmpeg -ss ... -t ...`) agar tidak
  kehabisan memori; gabung ulang SRT dengan offset.
- Nama pembicara tidak tersedia tanpa diarisasi — jangan mengarang label
  "Speaker 1/2" lalu menyebutnya fakta.
- Model `tiny`/`base` cepat tetapi banyak salah pada istilah teknis; naikkan ke
  `small`/`medium` untuk rapat penting.
- Bahasa campur: set `-l`/`language` eksplisit, atau akui ketidakpastian.
- Rekaman berisik: cek `-mc`/VAD; jangan klaim akurasi tanpa sampel manual.

## Guardrail

- Minta konfirmasi sebelum mengirim audio ke API eksternal; default lokal.
- Jangan menghapus file asli; tulis keluaran ke direktori baru.
- Jangan mengklaim diarisasi atau terjemahan yang tidak dijalankan.
- Laporkan tool, model, dan bahasa yang dipakai.

## Kriteria selesai

- File transkrip ada, berisi teks nyata (bukan placeholder), dan bisa dibuka.
- Bila SRT diminta: timestamp valid dan berurutan.
- Ringkasan (bila diminta) merujuk transkrip, bukan tambahan yang tak ada di audio.

## Sumber

- https://github.com/ggml-org/whisper.cpp/blob/master/examples/cli/README.md
- https://raw.githubusercontent.com/SYSTRAN/faster-whisper/master/README.md
- https://openai-whisper.mintlify.app/guides/cli-usage
