# VPS limits (Linux, no GPU) — what actually works here

Environment probed 2026-12-08: `bash motionmaxxing/scripts/providers.sh` → `"ready": true`.
Reported: chrome `/usr/bin/google-chrome`, ffmpeg `4.4.2`, ffprobe present, node `v26.7.0`,
python3 `3.14.9` (numpy 2.5.5, PIL 13.0.0), disk free **279.9 GB**, **no** ElevenLabs key, **no** Codex image-gen.

## What runs without a GPU
- **GSAP web animation** — pure JS, trivially fine. Screenshot proof via Chrome headless + CDP.
- **motionmaxxing scripts** — zero-dependency node (`render.mjs`, `lint.mjs`, `sync.mjs`, `brand.mjs`, `fetch_logo.mjs`)
  + python (`look.py`, `mix.py`, `precedent.py`, `blind_review.py`). `render.mjs` draws DOM frames through Chrome +
  ffmpeg. `node --check` passed on `render.mjs`, `lint.mjs`, `sync.mjs`, `runtime/motion.js`.
- **video-shotcraft stills** — `remotion still` renders a single frame on a 2-core box (tested by upstream: 2 cores, Node 22).

## Hard limits (must work around)
- **No GPU → WebGL is slow.** motionmaxxing `hero3d` (Three.js) renders **~7–11 fps** on CPU. Budget render time
  accordingly; keep 3D to the hero moment, not the whole film.
- **Low-core Remotion:** use `--concurrency=1`. System Chromium fails to launch (recent Chrome dropped old headless) —
  use a `chrome-headless-shell` binary with `--browser-executable=<path>`. If `remotion.media` is blocked the
  auto-download fails, so ship the headless shell yourself.
- **video-shotcraft install is heavy:** `template/` pulls Remotion 4.0.484 + React 19 (hundreds of MB). Use
  `git clone --depth 1`; expect a long `npm install`. Workbench (`workbench/`) is Vite + Remotion Player.
- **Optional features need keys/services** (not available here): `voice.py`/`mix.py` music→ **ElevenLabs key**;
  `imagegen.py` surface plates → **Codex CLI image generation**; SFX → network fetch from Freesound.

## Chrome headless screenshot recipe (the one that works)
- Use **CDP**, not CLI `--screenshot` / `--headless=new` (those give a blank canvas; only visible DOM via CDP is real).
- Tool: `/root/hermes3d/cdp_shot.py <url> <out.png> [wait_s]`, run with `/root/hermes3d/venv/bin/python`.
- **Set a free `CDP_PORT`.** Default 9333 was already owned by another service → `chrome_mulai()` raised
  `"chrome tidak membuka port debug"`; `CDP_PORT=9444` worked.
- Serve the page with `python3 -m http.server <port> --bind 127.0.0.1` as a **background job** (the harness rejects
  `&`), then shoot.
- Sanity on the PNG: 1280×720, **> 30 KB** and **> 1,000 unique colors** passes; near-blank fails. Probe measured
  68,953 B / 1,964 colors.

## Proven need to fetch at build time
- `unpkg.com/gsap@3.15.1/dist/gsap.min.js` returned **200** (73,357 B) — CDN access worked from this VPS.
- `npm view gsap version` → **3.15.1**; `npm pack gsap` → **1,701,887 B** tarball.
