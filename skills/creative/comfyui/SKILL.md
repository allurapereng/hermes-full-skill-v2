---
name: comfyui
description: 'Use when generating media with ComfyUI workflows.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [comfyui, diffusion, workflow, image, video]
triggers:
  - "generate gambar/video/audio lewat workflow ComfyUI"
  - "menjalankan workflow JSON yang butuh custom node/model"
  - "cek server, hardware, queue, dan output ComfyUI"
dependencies:
  - "comfy-cli (pipx/uvx) untuk lifecycle"
  - "server ComfyUI lokal di 127.0.0.1:8188 atau Comfy Cloud"
metadata:
  hermes:
    category: creative
---

# ComfyUI

Generate images, video, audio, and 3D content through ComfyUI using the
official `comfy-cli` for setup/lifecycle and direct REST/WebSocket API
for workflow execution.

## When to Use

- User asks to generate images with Stable Diffusion, SDXL, Flux, SD3, etc.
- User wants to run a specific ComfyUI workflow file
- User wants to chain generative steps (txt2img → upscale → face restore)
- User needs ControlNet, inpainting, img2img, or other advanced pipelines
- User asks to manage ComfyUI queue, check models, or install custom nodes
- User wants video/audio/3D generation via AnimateDiff, Hunyuan, Wan, AudioCraft, etc.

- Bukan untuk: inference LLM teks (pakai `llama-cpp`/`vllm`), mengunduh model saja (`huggingface-hub`), atau mengedit video dengan ffmpeg tanpa workflow ComfyUI.

## Alur kerja

1. Deteksi lingkungan: `command -v comfy`; `curl -s http://127.0.0.1:8188/system_stats`; `python scripts/hardware_check.py`.
2. Belum ada server: `bash scripts/comfyui_setup.sh` (default auto-deteksi GPU; `--nvidia`/`--amd`/`--m-series`/`--cpu` bila perlu), atau `comfy --skip-prompt launch --background`.
3. Health check: `python scripts/health_check.py --smoke-test`.
4. Siapkan workflow dalam format API (Workflow → Export (API)); jangan format editor.
5. Cek dependensi: `python scripts/check_deps.py workflow_api.json`; pasang node yang hilang dengan `comfy node install <name>` atau `python scripts/auto_fix_deps.py`.
6. Jalankan: `python scripts/run_workflow.py --workflow workflow_api.json --args '{"prompt": "a cat", "seed": 42}' --output-dir ./outputs --ws`.
7. Untuk job panjang: `python scripts/ws_monitor.py --previews ./previews` atau `python scripts/fetch_logs.py --tail-queue`.
8. Kelola queue bila perlu: `curl -s http://127.0.0.1:8188/queue`, `POST /interrupt`, `POST /free`.

## Architecture: Two Layers

- `references/architecture-two-layers.md`
## Quick Start

### Detect environment

```bash
# What's available?
command -v comfy >/dev/null 2>&1 && echo "comfy-cli: installed"
curl -s http://127.0.0.1:8188/system_stats 2>/dev/null && echo "server: running"

# Can this machine run ComfyUI locally? (GPU/VRAM/disk check)
python scripts/hardware_check.py
```

If nothing is installed, see **Setup & Onboarding** below — but always run the
hardware check first.

### One-line health check

```bash
python scripts/health_check.py
# → JSON: comfy_cli on PATH? server reachable? at least one checkpoint? smoke-test passes?
```

## Image Upload (img2img / Inpainting)

- `references/image-upload-img2img-inpainting.md`
## Cloud Specifics

- `references/cloud-specifics.md`
## Queue & System Management

```bash
# Local
curl -s http://127.0.0.1:8188/queue | python -m json.tool
curl -X POST http://127.0.0.1:8188/queue -d '{"clear": true}'    # cancel pending
curl -X POST http://127.0.0.1:8188/interrupt                      # cancel running
curl -X POST http://127.0.0.1:8188/free \
  -H "Content-Type: application/json" \
  -d '{"unload_models": true, "free_memory": true}'

# Cloud — same paths under /api/, plus:
python scripts/fetch_logs.py --tail-queue --host https://cloud.comfy.org
```

## Verification Checklist

Use `python scripts/health_check.py` to run the whole list at once. Manual:

- [ ] `hardware_check.py` verdict is `ok` OR the user explicitly chose Comfy Cloud
- [ ] `comfy --version` works (or `uvx --from comfy-cli comfy --help`)
- [ ] `curl http://HOST:PORT/system_stats` returns JSON
- [ ] `comfy model list` shows at least one checkpoint (local) OR
      `/api/experiment/models/checkpoints` returns models (cloud)
- [ ] Workflow JSON is in API format
- [ ] `check_deps.py` reports `is_ready: true` (or only `node_check_skipped`
      on cloud free tier)
- [ ] Test run with a small workflow completes; outputs land in `--output-dir`

## Detail references
- `references/setup-onboarding.md` — Setup & Onboarding
- `references/core-workflow.md` — Core Workflow
- `references/pitfalls.md` — Pitfalls
- `references/what-s-in-this-skill.md` — What's in this skill
- `references/decision-tree.md` — Decision Tree
- `references/official-cli.md` — berkas pendukung skill ini
- `references/rest-api.md` — berkas pendukung skill ini
- `references/template-integrity.md` — berkas pendukung skill ini
- `references/workflow-format.md` — berkas pendukung skill ini
- `scripts/_common.py` — berkas pendukung skill ini
- `scripts/auto_fix_deps.py` — berkas pendukung skill ini
- `scripts/comfyui_setup.sh` — berkas pendukung skill ini
- `scripts/extract_schema.py` — berkas pendukung skill ini

## Jebakan

- Hanya workflow **API format** yang diterima; format editor (array `nodes`/`links`) ditolak.
- Server harus hidup; `comfy launch --background` lalu cek `/system_stats`.
- Nama model case-sensitive dan menyertakan ekstensi; cek `comfy model list`.
- `class_type not found` = custom node belum terpasang; jalankan `check_deps.py`, lalu `auto_fix_deps.py`/`comfy node install`.
- "no workspace found": pakai `comfy --workspace /path/to/ComfyUI` atau `comfy set-default`.
- Cloud free tier: `/api/prompt`, `/api/view`, `/api/upload/*`, `/api/object_info` balas 403 — jangan dibaca sebagai model kosong.
- Video/audio punya timeout lebih panjang (default 900 dtk); set `--timeout` eksplisit untuk job berat.
- Workflow JSON dari sumber tak dikenal = eksekusi kode (custom node Python); periksa dulu.
- Seed `-1` atau `--randomize-seed` akan mengacak; seed aktual dicatat di stderr.
- Jangan matikan proteksi path-traversal pada output; nama file dari server bisa keluar dari `--output-dir`.

## Verifikasi
- `python scripts/health_check.py --smoke-test` harus melaporkan server, checkpoint, dan round-trip sukses.
- `check_deps.py` mengembalikan `is_ready: true` (atau hanya `node_check_skipped` di cloud free tier).
- Jalankan workflow kecil 2× dengan seed sama; output harus konsisten (jumlah/file deterministik).
- Cek file output benar-benar ada dan >0 byte: `ls -l ./outputs && file ./outputs/*`.
- Uji workflow salah (node hilang) harus gagal dengan nama node yang jelas, bukan sukses palsu.

## Sumber
- https://github.com/comfyanonymous/ComfyUI
- https://docs.comfy.org/
- https://docs.comfy.org/development/comfyui-server/comms_routes
- https://github.com/Comfy-Org/ComfyUI-Manager
