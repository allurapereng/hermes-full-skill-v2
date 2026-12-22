---
name: kanban-video-orchestrator
description: "Use when planning multi-agent video production via kanban."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- video
- kanban
- orchestration
- multi-agent
triggers:
- video multi-scene butuh tim agen khusus
- produksi video panjang dengan review bertahap
- merancang alur kanban untuk teaser, film pendek, atau music video
dependencies:
- hermes kanban CLI
- ffmpeg
- akses API TTS/gambar bila dipakai
metadata:
  hermes:
    category: creative
---

# Kanban Video Orchestrator

Bungkus permintaan video — dari teaser produk 15 detik sampai film naratif 5 menit,
music video, atau loop ASCII — dalam pipeline Kanban Hermes yang memecah pekerjaan ke
profil agen khusus.

Skill ini **tidak merender apa pun sendiri**. Ia meta-pipeline yang:

1. **Scopes** permintaan lewat discovery terarah
2. **Designs** tim yang sesuai (peran dan tool per peran) berdasarkan gaya
3. **Generates** skrip setup yang membuat profil Hermes, workspace proyek, dan tugas kanban awal
4. **Hands off** ke profil director, yang memecah tugas lewat kanban
5. **Monitors** eksekusi, membantu intervensi saat tugas macet/gagal

Render sebenarnya terjadi di dalam kanban lewat skill/tool yang cocok — `ascii-video`,
`manim-video`, `p5js`, `comfyui`, `touchdesigner-mcp`, `songwriting-and-ai-music`,
`heartmula`, API eksternal, atau Python biasa dengan PIL + ffmpeg.

## When to Use

- Video punya banyak scene/divisi (naskah, desain, animasi, audio, editor) yang lebih baik dikerjakan beberapa agen.
- Perlu pipeline yang bisa dipantau, dihentikan, dan diulang per scene (bukan satu skrip monolitik).
- Ingin membakukan produksi video berulang: teaser produk, explainer, music video, film pendek.
- Pengguna menyebut "kanban video", "pipeline video", "tim agen video", atau membagi produksi ke beberapa profil.
- Perlu review gate manusia di antara tahap.

- Bukan untuk: video prosedural satu proyek tanpa spesialis (tulis kode langsung atau pakai `ascii-video`/`manim-video`), konversi sekali jalan seperti mp4→GIF (ffmpeg langsung), keluaran gambar/GIF/audio saja (`ascii-art`, `meme-generation`, `songwriting-and-ai-music`), atau proyek yang sudah pas dengan satu skill render.

## When NOT to use this skill

- The video is one continuous procedural project that needs no specialists. Just write the code directly.
- The user wants a quick one-shot conversion (e.g. "convert this mp4 to a GIF") — use ffmpeg directly.
- The output is a static image, GIF, or audio-only artifact — use the matching specific skill (`ascii-art`, `gifs`, `meme-generation`, `songwriting-and-ai-music`).
- The work fits a single existing skill cleanly (e.g. a pure ASCII video — just use `ascii-video`).

## Alur kerja

1. **Discovery** — tanya minimal 3 hal: video apa (satu kalimat), durasi, rasio/platform. Jangan mulai tanpa ini.
2. **Klasifikasi gaya** — pilih kategori gaya (narrative, product, music, explainer, ASCII, instalasi) untuk menentukan pertanyaan lanjutan; baca `references/intake.md`.
3. **Tulis `brief.md`** — isi concept, scope, style, scenes, audio, deliverables dari `assets/brief.md.tmpl`; tunjukkan ke pengguna sebelum desain tim.
4. **Rancang tim** — 4–7 profil (director selalu ada) dari `references/role-archetypes.md`, petakan skill/tool lewat `references/tool-matrix.md`.
5. **Bootstrap** — tulis `plan.json`, lalu jalankan `scripts/bootstrap_pipeline.py plan.json --out setup.sh`; skrip membuat profil, workspace `~/projects/video-pipeline/<slug>/`, dan tugas kanban awal.
6. **Jalankan & pantau** — `hermes kanban watch --tenant <slug>` dan `scripts/monitor.py --tenant <slug>`; intervensi sesuai `references/monitoring.md`.
7. **Tutup** — verifikasi deliverable ada di workspace, cek `ffprobe`, dan laporkan scene yang belum diuji.

## Perintah kunci

```bash
# 1) generate setup.sh dari plan.json (skema ada di --help)
python3 scripts/bootstrap_pipeline.py plan.json --out setup.sh
bash setup.sh

# 2) pantau kanban proyek (tenant per proyek)
hermes kanban list --tenant <project-slug>
hermes kanban watch --tenant <project-slug>
hermes kanban show <task-id>
hermes kanban tail <task-id>

# 3) monitor otomatis untuk task macet / retry / deadlock
python3 scripts/monitor.py --tenant <project-slug> --interval 30
python3 scripts/monitor.py --tenant <project-slug> --once

# 4) verifikasi media
ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,r_frame_rate -of json out.mp4
```

Contoh tugas awal (dipakai skrip setup):

```bash
hermes kanban create "Direct production of <video title>" \
  --tenant <project-slug> \
  --workspace-kind dir --workspace-path /root/projects/video-pipeline/<slug> \
  --profile director
```

## Reference: worked examples

Six concrete pipelines covering very different video styles — narrative film,
product/marketing, music video, math/algorithm explainer, ASCII video, real-time
installation — showing how the same workflow yields very different teams and
task graphs. See **[references/examples.md](references/examples.md)**.

## Critical rules

1. **Discovery before action.** Never start generating a brief or team without
   asking at least the three baseline questions. A bad brief cascades through
   the entire pipeline.
2. **Match the team to the video.** Don't reuse the same 4-profile setup for
   every job. A music video that doesn't have a beat-analysis profile will
   misfire. A narrative film that doesn't have a writer profile will produce
   incoherent scenes. See `references/role-archetypes.md`.
3. **One workspace per project.** All profiles for a given video share the same
   `dir:` workspace. Tasks pass artifacts via shared filesystem and structured
   handoffs. **Every** `kanban_create` call passes
   `workspace_kind="dir"` + `workspace_path="<absolute project path>"`.
4. **Tenant every project.** Use a project-specific tenant
   (`--tenant <project-slug>`). Keeps the dashboard scoped and prevents
   cross-pollination with other ongoing kanbans.
5. **Respect existing skills.** When a scene fits an existing skill, the
   relevant renderer should load that skill via `--skill <name>` on its task
   or `always_load` in its profile. Do not re-derive what a skill already
   provides.
6. **The director never executes.** Even with the full `kanban + terminal +
   file` toolset, the director's `SOUL.md` rules forbid it from executing
   work itself. It decomposes and routes only — every concrete task becomes
   a `hermes kanban create` call to a specialist profile. The kanban
   orchestration guidance auto-injected into every kanban worker's system
   prompt spells this out further.
7. **Don't over-decompose.** A 30-second product video does NOT need 20 tasks.
   Aim for the smallest task graph that still parallelizes well and exposes the
   right human-review gates.
8. **Verify API keys BEFORE firing.** External APIs (TTS, image-gen,
   image-to-video) need keys in `${HERMES_HOME:-~/.hermes}/.env` or the user's secret store.
   A worker that hits a missing-key error wastes a task slot. The setup
   script's `check_key` helper aborts cleanly if a required key is missing.

## File map

```
SKILL.md                            ← this file (workflow + rules)
references/
  intake.md                         ← discovery question banks per style
  role-archetypes.md                ← role library (writer, designer, animator, …)
  tool-matrix.md                    ← skill + toolset mapping per role
  kanban-setup.md                   ← setup script structure & profile config
  monitoring.md                     ← watch + intervene patterns
  examples.md                       ← six worked pipelines
  workflow.md                       ← langkah workflow lengkap
assets/
  brief.md.tmpl                     ← brief skeleton
  setup.sh.tmpl                     ← setup script skeleton
  soul.md.tmpl                      ← profile personality skeleton
scripts/
  bootstrap_pipeline.py             ← generate setup.sh from brief + team JSON
  monitor.py                        ← polling + intervention helpers
```

## Jebakan

- **GEJALA**: worker langsung mati karena API key kosong. **OBAT**: `check_key` di setup.sh dan cek `.env` sebelum fire.
- **GEJALA**: task tidak menemukan artifact antar profil. **OBAT**: semua `kanban_create` wajib `workspace_kind="dir"` + `workspace_path` absolut yang sama.
- **GEJALA**: dashboard tercampur proyek lain. **OBAT**: `--tenant <slug>` di setiap perintah, termasuk `list/watch/create`.
- **GEJALA**: 20 task untuk video 30 detik, mayoritas menunggu. **OBAT**: task graph terkecil yang masih paralel; gabungkan tugas sepele.
- **GEJALA**: director mulai menulis kode/merender sendiri. **OBAT**: director hanya decompose/route; perbaiki `SOUL.md` bila melanggar.
- **GEJALA**: task RUNNING tanpa heartbeat 2+ menit. **OBAT**: `hermes kanban show <id>`, lalu `block` + `archive` dan buat task re-run.
- **GEJALA**: dua stack menumpuk di port yang sama (mailpit/redis). **OBAT**: cek port sebelum menjalankan proyek kedua.

## Guardrail

- Jangan pernah memulai produksi tanpa `brief.md` yang disetujui pengguna.
- Jangan pernah menaruh dua proyek dalam satu tenant atau satu workspace.
- Jangan pernah membiarkan director mengeksekusi render; ia hanya merutekan.
- Jangan mengklaim video selesai tanpa `ffprobe` pada file final dan daftar scene yang belum diuji.

## Kriteria selesai

- [ ] `brief.md` ada, disetujui, dan dirujuk semua task.
- [ ] Tim 4–7 profil sesuai gaya; director ada dan tidak mengeksekusi.
- [ ] `setup.sh` dihasilkan `bootstrap_pipeline.py` dan berjalan tanpa error.
- [ ] Semua task memakai tenant dan workspace proyek yang sama.
- [ ] File final lolos `ffprobe` (durasi, resolusi, fps) dan scene terverifikasi.

## Sumber

- https://hermes-agent.nousresearch.com/docs
- https://ffmpeg.org/ffmpeg.html
- https://docs.manim.community/
- https://p5js.org/
