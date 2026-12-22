---
name: songsee
description: 'Use when audio needs spectrograms or feature plots.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [media, audio, spectrogram, ffmpeg, go]
triggers: ["spectrogram audio", "analisis audio visual", "mel chroma mfcc", "songsee"]
dependencies: ["songsee (Go binary)", "ffmpeg (opsional, format non WAV/MP3)"]
metadata:
  hermes:
    category: media
---

# songsee — audio jadi gambar yang bisa dibaca

CLI Go yang mengubah audio menjadi 9 mode visualisasi fitur (satu atau grid) — untuk memeriksa
hasil sintesis, menemukan onset, atau membandingkan dua render tanpa mendengarkan.

## When to use

- Membandingkan dua file audio (sebelum/sesudah mastering, dua model TTS, dua take).
- Mencari bagian sunyi, clipping, onset, atau pergantian nada secara visual.
- Butuh gambar fitur (mel/chroma/MFCC) untuk laporan atau dokumentasi pipeline audio.
- Bukan untuk: transkripsi (`whisper`/`youtube-content`), pemutar musik, atau editing audio
  (`audio-dsp-production`).

## Pasang

```bash
go install github.com/steipete/songsee/cmd/songsee@latest   # butuh Go
brew install steipete/tap/songsee                            # macOS
# Docker (sudah berisi ffmpeg, cocok untuk server):
docker build -t songsee . && docker run --rm -v "$PWD:/input:ro" -v "$PWD/out:/output" \
  songsee /input/track.mp3 --output /output/track.png
```
Cek: `songsee -h`. Repo kini di organisasi `openclaw/songsee` (README di
github.com/steipete/songsee menampilkan "Repository: openclaw/songsee").

## Perintah inti

```bash
songsee track.mp3                                     # spectrogram
songsee track.mp3 -o out.png --width 1600 --height 900
songsee track.mp3 --viz mel,chroma,hpss               # grid 2x2
songsee track.mp3 --viz spectrogram,mel,chroma,hpss,selfsim,loudness,tempogram,mfcc,flux
songsee track.mp3 --start 12.5 --duration 8 -o slice.jpg
songsee track.mp3 --viz mel --style magma --min-freq 80 --max-freq 8000
cat track.mp3 | songsee - --format png -o out.png     # stdin
```

## Mode `--viz` (9)

| Mode | Isi | Pakai untuk |
|---|---|---|
| `spectrogram` | STFT dB, sumbu Y linear | kebenaran spektral, harmonik, transien |
| `mel` | skala perseptual mel | vokal, nada, melodi |
| `chroma` | 12 pitch class | progresi akor, modulasi, pengulangan |
| `hpss` | pemisahan harmonik/perkusif | cek drum vs nada |
| `selfsim` | matriks kemiripan diri | struktur/bagian yang berulang |
| `loudness` | kenyaringan terhadap waktu | cek mastering, bagian sunyi |
| `tempogram` | estimasi tempo | cek tempo/ritme |
| `mfcc` | koefisien cepstral | tekstur/timbre |
| `flux` | spectral flux | deteksi onset |

Lebih dari satu mode → grid `ceil(sqrt(n))` kolom, gap 8px, ukuran mengikuti `--width`x`--height`.
Nama mode salah = error sebelum decoding (jangan sampai tetap jalan diam-diam).

## Flag lain

`--style classic|magma|inferno|viridis|gray|claw` (6 palet), `--width`/`--height`,
`--window`/`--hop` (FFT), `--min-freq`/`--max-freq`, `--start`/`--duration`,
`--format jpg|png`, `-o`, `--output` (di Docker).

## Langkah kerja

1. Pastikan file ada dan durasi > 0 (`ffprobe -hide_banner track.mp3`).
2. Mulai dari satu mode yang menjawab pertanyaan (mis. `loudness` untuk sunyi, `flux` untuk
   onset). Baru gabung beberapa mode untuk laporan.
3. Batasi jendela dengan `--start/--duration` untuk bagian spesifik; ini juga mempercepat render.
4. Render ke PNG (teks/label lebih tajam) dan periksa hasilnya dengan `vision_analyze` —
   jangan menyimpulkan dari nama file.
5. Untuk perbandingan, render kedua file dengan flag identik (style, ukuran, window/hop) agar
   perbedaan yang terlihat memang berasal dari audio.
6. Catat perintah + flag di laporan.

## Edge cases

- **Format selain WAV/MP3** (m4a, flac, ogg): butuh `ffmpeg` di PATH; tanpa itu decode gagal.
  Konversi dulu: `ffmpeg -i in.m4a -ar 44100 -ac 1 out.wav`.
- **File panjang (>10 menit)**: gunakan `--start/--duration`; grid 9 mode pada file panjang
  lambat dan gambar terlalu padat.
- **Audio hening/senyap**: gambar hampir rata — itu hasil yang benar, bukan error tool.
- **Stereo**: perilaku kanal mengikuti tool; bila ragu, konversi ke mono agar konsisten.
- **Docker**: path di dalam container berbeda; mount direktori dan pakai `--output` (bukan `-o`)
  sesuai contoh.
- **Nama mode baru di versi lain**: cek `songsee -h` alih-alih menebak.

## Guardrail

- Jangan mengklaim "audio bagus/rusak" hanya dari satu gambar; sebut mode dan apa yang terlihat.
- Jangan memakai gambar sebagai bukti objektif tanpa menyebut flag/parameter yang dipakai.
- Jangan menyalin audio berlisensi ke layanan publik; proses lokal saja.
- Jangan mengarang angka (dB, tempo) yang tidak terbaca dari gambar.

## Kriteria selesai

- [ ] Perintah dijalankan, exit 0, file gambar > 0 byte dan terbuka.
- [ ] Gambar diperiksa dengan `vision_analyze`; temuan disebut dengan mode + flag.
- [ ] Untuk perbandingan: dua render memakai flag identik.
- [ ] Nama mode/palet valid (tidak ada error "unknown viz").

## Sumber

Dibuka 21 Des 2026 (query dork: "steipete songsee github",
"songsee --viz mel chroma spectrogram", "songsee go install command"):

- songsee — Visualizations (9 mode, grid `ceil(sqrt(n))` + gap 8px, error nama tak dikenal):
  https://songsee.sh/visualizations.html
- README (instalasi brew/go/docker, 6 palet termasuk `claw`, Docker berisi ffmpeg):
  https://github.com/steipete/songsee/blob/main/README.md
- Referensi pendukung: https://songsee.sh/install.html
