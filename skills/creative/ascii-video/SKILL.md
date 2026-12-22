---
name: ascii-video
description: "Use when making ASCII art or audio-reactive video."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- ascii
- video
- ffmpeg
- audio-reactive
triggers:
- video dikonversi jadi ASCII berwarna
- visualizer audio/tekstur terminal atau efek matrix
- animasi ASCII generatif, lirik, atau narasi TTS
dependencies:
- python3 + numpy, scipy, pillow
- ffmpeg di PATH
metadata:
  hermes:
    category: creative
---

# ASCII Video Production Pipeline

## When to use

Use when users request: ASCII video, text art video, terminal-style video, character art animation, retro text visualization, audio visualizer in ASCII, converting video to ASCII art, matrix-style effects, or any animated ASCII output.

- Meminta video gaya terminal/retro, efek matrix, atau visualizer audio dalam ASCII.
- Mengonversi klip video atau audio jadi ASCII berwarna dan butuh MP4/GIF/urutan gambar.

- Bukan untuk: gambar diam ASCII saja (pakai `ascii-art`), video biasa tanpa karakter ASCII (pakai `kanban-video-orchestrator`/ffmpeg), animasi matematika vektor (`manim-video`), atau video 3D/efek shader non-ASCII (`threejs-web3d-arsenal`, `hyperframes`).

## What's inside

Production pipeline for ASCII art video — any format. Converts video/audio/images/generative input into colored ASCII character video output (MP4, GIF, image sequence). Covers: video-to-ASCII conversion, audio-reactive music visualizers, generative ASCII art animations, hybrid video+audio reactive, text/lyrics overlays, real-time terminal rendering.

## Modes

| Mode | Input | Output | Reference |
|------|-------|--------|-----------|
| **Video-to-ASCII** | Video file | ASCII recreation of source footage | `references/inputs.md` § Video Sampling |
| **Audio-reactive** | Audio file | Generative visuals driven by audio features | `references/inputs.md` § Audio Analysis |
| **Generative** | None (or seed params) | Procedural ASCII animation | `references/effects.md` |
| **Hybrid** | Video + audio | ASCII video with audio-reactive overlays | Both input refs |
| **Lyrics/text** | Audio + text/SRT | Timed text with visual effects | `references/inputs.md` § Text/Lyrics |
| **TTS narration** | Text quotes + TTS API | Narrated testimonial/quote video with typed text | `references/inputs.md` § TTS Integration |

## Stack

Single self-contained Python script per project. No GPU required.

| Layer | Tool | Purpose |
|-------|------|---------|
| Core | Python 3.10+, NumPy | Math, array ops, vectorized effects |
| Signal | SciPy | FFT, peak detection (audio modes) |
| Imaging | Pillow (PIL) | Font rasterization, frame decoding, image I/O |
| Video I/O | ffmpeg (CLI) | Decode input, encode output, mux audio |
| Parallel | concurrent.futures | N workers for batch/clip rendering |
| TTS | ElevenLabs API (optional) | Generate narration clips |
| Optional | OpenCV | Video frame sampling, edge detection |

## Alur kerja

1. **Pilih mode** dari tabel Modes; tetapkan input, output, fps, dan resolusi karakter.
2. **Siapkan lingkungan** — `python3 -m pip install numpy scipy pillow` dan pastikan `ffmpeg -version` jalan.
3. **Decode input** ke frame array atau sampel audio (`references/inputs.md`).
4. **Analisis fitur** per frame: luminans/edge video, band/FFT audio, atau vektor gerak.
5. **Rancang `scene_fn()`** yang menggambar ke kanvas `uint8 H,W,3` dan mengomposisikan grid karakter (`references/composition.md`).
6. **Tonemap** dengan persentil, bukan pengali linear; lalu `ShaderChain`/`FeedbackBuffer` bila perlu (`references/shaders.md`).
7. **Encode** dengan ffmpeg (H.264/GIF), mux audio, dan per segmen bila video bersegmen (`references/scenes.md`).
8. **Verifikasi** — buka hasil, cek sinkron audio, baca beberapa frame, dan `ffprobe` durasi/resolusi/fps.

## Pipeline Architecture

Every mode follows the same 6-stage pipeline:

```
INPUT → ANALYZE → SCENE_FN → TONEMAP → SHADE → ENCODE
```

1. **INPUT** — Load/decode source material (video frames, audio samples, images, or nothing)
2. **ANALYZE** — Extract per-frame features (audio bands, video luminance/edges, motion vectors)
3. **SCENE_FN** — Scene function renders to pixel canvas (`uint8 H,W,3`). Composes multiple character grids via `_render_vf()` + pixel blend modes. See `references/composition.md`
4. **TONEMAP** — Percentile-based adaptive brightness normalization. See `references/composition.md` § Adaptive Tonemap
5. **SHADE** — Post-processing via `ShaderChain` + `FeedbackBuffer`. See `references/shaders.md`
6. **ENCODE** — Pipe raw RGB frames to ffmpeg for H.264/GIF encoding

## Critical Implementation Notes

### Brightness — Use `tonemap()`, Not Linear Multipliers

This is the #1 visual issue. ASCII on black is inherently dark. **Never use `canvas * N` multipliers** — they clip highlights. Use adaptive tonemap:

```python
def tonemap(canvas, gamma=0.75):
    f = canvas.astype(np.float32)
    lo, hi = np.percentile(f[::4, ::4], [1, 99.5])
    if hi - lo < 10: hi = lo + 10
    f = np.clip((f - lo) / (hi - lo), 0, 1) ** gamma
    return (f * 255).astype(np.uint8)
```

Pipeline: `scene_fn() → tonemap() → FeedbackBuffer → ShaderChain → ffmpeg`

Per-scene gamma: default 0.75, solarize 0.55, posterize 0.50, bright scenes 0.85. Use `screen` blend (not `overlay`) for dark layers.

### Font Cell Height

macOS Pillow: `textbbox()` returns wrong height. Use `font.getmetrics()`: `cell_height = ascent + descent`. See `references/troubleshooting.md`.

### ffmpeg Pipe Deadlock

Never `stderr=subprocess.PIPE` with long-running ffmpeg — buffer fills at 64KB and deadlocks. Redirect to file. See `references/troubleshooting.md`.

### Font Compatibility

Not all Unicode chars render in all fonts. Validate palettes at init — render each char, check for blank output. See `references/troubleshooting.md`.

### Per-Clip Architecture

For segmented videos (quotes, scenes, chapters), render each as a separate clip file for parallel rendering and selective re-rendering. See `references/scenes.md`.

## Perintah kunci

```bash
# dependensi + cek ffmpeg
python3 -m pip install numpy scipy pillow
ffmpeg -version | head -1

# ekstrak audio / frame untuk analisis
ffmpeg -i input.mp4 -vn -ac 1 -ar 44100 tmp/audio.wav
ffmpeg -i input.mp4 -vf fps=12 tmp/frames/%04d.png

# render (satu skrip per proyek, contoh pola pipeline)
python3 ascii_video.py --mode video --in input.mp4 --out out.mp4 --fps 24 --cols 160

# encode ulang / mux bila audio terpisah
ffmpeg -i out.mp4 -i tmp/audio.wav -c:v copy -c:a aac -shortest final.mp4

# verifikasi
ffprobe -v error -show_entries format=duration,size:stream=width,height,r_frame_rate -of json final.mp4
```

## Performance Targets

| Component | Budget |
|-----------|--------|
| Feature extraction | 1-5ms |
| Effect function | 2-15ms |
| Character render | 80-150ms (bottleneck) |
| Shader pipeline | 5-25ms |
| **Total** | ~100-200ms/frame |

## Detail references

- `references/workflow.md` — Workflow
- `references/creative-direction.md` — Creative Direction
- `references/references.md` — References
- `references/creative-standard.md` — Creative Standard
- `references/architecture.md` — berkas pendukung skill ini
- `references/optimization.md` — berkas pendukung skill ini
- `references/creative-divergence-use-only-when-user-reque.md` — Creative Divergence (use only when user requests experimental/creative/unique output)
- `references/readme-panduan.md` — panduan asli (README skill ini)

## Jebakan

- **GEJALA**: gambar terlalu gelap lalu dikalikan `canvas * N`. **OBAT**: `tonemap()` persentil; highlight tidak clip.
- **GEJALA**: ffmpeg menggantung di encode panjang. **OBAT**: jangan `stderr=subprocess.PIPE`; tulis ke file log.
- **GEJALA**: tinggi sel font salah di macOS. **OBAT**: `font.getmetrics()` → `ascent + descent`.
- **GEJALA**: karakter tampil kotak kosong. **OBAT**: validasi palet di awal: render tiap karakter, buang yang kosong.
- **GEJALA**: beat visual bergeser makin akhir. **OBAT**: `-vsync cfr`, pad segmen ke jumlah frame pasti; cek `references/inputs.md` § drift.
- **GEJALA**: satu scene harus dirender ulang tetapi seluruh video ikut. **OBAT**: arsitektur per-clip (`references/scenes.md`).

## Guardrail

- Jangan pernah memakai pengali brightness linear; selalu tonemap adaptif.
- Jangan pernah memakai `stderr=PIPE` pada ffmpeg jangka panjang.
- Jangan memilih palet karakter tanpa uji render di font target.
- Jangan mengklaim video jadi tanpa memeriksa minimal 3 frame dan `ffprobe`.

## Kriteria selesai

- [ ] Mode dan parameter input/output tercatat; fps dan kolom konsisten.
- [ ] Audio dan visual sinkron (cek 3 titik: awal, tengah, akhir).
- [ ] Tidak ada frame gelap total atau karakter kosong; tonemap bekerja.
- [ ] `ffprobe` menunjukkan durasi/resolusi/fps sesuai target.
- [ ] Segmen bisa dirender ulang terpisah tanpa merusak segmen lain.

## Sumber

- https://ffmpeg.org/ffmpeg-filters.html
- https://pillow.readthedocs.io/en/stable/
- https://numpy.org/doc/stable/
- https://docs.scipy.org/doc/scipy/
