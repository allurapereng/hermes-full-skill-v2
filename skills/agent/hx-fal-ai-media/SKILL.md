---
name: fal-ai-media
description: 'Use when fal.ai generates image, video or audio media.'
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags: [fal, image, video, audio, mcp, generation]
triggers: [generate image fal.ai, video fal.ai, fal-ai-mcp-server, text to speech fal]
dependencies: [fal-ai-mcp-server]
metadata:
  hermes:
    category: agent
    tags: [fal, image, video, audio, mcp, generation]
    related_skills: [wiro-seedream, comfyui, image-search]
---

# fal-ai-media

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/fal-ai-media/SKILL.md` (sumber asli).

# fal.ai Media Generation

Generate images, videos, and audio using fal.ai models via MCP.

## When to Activate

- User wants to generate images from text prompts
- Creating videos from text or images
- Generating speech, music, or sound effects
- Any media generation task
- User says "generate image", "create video", "text to speech", "make a thumbnail", or similar

## MCP Requirement

fal.ai MCP server must be configured. Add to `~/.claude.json`:

```json
"fal-ai": {
  "command": "npx",
  "args": ["-y", "fal-ai-mcp-server"],
  "env": { "FAL_KEY": "YOUR_FAL_KEY_HERE" }
}
```

Get an API key at [fal.ai](https://fal.ai).

## MCP Tools

The fal.ai MCP provides these tools:
- `search` — Find available models by keyword
- `find` — Get model details and parameters
- `generate` — Run a model with parameters
- `result` — Check async generation status
- `status` — Check job status
- `cancel` — Cancel a running job
- `estimate_cost` — Estimate generation cost
- `models` — List popular models
- `upload` — Upload files for use as inputs

---

## Image Generation

### Nano Banana 2 (Fast)
Best for: quick iterations, drafts, text-to-image, image editing.

```
generate(
  model_name: "fal-ai/nano-banana-2",
  input: {
    "prompt": "a futuristic cityscape at sunset, cyberpunk style",
    "image_size": "landscape_16_9",
    "num_images": 1,
    "seed": 42
  }
)
```

### Nano Banana Pro (High Fidelity)
Best for: production images, realism, typography, detailed prompts.

```
generate(
  model_name: "fal-ai/nano-banana-pro",
  input: {
    "prompt": "professional product photo of wireless headphones on marble surface, studio lighting",
    "image_size": "square",
    "num_images": 1,
    "guidance_scale": 7.5
  }
)
```

### Common Image Parameters

| Param | Type | Options | Notes |
|-------|------|---------|-------|
| `prompt` | string | required | Describe what you want |
| `image_size` | string | `square`, `portrait_4_3`, `landscape_16_9`, `portrait_16_9`, `landscape_4_3` | Aspect ratio |
| `num_images` | number | 1-4 | How many to generate |
| `seed` | number | any integer | Reproducibility |
| `guidance_scale` | number | 1-20 | How closely to follow the prompt (higher = more literal) |

### Image Editing
Use Nano Banana 2 with an input image for inpainting, outpainting, or style transfer:

```
# First upload the source image
upload(file_path: "/path/to/image.png")

# Then generate with image input
generate(
  model_name: "fal-ai/nano-banana-2",
  input: {
    "prompt": "same scene but in watercolor style",
    "image_url": "<uploaded_url>",
    "image_size": "landscape_16_9"
  }
)
```

---

## Video Generation

### Seedance 1.0 Pro (ByteDance)
Best for: text-to-video, image-to-video with high motion quality.

```
generate(
  model_name: "fal-ai/seedance-1-0-pro",
  input: {
    "prompt": "a drone flyover of a mountain lake at golden hour, cinematic",
    "duration": "5s",
    "aspect_ratio": "16:9",
    "seed": 42
  }
)
```

### Kling Video v3 Pro
Best for: text/image-to-video with native audio generation.

```
generate(
  model_name: "fal-ai/kling-video/v3/pro",
  input: {
    "prompt": "ocean waves crashing on a rocky coast, dramatic clouds",
    "duration": "5s",
    "aspect_ratio": "16:9"
  }
)
```

### Veo 3 (Google DeepMind)
Best for: video with generated sound, high visual quality.

```
generate(
  model_name: "fal-ai/veo-3",
  input: {
    "prompt": "a bustling Tokyo street market at night, neon signs, crowd noise",
    "aspect_ratio": "16:9"
  }
)
```

### Image-to-Video
Start from an existing image:

```
generate(
  model_name: "fal-ai/seedance-1-0-pro",
  input: {
    "prompt": "camera slowly zooms out, gentle wind moves the trees",
    "image_url": "<uploaded_image_url>",
    "duration": "5s"
  }
)
```

### Video Parameters

| Param | Type | Options | Notes |
|-------|------|---------|-------|
| `prompt` | string | required | Describe the video |
| `duration` | string | `"5s"`, `"10s"` | Video length |
| `aspect_ratio` | string | `"16:9"`, `"9:16"`, `"1:1"` | Frame ratio |
| `seed` | number | any integer | Reproducibility |
| `image_url` | string | URL | Source image for image-to-video |

---

## Audio Generation

### CSM-1B (Conversational Speech)
Text-to-speech with natural, conversational quality.

```
generate(
  mode
```

## When to Use
- Minta generate gambar dari prompt, edit gambar (inpainting/style transfer), atau buat thumbnail.
- Minta video text-to-video / image-to-video, atau audio TTS/musik/SFX.
- Butuh mencari model fal.ai, cek parameter, estimasi biaya, atau status job async.

Bukan untuk: generasi lokal tanpa akun fal (`comfyui`, `stable-diffusion`), atau gambar via Wiro/Seedream (`wiro-seedream`) bila diminta secara eksplisit.

## Alur kerja
1. Pastikan MCP `fal-ai` terpasang dan `FAL_KEY` ada di env; jangan cetak key.
2. `search`/`find` dulu untuk nama model + skema parameter yang berlaku (nama model sering berubah).
3. `estimate_cost` sebelum batch besar.
4. `generate` → jika async, `status`/`result` polling sampai selesai; simpan URL hasil.
5. Input lokal: `upload` → pakai `image_url` hasil upload.
6. Verifikasi berkas hasil (unduh; cek tipe/ukuran/durasi).

## Perintah nyata
```bash
# MCP server dijalankan client MCP, bukan shell interaktif
npx -y fal-ai-mcp-server
# panggilan REST langsung
curl -sS -X POST "https://fal.run/fal-ai/nano-banana-pro" \
  -H "Authorization: Key $FAL_KEY" -H "Content-Type: application/json" \
  -d '{"prompt":"studio product photo of headphones","image_size":"square","num_images":1}'
curl -sS "https://queue.fal.run/fal-ai/nano-banana-pro/requests/<request_id>" \
  -H "Authorization: Key $FAL_KEY"
file out.png; ffprobe -v error -show_entries format=duration -of csv=p=0 out.mp4
```
Config MCP:
```json
{"fal-ai":{"command":"npx","args":["-y","fal-ai-mcp-server"],"env":{"FAL_KEY":"<your-key>"}}}
```

## Jebakan
- Nama model di contoh bisa usang; selalu `find`/`search` dulu.
- `guidance_scale` tinggi = lebih literal, bukan lebih bagus; rentang 1–20.
- `seed` sama + prompt sama tidak menjamin output identik antar model/versi.
- Video/audio async: jangan panggil `generate` ulang saat polling; pakai `status`/`result`.
- `image_url` harus URL yang bisa diakses fal (hasil `upload`), bukan path lokal.
- Batch besar tanpa `estimate_cost` bisa boros; cek harga per model.
- Jangan simpan `FAL_KEY` di file skill/repo; pakai env atau secret manager.

## Verifikasi
- `find` mengembalikan skema parameter yang cocok dengan payload yang dikirim.
- Hasil `generate` punya URL; unduh → `file`/`ffprobe` menunjukkan tipe dan durasi benar.
- Ulang 2× dengan seed sama pada model yang mendukung; bandingkan output.

## Sumber
- https://fal.ai/docs
- https://github.com/fal-ai/fal-mcp
- https://fal.ai/models
- https://docs.fal.ai/
