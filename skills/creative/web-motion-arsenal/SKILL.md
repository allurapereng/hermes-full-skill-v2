---
name: web-motion-arsenal
description: "Use when building web or video motion with GSAP."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Web Motion Arsenal

Three MOTION repos merged into one decision + build path: **GSAP official AI skills**
(`greensock/gsap-skills`) for browser/JS animation, **video-shotcraft** (`Vincentwei1021/video-shotcraft`)
for cinematic product videos rendered with Remotion, and **motionmaxxing** (`Tejashmakwana/motionmaxxing`)
for turning "AI-slop" motion into motion-designer-grade films with number-checked gates.
All three are agent-skill repos; motionmaxxing additionally ships a seek-safe GSAP runtime + Chrome/ffmpeg render pipeline.

## Pemicu

- Pengguna minta animasi web/JS (timeline, stagger, easing, ScrollTrigger, parallax) tanpa menyebut library.
- Pengguna minta rekomendasi library animasi atau animasi untuk React/Vue/Svelte/vanilla.
- Pengguna minta video promo/launch/sting/kinetic-type (MP4), atau menilai video AI "mid" lalu memperbaikinya.
- Butuh resep shot motion (124 kartu / 150 shot) atau workbench edit ala CapCut.

**Bukan untuk:** video matematika/Manim (`manim-video`); komposisi HTML→video lain (`hyperframes`); poster/ilustrasi diam (`hermes-artifex`).

## When to Use

- User asks for a **JavaScript/browser animation** (timeline, stagger, easing, ScrollTrigger, parallax) — no library named.
- User asks to **recommend an animation library** or to animate React/Vue/Svelte/vanilla.
- User wants a **product promo / launch film / brand sting / kinetic-type video** (MP4 output).
- User wants an **existing "mid" AI video rated and repaired** (slop → maxxed) with evidence.
- User needs **motion shot recipes** (124 cards / 150 shots) or a CapCut-style edit workbench.
- Runs on a **GPU-less VPS**: everything here renders with Chrome headless + ffmpeg on CPU (WebGL is slow, see batas-vps).


## Quality Gates (numbers, from motionmaxxing's measured corpus)

- **Median move = 10 frames (≈0.33 s @30fps).** Entries 11–12 f, opacity 6 f, blur 7–8 f.
- **No dead frames:** at most **3 consecutive flat frames** in a run (gate G2); pros move on ~**99%** of frames in a 3–7 s beat.
- **End hold ≤ 1.4 s**, and the final shot is **≤ 25%** of the whole film (gate G3).
- **Transform over fade:** measured **3,392 transform entries vs 584 opacity fades** — arrive by moving, not by dissolving.
- **Easing direction:** land **decelerates** (~58% ease-out); leave **accelerates** (~37% ease-in). Overshoot **< 9%**.
- **Nothing grows from zero:** arrivals decelerate from oversize (logos crash in from ~3.5×).
- **Cut on motion:** ~**96%** hard cuts, ~20 per moment; never a default fade-to-black.
- **No page chrome** (gate G5): no corner labels, tracked-caps tags, counters, timecodes, progress bars, kicker-over-headline.
- **Output spec:** video-shotcraft = MP4 1920×1080, 30 fps, h264. WebGL hero on CPU-only = **~7–11 fps** (render budget).
- **Screenshot proof:** 1280×720 PNG, expect **> 1,000 unique colors** and **> 30 KB**; a near-blank frame fails.

## Pitfalls — SYMPTOM → FIX

- **SYMPTOM** headless screenshot is black / blank canvas → **FIX** shoot over CDP (`cdp_shot.py`), not CLI
  `--screenshot`/`--headless=new`; keep swiftshader flags (`--use-angle=swiftshader --enable-unsafe-swiftshader`).
- **SYMPTOM** `chrome_mulai() … "chrome tidak membuka port debug"` → **FIX** the CDP port is occupied; export a free
  `CDP_PORT` (the failure was port 9333 already owned by another process; 9444 worked).
- **SYMPTOM** `import gsap from "https://unpkg.com/gsap@…/index.js"` gives a tiny re-export / module errors →
  **FIX** load `dist/gsap.min.js` as a classic `<script>` (global `gsap`) for pages; import ESM only from the full dist.
- **SYMPTOM** Remotion aborts `"Maximum for --concurrency is N"` → **FIX** pass `--concurrency=1`.
- **SYMPTOM** Remotion can't launch system Chrome (old headless removed) → **FIX** point `--browser-executable` at a
  local `chrome-headless-shell`; if `remotion.media` is blocked the auto-download fails, ship the binary yourself.
- **SYMPTOM** motion reads "floaty/thrown" or "grown from nothing" → **FIX** land with `power3.out`, leave with
  `power2.in`, arrive from oversize; never scale-up from 0.
- **SYMPTOM** `npm pack gsap` is heavy (~1.66 MB) → **FIX** for pages use the CDN dist (~72 KB), not the whole package.

## Tested Commands

```bash
# 1. Real published version of GSAP (no install)
npm view gsap version                                   # -> 3.15.1

# 2. Tarball size if you do install (recorded 1,701,887 B)
cd /tmp && npm pack gsap                                # -> gsap-3.15.1.tgz

# 3. CDN dist used by the page (200 = reachable, ~72 KB)
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" \
  https://unpkg.com/gsap@3.15.1/dist/gsap.min.js        # -> 200 73357

# 4. Deterministic headless proof (CDP, free port). Recorded: ok shot.png 68953
python3 -m http.server 8721 --bind 127.0.0.1 &          # run as a background job
CDP_PORT=9444 /root/hermes3d/venv/bin/python \
  /root/hermes3d/cdp_shot.py http://127.0.0.1:8721/index.html shot.png 8

# 5. Environment readiness for video work (motionmaxxing; read-only)
cd /root/repo-killer/motionmaxxing && bash scripts/providers.sh   # -> "ready": true
```

See `references/` for repo provenance, GSAP recipes, licensing, and the exact VPS limits.

## Alur kerja

1. Tentukan jalur: web/GSAP, video Remotion (video-shotcraft), atau repair dengan gate motionmaxxing.
2. Cek kesiapan: `npm view gsap version`, `ffmpeg -version`, Chrome headless; `bash scripts/providers.sh` untuk motionmaxxing.
3. Web: muat `dist/gsap.min.js` sebagai `<script>` klasik (global `gsap`); jangan import ESM re-export dari unpkg.
4. Proof visual: screenshot lewat CDP di port bebas (`cdp_shot.py`), bukan `--headless=new`.
5. Video: render `--concurrency=1`, lalu verifikasi `ffprobe` (1920×1080, 30 fps, h264).
6. Ukur gate: ≤3 frame datar beruntun, end hold ≤1.4 s, screenshot >30 KB dan >1.000 warna unik.

## Perintah nyata

```bash
npm view gsap version
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" https://unpkg.com/gsap@3.15.1/dist/gsap.min.js
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames -of csv=p=0 out.mp4
python3 -c "from PIL import Image; im=Image.open('shot.png').convert('RGB'); print(len(im.getcolors(1000000) or []), __import__('os').path.getsize('shot.png'))"
CDP_PORT=9444 python3 /root/hermes3d/cdp_shot.py http://127.0.0.1:8721/index.html shot.png 8
```

## Jebakan

Daftar lengkap ada di bagian Pitfalls di atas; yang paling sering kena:

- Layar hitam/blank di headless → ambil via CDP, pertahankan `--use-angle=swiftshader --enable-unsafe-swiftshader`.
- "chrome tidak membuka port debug" → port CDP terpakai; ganti `CDP_PORT` (9333 gagal, 9444 jalan).
- `npm pack gsap` ~1,66 MB; untuk halaman cukup dist CDN ~72 KB.
- Remotion `Maximum for --concurrency is N` → `--concurrency=1`; Chrome sistem lama tidak jalan → tunjuk `chrome-headless-shell`.
- WebGL hero di VPS tanpa GPU hanya ~7–11 fps → hitung budget render sebelum menjanjikan durasi.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/procedure.md` — Procedure

## Sumber

- https://github.com/greensock/gsap-skills — skill resmi GSAP (timeline, ScrollTrigger, plugin)
- https://github.com/Vincentwei1021/video-shotcraft — resep shot video produk + Remotion
- https://github.com/Tejashmakwana/motionmaxxing — gate motion terukur + runtime GSAP seek-safe
- https://gsap.com/docs/v3/ — dokumentasi API GSAP (easing, timeline, context)
