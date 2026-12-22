# Procedure

## Procedure

1. **Pick the layer.** Static/interactive web page → GSAP skills (`references/resep-gsap-animasi.md`).
   A finished MP4 rendered from code → video-shotcraft (Remotion) or motionmaxxing (HTML + GSAP + Chrome).
   Only motion when a real page/product is the subject → video-shotcraft (it captures your real pages).
2. **Readiness gate before any video work.** In a motionmaxxing checkout run `bash scripts/providers.sh`
   (read-only, never installs). It reports chrome, ffmpeg, node, python modules, key, disk. Proceed only on `"ready": true`.
3. **GSAP: load from CDN, not a heavy install for pages.** For a page, load `dist/gsap.min.js` as a **classic script**
   (global `gsap`) from unpkg/jsDelivr; import ESM only from the full build. Registered plugins once per app.
4. **Author a deterministic frame.** Build a paused `gsap.timeline()` and `tl.progress(0.5)` (or a fixed seek) so a
   headless screenshot is reproducible — never screenshot a moving mid-play frame and call it the design.
5. **Serve + screenshot as proof.** `python3 -m http.server <port> --bind 127.0.0.1`, then shoot with
   `/root/hermes3d/cdp_shot.py <url> <out.png> 8` via `/root/hermes3d/venv/bin/python` (CDP, not `--screenshot`).
   Set a **free** `CDP_PORT` (9333 is often taken by another service). See `references/batas-vps.md`.
6. **Video: mind the low-core walls.** Remotion on a 2-core box needs `--concurrency=1` and a `chrome-headless-shell`
   binary via `--browser-executable` (recent Chrome dropped old headless). `git clone --depth 1` only; `npm install` in
   `template/` pulls Remotion + React (hundreds of MB) — budget for it.
7. **Check the film against the gates** (below), quoting the script's printed numbers in `NOTE.md`. A gate that fails
   is fixed, not argued. Never self-certify.
8. **Ship** the MP4 (1920×1080, 30 fps, h264) plus the editable `index.html` / Remotion source.

