---
name: video-motion-arsenal
description: 'Use when building video or motion graphics pipelines.'
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [video, motion-graphics, hyperframes, remotion, ffmpeg, mp4]
triggers:
  - "render video dari HTML/CSS/JS atau template motion graphics (MP4 deterministik)"
  - "memilih repo yang tepat: hyperframes, remotion-dev/skills, atau OpenMontage"
  - "memverifikasi pipeline video di VPS tanpa GPU dengan ffprobe"
  - "menulis komposisi Remotion dengan panduan skill pack resmi"
metadata:
  hermes:
    category: creative
---

# Video & Motion Arsenal

Three upstream repos cover the HTML/React-to-MP4 and agentic-video space. Pick one, clone it, verify it renders locally, then author. This skill is the router plus the VPS-proven setup; the per-repo detail lives in `references/`.

| Repo | What it is | Stack | License | Use when |
| --- | --- | --- | --- | --- |
| `heygen-com/hyperframes` | HTML+GSAP → deterministic MP4 (no React required) | TypeScript, `hyperframes` npm CLI 0.10.23 | Apache-2.0 | You want HTML/CSS/JS motion graphics, captions, website→video |
| `remotion-dev/skills` | 14 agent skills (markdown) that teach an AI to write Remotion React video | TypeScript skill pack, v4.0.549 | none declared | You are already in a Remotion project and need agent guidance |
| `OpenMontageInc/OpenMontage` (old name `calesthio/OpenMontage` 301-redirects) | Agentic video studio: 13 pipelines, ~222 tool modules, 141 skills | Python 3 | AGPL-3.0 | You want end-to-end pipelines (script→assets→edit→render) |

## When to Use

- Rendering a video from HTML/CSS/JS (title cards, explainers, social clips) → hyperframes
- Motion graphics, shader transitions, animated captions, website-to-video
- Teaching an agent Remotion best practices before it writes React videos → remotion-dev/skills
- Multi-stage video production where an agent picks tools/providers per stage → OpenMontage
- A pipeline needs deterministic, frame-accurate output (not a screen recording)
- Bukan untuk: explainer matematika/geometri Manim (`manim-video`), gambar tunggal/meme (`meme-generation`), livestreaming, atau editing klip panjang dengan NLE.

Do **not** use for pure math/geometry explainers (→ `manim-video`), single images/memes (→ `meme-generation`), or livestreaming.

## Alur kerja

1. **Route by output type**, not by brand: static HTML motion → hyperframes; inside an existing Remotion repo → remotion skills; multi-stage production → OpenMontage. Check `references/sumber-repo.md` for the verified upstream table.
2. **Verify the upstream is live before trusting it** (a repo can be renamed/404): `curl -s -o /tmp/r.json -w '%{http_code}\n' https://api.github.com/repos/<owner>/<repo>` — 200 = ok; `301` = renamed, follow with `curl -sL` and record the new name; `404` = gone, write "repo tidak ada", do not invent.
3. **Clone shallow** into a workspace: `git clone --depth 1 https://github.com/<owner>/<repo>.git /root/repo-killer/<name>`.
4. **Install/isolate deps in scratch, never globally**: node CLIs via `npm install <pkg>` in `/tmp/uji-video`; Python repos in a venv. Never run third-party scripts that need network or credentials.
5. **Render the lightest local example end to end** and prove it with `ffprobe` (see gate 1). Skipping this is how you ship a skill that does not work.
6. **Only then author**: write the composition/HTML/React, `lint` it, render, inspect.
7. **Record versions you actually tested** (command output, not memory) back into the skill's `references/`.

## Perintah nyata

```sh
# 1) Cek repo hidup (200 ok / 301 pindah / 404 hilang)
curl -s -o /dev/null -w '%{http_code} %{url_effective}\n' -L https://api.github.com/repos/heygen-com/hyperframes

# 2) Clone tipis di workspace, bukan di $HOME
git clone --depth 1 https://github.com/heygen-com/hyperframes.git /tmp/uji-video/hyperframes

# 3) Pasang CLI di scratch dan lint komposisi
cd /tmp/uji-video/hyperframes && npm install --no-audit --no-fund
npx hyperframes lint .

# 4) Render lalu buktikan dengan ffprobe (bukan "kayaknya jalan")
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=codec_name,width,height,nb_read_frames -show_entries format=duration \
  -of default=noprint_wrappers=1 out.mp4
```

## Quality Gates (numbers, from real runs)

1. A render is only "done" when `ffprobe` reports the artifact: tested 1280×720, `h264`, `nb_frames=60`, `duration=2.000000` for a 2 s @ 30 fps composition.
2. `nb_frames == duration * fps` (±1 frame) — otherwise the root `data-duration`/`data-fps` was inferred wrong; set it explicitly on the root element.
3. `npx hyperframes lint .` must exit with `0 errors`. Warnings (`missing_data_no_timeline`) are still fix-worthy — they add a 45 s poll per render.
4. Python repo sanity: manifest/contract tests green — tested `328 passed` on OpenMontage's offline contract subset.
5. A skills-only repo is verified by structure: count `SKILL.md` files and quote one rule verbatim — remotion-dev/skills tested = 14 `SKILL.md`, 255 files, 2.0 MB.

## Jebakan

- `calesthio/OpenMontage` 301-redirect ke `OpenMontageInc/OpenMontage`; URL lama bisa gagal di klien tanpa `-L`.
- Repo bisa di-rename/di-404-kan; cek API dulu, jangan mengandalkan ingatan.
- `nb_frames` meleset ±1+ frame = `data-duration`/`data-fps` di root salah/inferred.
- Warning lint `missing_data_no_timeline` memperlambat render ~45 s walau tidak error.
- AGPL-3.0 (OpenMontage) mengikat distribusi turunan; Apache-2.0 (hyperframes) lebih longgar.
- Remotion butuh proyek React yang sudah ada; jangan pasang sebagai pengganti hyperframes untuk HTML biasa.
- Tanpa GPU di VPS, tetap bisa render HTML→MP4, tetapi jangan menjanjikan model video generatif.
- Menjalankan script pihak ketiga yang minta kredensial/network di luar scratch melanggar isolasi.

## References

- [sumber-repo.md](references/sumber-repo.md) — verified GitHub API table (status, language, stars, license, pushed_at) + OpenMontage redirect
- [remotion-dan-hyperframes.md](references/remotion-dan-hyperframes.md) — when HTML+GSAP beats React, the 14 remotion skills, verbatim rule
- [lisensi.md](references/lisensi.md) — per-repo license and what it means for reuse
- [batas-vps.md](references/batas-vps.md) — measured VPS numbers, what was and was NOT tested

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/pitfalls-symptom-fix.md` — Pitfalls (SYMPTOM → FIX)
- `references/verified-commands-run-on-this-vps-no-gpu.md` — Verified Commands (run on this VPS, no GPU)

## Sumber

- https://github.com/heygen-com/hyperframes
- https://github.com/remotion-dev/skills
- https://github.com/OpenMontageInc/OpenMontage
- https://www.remotion.dev/docs/
