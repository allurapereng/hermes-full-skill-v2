---
name: p5js
description: 'Use when p5.js sketches: gen art, shaders, interactive.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# p5.js Production Pipeline

## When to use

- User minta sketsa p5.js: creative coding, generative art, visualisasi interaktif, animasi kanvas, efek shader.
- Perlu export PNG/GIF/MP4/SVG, termasuk render headless resolusi tinggi.
- Proyek butuh 3D WebGL atau audio-reactive di browser.

- Bukan untuk: video motion offline non-kanvas (pakai `manim-video`/`hyperframes`) atau diagram arsitektur statis (pakai `architecture-diagram`).

## What's inside

Production pipeline for interactive and generative visual art using p5.js. Creates browser-based sketches, generative art, data visualizations, interactive experiences, 3D scenes, audio-reactive visuals, and motion graphics — exported as HTML, PNG, GIF, MP4, or SVG. Covers: 2D/3D rendering, noise and particle systems, flow fields, shaders (GLSL), pixel manipulation, kinetic typography, WebGL scenes, audio analysis, mouse/keyboard interaction, and headless high-res export.

## Modes

| Mode | Input | Output | Reference |
|------|-------|--------|-----------|
| **Generative art** | Seed / parameters | Procedural visual composition (still or animated) | `references/visual-effects.md` |
| **Data visualization** | Dataset / API | Interactive charts, graphs, custom data displays | `references/interaction.md` |
| **Interactive experience** | None (user drives) | Mouse/keyboard/touch-driven sketch | `references/interaction.md` |
| **Animation / motion graphics** | Timeline / storyboard | Timed sequences, kinetic typography, transitions | `references/animation.md` |
| **3D scene** | Concept description | WebGL geometry, lighting, camera, materials | `references/webgl-and-3d.md` |
| **Image processing** | Image file(s) | Pixel manipulation, filters, mosaic, pointillism | `references/visual-effects.md` § Pixel Manipulation |
| **Audio-reactive** | Audio file / mic | Sound-driven generative visuals | `references/interaction.md` § Audio Input |

## Stack

Single self-contained HTML file per project. No build step required.

| Layer | Tool | Purpose |
|-------|------|---------|
| Core | p5.js 1.11.3 (CDN) | Canvas rendering, math, transforms, event handling |
| 3D | p5.js WebGL mode | 3D geometry, camera, lighting, GLSL shaders |
| Audio | p5.sound.js (CDN) | FFT analysis, amplitude, mic input, oscillators |
| Export | Built-in `saveCanvas()` / `saveGif()` / `saveFrames()` | PNG, GIF, frame sequence output |
| Capture | CCapture.js (optional) | Deterministic framerate video capture (WebM, GIF) |
| Headless | Puppeteer + Node.js (optional) | Automated high-res rendering, MP4 via ffmpeg |
| SVG | p5.js-svg 1.6.0 (optional) | Vector output for print — requires p5.js 1.x |
| Natural media | p5.brush (optional) | Watercolor, charcoal, pen — requires p5.js 2.x + WEBGL |
| Texture | p5.grain (optional) | Film grain, texture overlays |
| Fonts | Google Fonts / `loadFont()` | Custom typography via OTF/TTF/WOFF2 |

### Version Note

**p5.js 1.x** (1.11.3) is the default — stable, well-documented, broadest library compatibility. Use this unless a project requires 2.x features.

**p5.js 2.x** (2.2+) adds: `async setup()` replacing `preload()`, OKLCH/OKLAB color modes, `splineVertex()`, shader `.modify()` API, variable fonts, `textToContours()`, pointer events. Required for p5.brush. See `references/core-api.md` § p5.js 2.0.

## Pipeline

Every project follows the same 6-stage path:

```
CONCEPT → DESIGN → CODE → PREVIEW → EXPORT → VERIFY
```

1. **CONCEPT** — Articulate the creative vision: mood, color world, motion vocabulary, what makes this unique
2. **DESIGN** — Choose mode, canvas size, interaction model, color system, export format. Map concept to technical decisions
3. **CODE** — Write single HTML file with inline p5.js. Structure: globals → `preload()` → `setup()` → `draw()` → helpers → classes → event handlers
4. **PREVIEW** — Open in browser, verify visual quality. Test at target resolution. Check performance
5. **EXPORT** — Capture output: `saveCanvas()` for PNG, `saveGif()` for GIF, `saveFrames()` + ffmpeg for MP4, Puppeteer for headless batch
6. **VERIFY** — Does the output match the concept? Is it visually striking at the intended display size? Would you frame it?

## Performance Targets

| Metric | Target |
|--------|--------|
| Frame rate (interactive) | 60fps sustained |
| Frame rate (animated export) | 30fps minimum |
| Particle count (P2D shapes) | 5,000-10,000 at 60fps |
| Particle count (pixel buffer) | 50,000-100,000 at 60fps |
| Canvas resolution | Up to 3840x2160 (export), 1920x1080 (interactive) |
| File size (HTML) | < 100KB (excluding CDN libraries) |
| Load time | < 2s to first frame |

## Detail references
- `references/critical-implementation-notes.md` — Critical Implementation Notes
- `references/workflow.md` — Workflow
- `references/creative-direction.md` — Creative Direction
- `references/references.md` — References
- `references/creative-standard.md` — Creative Standard
- `references/color-systems.md` — berkas pendukung skill ini
- `references/export-pipeline.md` — berkas pendukung skill ini
- `references/shapes-and-geometry.md` — berkas pendukung skill ini
- `references/troubleshooting.md` — berkas pendukung skill ini
- `references/typography.md` — berkas pendukung skill ini
- `scripts/export-frames.js` — berkas pendukung skill ini
- `scripts/render.sh` — berkas pendukung skill ini
- `scripts/serve.sh` — berkas pendukung skill ini
- `scripts/setup.sh` — berkas pendukung skill ini
- `templates/viewer.html` — halaman viewer sketsa

> Panduan asli (README skill ini) ada di `references/readme-panduan.md`.

## Jebakan

- **Versi tertukar**: 1.11.3 default; p5.js-svg butuh 1.x; p5.brush butuh 2.x + WEBGL.
- **`preload()` vs 2.x**: 1.x memakai `preload()` sinkron; 2.x memakai `async setup()`.
- **CDN = butuh internet**: untuk offline, vendored library ke satu berkas.
- **Audio diblokir autoplay**: mulai AudioContext/`getAudioContext().resume()` setelah gestur user.
- **Shader gagal compile**: wajib `precision mediump float;` di WEBGL; cek konsol.
- **Canvas raksasa memperlambat**: 3840×2160 untuk export saja; interaktif 1920×1080; particle count ikut tabel target.
- **Export frame**: `saveFrames()` menghasilkan deret PNG lalu digabung ffmpeg; jangan berharap `saveGif()` untuk kualitas tinggi.
- **`scripts/export-frames.js --help`**: cek argumen nyata dulu (jangan tebak).

## Sumber

- https://p5js.org/reference/ — referensi API 1.x/2.x (setup, draw, WEBGL, shader).
- https://p5js.org/ — contoh, tutorial, dan rilis.
- https://github.com/processing/p5.js — sumber dan catatan rilis (breaking change 2.x).
- https://github.com/zenozeng/p5.js-svg — output SVG (butuh p5.js 1.x).

## Verifikasi

- Jalankan `scripts/export-frames.js` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/creative-divergence-use-only-when-user-reque.md` — Creative Divergence (use only when user requests experimental/creative/unique output)
