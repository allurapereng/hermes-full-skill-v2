---
name: hyperframes
description: Use when rendering MP4/WebM video from HTML.
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# HyperFrames

HTML is the source of truth for video. A composition is an HTML file with `data-*` attributes for timing, a GSAP timeline for animation, and CSS for appearance. The HyperFrames engine captures the page frame-by-frame and encodes to MP4/WebM with FFmpeg.

**Complement to `manim-video`:** Use `manim-video` for mathematical/geometric explainers (equations, 3B1B-style). Use `hyperframes` for motion-graphics, talking-head with captions, product tours, social overlays, shader transitions, and anything driven by real video/audio media.

## When to Use

- User asks for a rendered video from text, a script, or a website
- Animated title cards, lower thirds, or typographic intros
- Captioned narration video (TTS + captions synced to waveform)
- Audio-reactive visuals (beat sync, spectrum bars, pulsing glow)
- Scene-to-scene transitions (crossfade, wipe, shader warp, flash-through-white)
- Social overlays (Instagram/TikTok/YouTube style)
- Website-to-video pipeline (capture a URL, produce a promo)
- Any HTML/CSS/JS animation that must render deterministically to a video file

Do **not** use this skill for:
- Pure math/equation animation (→ `manim-video`)
- Image generation or memes (→ `meme-generation`, image models)
- Live video conferencing or streaming
- Bukan untuk: coding remotion/after-effects project milik orang lain, atau memilih runtime video lintas repo (itu `video-motion-arsenal`); dan bukan untuk membuat slide HTML tanpa render video (itu `frontend-slides`).

## Alur Kerja

1. `npx hyperframes init <slug>` (atau tulis `index.html` dengan atribut `data-*` sesuai `references/composition.md`).
2. Susun adegan + timeline GSAP; durasi tiap adegan datang dari atribut `data-duration`/`data-start`, bukan dari CSS animation.
3. `npx hyperframes lint` sebelum preview/render — perbaiki semua error dulu, jangan render buta.
4. `npx hyperframes preview` untuk review; **matikan** sesudah selesai (server Next.js + worker Chrome tetap hidup).
5. `npx hyperframes render --output final.mp4` (opsional `--quality`, `--fps`, `--format webm`, `--docker`).
6. Verifikasi berkas hasil dengan `ffprobe`: durasi, resolusi, fps, ada/tidak audio; bandingkan dengan timeline.
7. `pkill -f "hyperframes.*preview"` dan cek `pgrep -af chrome-headless-shell` supaya CPU tidak terus terbakar di host tanpa GPU.

## Quick Reference

```bash
npx hyperframes init my-video               # scaffold a project
cd my-video
npx hyperframes lint                        # validate before preview/render
npx hyperframes preview                     # live-reload preview (long-lived server, port 3002)
npx hyperframes render --output final.mp4   # render to MP4
npx hyperframes doctor                      # diagnose environment issues
```

`preview` is a **long-lived** Next.js server that holds Chrome render workers open. Always stop it when done (see [Cleanup](#cleanup)) — a forgotten preview keeps idle `chrome-headless-shell` workers alive that, on GPU-less hosts (WSL, containers, CI), spin a CPU core each indefinitely via software WebGL (swiftshader).

Render flags: `--quality draft|standard|high` · `--fps 24|30|60` · `--format mp4|webm` · `--docker` (reproducible) · `--strict`.

Full CLI reference: [references/cli.md](references/cli.md).

## Setup (one-time)

```bash
bash "$(dirname "$(find ~/.hermes/skills -path '*/hyperframes/SKILL.md' 2>/dev/null | head -1)")/scripts/setup.sh"
```

The script:
1. Verifies Node.js >= 22 and FFmpeg are installed (prints fix instructions if not).
2. Installs the `hyperframes` CLI globally (`npm install -g hyperframes@>=0.4.2`).
3. Pre-caches `chrome-headless-shell` via Puppeteer — **required** for best-quality rendering via Chrome's `HeadlessExperimental.beginFrame` capture path.
4. Runs `npx hyperframes doctor` and reports the result.

See [references/troubleshooting.md](references/troubleshooting.md) if setup fails.

## Cleanup

`render` is one-shot (workers exit when it finishes). `preview` is **not** — it runs a background Next.js server that keeps Chrome workers resident until you stop it. Never leave one running: on GPU-less hosts each idle worker's swiftshader process pegs a CPU core, and a preview left open for days stacks up multiple.

Stop a preview when the user is done reviewing (or before starting a new one):

```bash
pkill -f "hyperframes.*preview"     # the Studio server (frees port 3002)
pkill -f chrome-headless-shell      # its render workers; only safe if nothing else uses them
```

If unsure whether other tools use `chrome-headless-shell`, check first: `pgrep -af chrome-headless-shell`. Recover a wedged host (many idle workers spinning CPU) the same way — see [references/troubleshooting.md](references/troubleshooting.md#runaway-cpu-from-leftover-preview-workers).

## Perintah Nyata

```bash
# 0. Cek prasyarat sebelum render (versi Node, FFmpeg, CLI, doctor)
node -v; ffmpeg -version | head -1
npx hyperframes doctor

# 1. Lint + render deterministik (draft dulu, high hanya untuk final)
npx hyperframes lint
npx hyperframes render --quality draft --fps 30 --output build/draft.mp4
npx hyperframes render --quality high  --fps 30 --format mp4 --output build/final.mp4

# 2. Verifikasi hasil: durasi/resolusi/fps + apakah ada audio
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,width,height,r_frame_rate \
  -of default=nw=1 build/final.mp4

# 3. Render WebM untuk web (ukuran lebih kecil)
npx hyperframes render --format webm --quality standard --output build/final.webm
ls -lh build/final.mp4 build/final.webm

# 4. Reproducible: jalankan di container dengan versi yang sama
npx hyperframes render --docker --output build/final-docker.mp4

# 5. Bersihkan preview + worker Chrome (wajib di host tanpa GPU)
pgrep -af chrome-headless-shell | wc -l
pkill -f "hyperframes.*preview"; pkill -f chrome-headless-shell
pgrep -af chrome-headless-shell | wc -l     # harus 0
```

## Jebakan

- **Preview ditinggal hidup.** Satu worker `chrome-headless-shell` memakan satu core CPU via swiftshader di host tanpa GPU; beberapa hari = beberapa core.
- **Render sebelum lint.** Error atribut `data-*`/timeline baru terlihat di hasil (frame diam/waktu melompat); `lint` jauh lebih murah.
- **Durasi diatur CSS animation.** Timeline GSAP + `data-*` adalah kontrak; animasi CSS yang menentukan waktu akan terpotong/bergeser saat capture.
- **`--quality high` untuk iterasi.** Mahal; pakai `draft` untuk review lalu `high` sekali untuk final.
- **Node < 22 atau tanpa FFmpeg.** `setup.sh` menolak; jangan paksa `npm i -g` lalu berharap jalan.
- **Mengira `preview` = `render`.** Preview menahan server/port 3002; render one-shot. Port bentrok = preview kedua gagal diam-diam.
- **Menganggap `render` meninggalkan worker.** Tidak; kalau CPU masih tinggi sesudah render, itu preview yang lupa dimatikan.

## References

- [composition.md](references/composition.md) — data attributes, timeline contract, non-negotiable rules, typography/asset rules
- [cli.md](references/cli.md) — every CLI command (init, capture, lint, validate, inspect, preview, render, transcribe, tts, doctor, browser, info, upgrade, benchmark)
- [gsap.md](references/gsap.md) — GSAP core API for HyperFrames (tweens, eases, stagger, timelines, matchMedia)
- [features.md](references/features.md) — captions, TTS, audio-reactive, marker highlighting, transitions (load on demand)
- [website-to-video.md](references/website-to-video.md) — 7-step capture-to-video workflow
- [troubleshooting.md](references/troubleshooting.md) — OpenClaw fix, env vars, common render errors

## Detail references
- `references/procedure.md` — Procedure
- `references/verification.md` — Verification

## Sumber upstream & status verifikasi

Diperiksa nyata pada 2026-12-08 lewat GitHub API + `git clone --depth 1`:

- Repo: `github.com/heygen-com/hyperframes` — HTTP **200**. Bahasa **TypeScript**, lisensi **Apache-2.0**,
  ~**97.3k** stars, `pushed_at` **2026-12-08T07:47:41Z**. Klon 420 MB / 11570 berkas. Commit teratas:
  `9c395a4 2026-12-08 fix(engine): a GPU render wider than 4096 encodes with libx264…`.
- Paket npm: **`hyperframes@0.10.23`** (`npm view hyperframes version license` → `0.10.23`, `Apache-2.0`,
  bin `hyperframes`). Monorepo `packages/*` semuanya versi 0.10.23 (cli/core/engine/producer/player/sdk/…).
- Repo memuat `skills/` (9 skill: hyperframes, hyperframes-cli, hyperframes-registry, media-use, figma,
  slideshow, style-sampling, reverse-any-video, remotion-to-hyperframes), **29 `SKILL.md`**, plugin agent
  (`plugin.json`, `.claude-plugin/`, `.cursor-plugin/`, `.codex-plugin/`), dan 585 dokumen `.mdx`.
- Sibling skill: `/root/.hermes/skills/creative/video-motion-arsenal` merutekan ketiga repo video
  (hyperframes + remotion-dev/skills + OpenMontageInc/OpenMontage) — pakai itu untuk memilih runtime.

## Verifikasi

- Jalankan `scripts/setup.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/heygen-com/hyperframes — repo engine + CLI, kontrak komposisi, contoh.
- https://registry.npmjs.org/hyperframes — metadata paket npm (versi, bin, lisensi, tarball).
- https://gsap.com/docs/v3/ — API timeline/tween GSAP yang dipakai komposisi.
- https://ffmpeg.org/ffmpeg.html — encoder/flag yang dipakai render (termasuk `libx264` dan batas dimensi).

## Detail references
- `references/pitfalls.md` — Pitfalls
- `references/pelajaran-baru-dari-uji-render-vps-tanpa-gpu.md` — Pelajaran baru dari uji render (VPS tanpa GPU)
