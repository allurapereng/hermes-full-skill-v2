---
name: stable-diffusion
description: 'Use when generate gambar, inpainting, img2img Diffusers.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, diffusion, diffusers, stable-diffusion, image-generation, flux]
triggers:
  - diffusers pipeline
  - stable diffusion 3.5
  - FLUX.1-dev
  - inpainting img2img
  - VRAM gambar GPU
dependencies:
  - python>=3.11
  - diffusers>=0.43
  - torch
  - transformers
  - accelerate
metadata:
  hermes:
    category: mlops
---

# Stable Diffusion / Diffusers Image Generation

Panduan generate gambar dengan HuggingFace **Diffusers** (versi PyPI saat run: **0.43.0**, Python ≥3.11).
Mencakup SD 1.5, SDXL, SD 3.5 Large/Medium, dan FLUX.1-dev — semuanya lewat pipeline yang sama.

## When to use

- Text-to-image, image-to-image, atau inpainting dari skrip Python (bukan hanya UI).
- Butuh kontrol memori GPU (CPU offload, attention slicing, kuantisasi) untuk VRAM terbatas.
- Memilih model: SD 1.5 (cepat/ringan), SDXL (kualitas/ekosistem LoRA), SD 3.5 (kualitas teks),
  FLUX.1-dev (kualitas tertinggi, VRAM besar).
- Batch generation dari banyak prompt atau `num_images_per_prompt`.

Bukan untuk: editing foto presisi (pakai `image-edit-arsenal`/inpainting khusus), video generation
(pakai model video), atau inference LLM (pakai `serving-llms-vllm`). Untuk layanan API tanpa GPU lokal,
pakai app cloud (mis. `inference-sh-cli`).

## Langkah kerja

1. Pasang: `pip install diffusers transformers accelerate torch` (plus `pillow`, `safetensors`).
   Untuk kuantisasi: `bitsandbytes`/`torchao`; xformers opsional.
2. Pilih model sesuai VRAM:
   | Model | ID | Perkiraan VRAM (fp16, tanpa offload) |
   |---|---|---|
   | SD 1.5 | `stable-diffusion-v1-5/stable-diffusion-v1-5` | ~4 GB |
   | SDXL | `stabilityai/stable-diffusion-xl-base-1.0` | ~8 GB |
   | SD 3.5 Large | `stabilityai/stable-diffusion-3.5-large` (gated) | ~18 GB+ |
   | FLUX.1-dev | `black-forest-labs/FLUX.1-dev` (gated) | ~24 GB+ |
   Angka = perkiraan lapangan; ukur dengan `nvidia-smi` dan turunkan dengan offload.
3. Muat pipeline: `AutoPipelineForText2Image.from_pretrained(id, torch_dtype=torch.float16)`
   (atau `DiffusionPipeline` untuk komponen khusus). Model gated butuh `hf auth login` + lisensi diterima.
4. Untuk memori terbatas: `pipe.enable_model_cpu_offload()` (satu GPU), `enable_sequential_cpu_offload()`
   (lebih agresif/lambat), `enable_attention_slicing()`, `enable_vae_slicing()/enable_vae_tiling()`.
5. Generate: `pipe(prompt, num_inference_steps=..., guidance_scale=...).images[0]`, lalu `.save()`.
6. Untuk img2img/inpainting pakai `AutoPipelineForImage2Image` / `AutoPipelineForInpainting` dengan
   `strength` dan `mask_image` (putih = area di-inpaint).
7. Evaluasi hasil (seed dicatat), lalu ulangi dengan seed sama untuk reproduksi.

## Contoh

```python
import torch
from diffusers import AutoPipelineForText2Image

pipe = AutoPipelineForText2Image.from_pretrained(
    "stabilityai/stable-diffusion-xl-base-1.0",
    torch_dtype=torch.float16, variant="fp16",
)
pipe = pipe.to("cuda")          # atau pipe.enable_model_cpu_offload() bila VRAM sempit
img = pipe(
    prompt="a watercolor painting of a mountain lake at dawn",
    negative_prompt="blurry, low quality",
    num_inference_steps=30, guidance_scale=5.0,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]
img.save("hasil.png")
```

```python
# img2img / inpainting (AutoPipeline memilih kelas yang cocok)
from diffusers import AutoPipelineForImage2Image, AutoPipelineForInpainting
from PIL import Image

i2i = AutoPipelineForImage2Image.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=torch.float16).to("cuda")
out = i2i(prompt="watercolor style", image=Image.open("in.jpg").resize((512,512)),
          strength=0.75, num_inference_steps=50).images[0]

inp = AutoPipelineForInpainting.from_pretrained(
    "runwayml/stable-diffusion-inpainting", torch_dtype=torch.float16).to("cuda")
out2 = inp(prompt="a red car", image=Image.open("photo.jpg"),
           mask_image=Image.open("mask.png"), num_inference_steps=50).images[0]
```

## Edge case

- **OOM** → `enable_model_cpu_offload()`; turunkan resolusi; `enable_vae_tiling()`; atau pindah ke SD 1.5/SDXL.
- **Model gated 401/403** → terima lisensi di halaman model dan login HF (`huggingface-cli login`).
- **Hasil hitam** → fp16 pada GPU tidak mendukung? coba `torch.float32` atau `bfloat16`; cek VAE.
- **`enable_model_cpu_offload` hanya 1 GPU** → multi-GPU tidak didukung mode itu; pakai `device_map`/`balanced` atau satu GPU.
- **VAE slicing/tiling** → hanya untuk decode besar; jangan dianggap pengganti offload.
- **Seed tidak reproducible** → buat `torch.Generator(device)` baru per panggilan dan catat seed.
- **Negative prompt/guidance** → SD 3.5/FLUX memakai guidance berbeda (FLUX sering `guidance_scale=3.5` dan
  tidak butuh negative prompt); cek kartu model, jangan menyalin setelan SD1.5.
- **Lisensi** → SD 3.5/FLUX punya lisensi khusus/komersial; cek sebelum produksi.

## Guardrail

- Jangan menimpa berkas output; pakai nama unik + seed di nama berkas.
- Cek lisensi model (terutama SD 3.5 Large/FLUX) sebelum pemakaian komersial.
- Batasi batch/resolusi sesuai VRAM; simpan prompt & seed agar hasil bisa diaudit.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- Satu gambar tersimpan dan bisa dibuka; resolusi sesuai permintaan.
- Prompt, model ID, seed, steps, guidance tercatat; menjalankan ulang seed sama menghasilkan gambar mirip.
- VRAM puncak terukur (`nvidia-smi`) dan tidak OOM pada panjang batch yang diklaim.

## Architecture overview

Pipeline (orchestration) memuat Model neural net (UNet/Transformer noise prediction, VAE encode/decode,
Text Encoder CLIP/T5) dan Scheduler (algoritma denoising). Alur: prompt → text embedding → denoising
loop dengan scheduler → latent → VAE decoder → gambar. Untuk FLUX/SD3, `Transformer` (DiT) menggantikan UNet.

## Model variants & optimasi memori

- Presisi: `torch_dtype=torch.float16` (GPU), `bfloat16` (Ampere+), `variant="fp16"` bila tersedia.
- Komponen khusus: `vae=AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse")`.
- Group offloading (diffusers baru): offload per blok/lapisan untuk model besar; lihat docs
  `optimization/memory` untuk `enable_group_offload`/`apply_group_offloading`.
- xFormers (opsional): `pipe.enable_xformers_memory_efficient_attention()`; butuh paket `xformers` cocok CUDA.
- Offload bertahap: `pipe.enable_model_cpu_offload()` (pindah komponen saat tidak dipakai),
  `pipe.enable_sequential_cpu_offload()` (paling agresif, paling lambat).
- Batch: `pipe(prompts, num_inference_steps=30).images` atau `num_images_per_prompt=4`.

## Detail references

- `references/advanced-usage.md`, `references/troubleshooting.md`, `references/common-workflows.md`,
  `references/core-concepts.md`, `references/quick-start.md`, `references/controlnet.md`,
  `references/generation-parameters.md`, `references/when-to-use-stable-diffusion.md`,
  `references/lora-adapters.md`, `references/common-issues.md`

## Sumber (dibuka saat run)

- https://pypi.org/pypi/diffusers/json (0.43.0, Python ≥3.11)
- https://huggingface.co/docs/diffusers/en/optimization/memory (cpu offload, sequential, group offloading)
- https://huggingface.co/docs/diffusers/index
- https://huggingface.co/api/models/stabilityai/stable-diffusion-3.5-large (gated, text-to-image)
- https://huggingface.co/api/models/black-forest-labs/FLUX.1-dev (gated, text-to-image)

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
