---
name: pixel-art
description: "Use when turning photos into retro pixel art or loops."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Pixel Art

Convert any image into retro pixel art, then optionally animate it into a short
MP4 or GIF with era-appropriate effects (rain, fireflies, snow, embers).

Two scripts ship with this skill:

- `scripts/pixel_art.py` — photo → pixel-art PNG (Floyd-Steinberg dithering)
- `scripts/pixel_art_video.py` — pixel-art PNG → animated MP4 (+ optional GIF)

Each is importable or runnable directly. Presets snap to hardware palettes
when you want era-accurate colors (NES, Game Boy, PICO-8, etc.), or use
adaptive N-color quantization for arcade/SNES-style looks.

## Pemicu

- Pengguna ingin mengubah gambar/foto jadi pixel art retro, atau menyebut NES/Game Boy/PICO-8/C64/SNES.
- Butuh animasi loop pendek (hujan, malam, salju, embers) dari satu gambar pixel.
- Poster, sampul, sprite, karakter, avatar bergaya 8/16-bit.

**Bukan untuk:** sistem desain UI bergaya pixel (`design/pacman`); scene 16-bit dengan engine/sprite sheet (`retro-16bit-engine`); retouch foto biasa (`photo-edit-toolkit`).

## When to Use

- User wants retro pixel art from a source image
- User asks for NES / Game Boy / PICO-8 / C64 / arcade / SNES styling
- User wants a short looping animation (rain scene, night sky, snow, etc.)
- Posters, album covers, social posts, sprites, characters, avatars


## Preset Catalog

| Preset | Era | Palette | Block | Best for |
|--------|-----|---------|-------|----------|
| `arcade` | 80s arcade | adaptive 16 | 8px | Bold posters, hero art |
| `snes` | 16-bit | adaptive 32 | 4px | Characters, detailed scenes |
| `nes` | 8-bit | NES (54) | 8px | True NES look |
| `gameboy` | DMG handheld | 4 green shades | 8px | Monochrome Game Boy |
| `gameboy_pocket` | Pocket handheld | 4 grey shades | 8px | Mono GB Pocket |
| `pico8` | PICO-8 | 16 fixed | 6px | Fantasy-console look |
| `c64` | Commodore 64 | 16 fixed | 8px | 8-bit home computer |
| `apple2` | Apple II hi-res | 6 fixed | 10px | Extreme retro, 6 colors |
| `teletext` | BBC Teletext | 8 pure | 10px | Chunky primary colors |
| `mspaint` | Windows MS Paint | 24 fixed | 8px | Nostalgic desktop |
| `mono_green` | CRT phosphor | 2 green | 6px | Terminal/CRT aesthetic |
| `mono_amber` | CRT amber | 2 amber | 6px | Amber monitor look |
| `neon` | Cyberpunk | 10 neons | 6px | Vaporwave/cyber |
| `pastel` | Soft pastel | 10 pastels | 6px | Kawaii / gentle |

Named palettes live in `scripts/palettes.py` (see `references/palettes.md` for
the complete list — 28 named palettes total). Any preset can be overridden:

```python
pixel_art("in.png", "out.png", preset="snes", palette="PICO_8", block=6)
```

## Scene Catalog (for video)

| Scene | Effects |
|-------|---------|
| `night` | Twinkling stars + fireflies + drifting leaves |
| `dusk` | Fireflies + sparkles |
| `tavern` | Dust motes + warm sparkles |
| `indoor` | Dust motes |
| `urban` | Rain + neon pulse |
| `nature` | Leaves + fireflies |
| `magic` | Sparkles + fireflies |
| `storm` | Rain + lightning |
| `underwater` | Bubbles + light sparkles |
| `fire` | Embers + sparkles |
| `snow` | Snowflakes + sparkles |
| `desert` | Heat shimmer + dust |

## Invocation Patterns

### Python (import)

```python
import sys
import os
sys.path.insert(0, os.path.expanduser("~/.hermes/skills/creative/pixel-art/scripts"))
from pixel_art import pixel_art
from pixel_art_video import pixel_art_video

# 1. Convert to pixel art
pixel_art("/path/to/photo.jpg", "/tmp/pixel.png", preset="nes")

# 2. Animate (optional)
pixel_art_video(
    "/tmp/pixel.png",
    "/tmp/pixel.mp4",
    scene="night",
    duration=6,
    fps=15,
    seed=42,
    export_gif=True,
)
```

### CLI

```bash
cd ~/.hermes/skills/creative/pixel-art/scripts

python pixel_art.py in.jpg out.png --preset gameboy
python pixel_art.py in.jpg out.png --preset snes --palette PICO_8 --block 6

python pixel_art_video.py out.png out.mp4 --scene night --duration 6 --gif
```

## Pipeline Rationale

**Pixel conversion:**
1. Boost contrast/color/sharpness (stronger for smaller palettes)
2. Posterize to simplify tonal regions before quantization
3. Downscale by `block` with `Image.NEAREST` (hard pixels, no interpolation)
4. Quantize with Floyd-Steinberg dithering — against either an adaptive
   N-color palette OR a named hardware palette
5. Upscale back with `Image.NEAREST`

Quantizing AFTER downscale keeps dithering aligned with the final pixel grid.
Quantizing before would waste error-diffusion on detail that disappears.

**Video overlay:**
- Copies the base frame each tick (static background)
- Overlays stateless-per-frame particle draws (one function per effect)
- Encodes via ffmpeg `libx264 -pix_fmt yuv420p -crf 18`
- Optional GIF via `palettegen` + `paletteuse`

## Dependencies

- Python 3.9+
- Pillow (`pip install Pillow`)
- ffmpeg on PATH (only needed for video — Hermes installs package this)

## Pitfalls

- Pallet keys are case-sensitive (`"NES"`, `"PICO_8"`, `"GAMEBOY_ORIGINAL"`).
- Very small sources (<100px wide) collapse under 8-10px blocks. Upscale the
  source first if it's tiny.
- Fractional `block` or `palette` will break quantization — keep them positive ints.
- Animation particle counts are tuned for ~640x480 canvases. On very large
  images you may want a second pass with a different seed for density.
- `mono_green` / `mono_amber` force `color=0.0` (desaturate). If you override
  and keep chroma, the 2-color palette can produce stripes on smooth regions.
- `clarify` loop: call it at most twice per turn (style, then scene). Don't
  pepper the user with more picks.

## Alur kerja

1. Pilih preset era (tabel Preset Catalog) atau palet nama + block size.
2. Konversi via CLI/import `pixel_art`; sumber <100px di-upscale dulu.
3. Verifikasi jumlah warna dan ukuran blok pada PNG keluaran.
4. Bila perlu animasi: pilih scene, `duration`, `fps`, `seed`, lalu render MP4 (opsional GIF).
5. Cek MP4 dengan `ffprobe`; cek GIF/PNG ada dan non-nol.
6. Ulangi dengan `seed` lain bila kerapatan partikel kurang pada kanvas besar.

## Perintah nyata

```bash
cd /root/.hermes/skills/creative/pixel-art/scripts
python3 pixel_art.py in.jpg out.png --preset gameboy
python3 pixel_art.py in.jpg out.png --preset snes --palette PICO_8 --block 6
python3 pixel_art_video.py out.png out.mp4 --scene night --duration 6 --gif
python3 -c "from PIL import Image;im=Image.open('out.png');print(im.size,len(im.getcolors(100000) or []))"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 out.mp4
```

## Jebakan

Daftar lengkap ada di bagian Pitfalls di atas; yang paling sering kena:

- Kunci palet case-sensitive (`NES`, `PICO_8`, `GAMEBOY_ORIGINAL`); salah ketik = palet tidak ketemu.
- Sumber sangat kecil runtuh di block 8-10px; upscale dulu.
- `block`/`palette` harus int positif; pecahan merusak kuantisasi.
- `mono_green`/`mono_amber` memaksa `color=0.0`; override chroma pada area halus bisa jadi garis.
- Partikel animasi dituning untuk ~640x480; kanvas besar perlu seed/pass lain.
- Jangan tanya klarifikasi lebih dari 2x per turn (gaya lalu scene).
- Kuantisasi harus SETELAH downscale, bukan sebelumnya, agar dithering sejajar grid.

## Verifikasi
- PNG is created at the output path
- Clear square pixel blocks visible at the preset's block size
- Color count matches preset (eyeball the image or run `Image.open(p).getcolors()`)
- Video is a valid MP4 (`ffprobe` can open it) with non-zero size

## Attribution

Named hardware palettes and the procedural animation loops in `pixel_art_video.py`
are ported from [pixel-art-studio](https://github.com/Synero/pixel-art-studio)
(MIT). See `ATTRIBUTION.md` in this skill directory for details.

## Detail references
- `scripts/__init__.py` — berkas pendukung skill ini

## Verifikasi

- Jalankan `scripts/__init__.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/workflow.md` — Workflow

## Sumber

- https://github.com/Synero/pixel-art-studio — palet hardware + loop animasi prosedural (MIT)
- https://pillow.readthedocs.io/en/stable/reference/Image.html — `quantize`, `resize(NEAREST)`, `getcolors`
- https://ffmpeg.org/ffmpeg-filters.html — `palettegen`/`paletteuse` untuk GIF
- https://en.wikipedia.org/wiki/Floyd%E2%80%93Steinberg_dithering — dasar dithering error-diffusion
