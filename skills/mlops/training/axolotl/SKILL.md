---
name: axolotl
description: 'Use when fine-tuning LLMs with Axolotl YAML configs.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, axolotl, lora, sft]
triggers:
  - axolotl
  - axolotl train
  - lora-1b.yml
  - fine-tune YAML
dependencies:
  - python>=3.10
  - axolotl
  - torch
  - transformers
metadata:
  hermes:
    category: training
---

# Axolotl — fine-tune lewat satu berkas YAML

Axolotl membungkus HF Transformers + PEFT + TRL/DeepSpeed/FSDP jadi satu config YAML.
Satu berkas yang sama dipakai untuk `train`, inference, dan merge. Semua perilaku
(pilihan adapter, dataset, sharding) ditentukan di YAML, bukan di kode.

## When to use

- Fine-tune LLM (LoRA/QLoRA/full) dari berkas YAML yang bisa di-review dan di-commit.
- Butuh multi-GPU tanpa menulis loop distributed sendiri (DeepSpeed ZeRO atau FSDP2).
- Dataset instruksi format alpaca/sharegpt/chat_template sudah ada di JSONL/HF Hub.
- Ingin skrip latih yang reproducible di server/cloud (RunPod, Vast, dll).

Bukan untuk: training RL custom di luar trainer Axolotl (pakai `trl-fine-tuning`),
model yang tidak didukung transformers, atau inference-only (pakai vLLM/llama.cpp).

## Langkah kerja

1. Pasang: `pip install -U axolotl` (atau `docker run --gpus all axolotlai/axolotl`), cek `axolotl --help`.
2. Ambil contoh resmi: `axolotl fetch examples` lalu mulai dari `examples/llama-3/lora-1b.yml`.
3. Set `base_model`, `load_in_4bit: true`, `adapter: qlora` (atau `load_in_8bit: true` + `adapter: lora`).
4. Tentukan dataset:
   ```yaml
   datasets:
     - path: data.jsonl
       type: chat_template
       field_messages: messages
   ```
   Untuk format ShareGPT lama, petakan `message_property_mappings` (`role: from`, `content: value`).
5. Atur `sequence_len`, `micro_batch_size`, `gradient_accumulation_steps`, `learning_rate: 2e-4`,
   `num_epochs: 2`, `optimizer: paged_adamw_8bit`, `lr_scheduler: cosine`, `warmup_ratio: 0.05`.
6. Multi-GPU: tambah `deepspeed: deepspeed_configs/zero1.json` (setelah `axolotl fetch deepspeed_configs`)
   atau FSDP2 dengan `fsdp_version: 2` + `fsdp_config`.
7. Jalankan `axolotl train config.yml`; pantau loss dan VRAM di log.
8. Uji adapter dengan inference (config yang sama + prompt), lalu merge bila perlu output tunggal.

Contoh config minimal:

```yaml
base_model: NousResearch/Llama-3.2-1B
load_in_4bit: true
adapter: qlora
lora_r: 16
lora_alpha: 32
lora_dropout: 0.05
lora_target_linear: true

datasets:
  - path: data.jsonl
    type: chat_template
    field_messages: messages
chat_template: tokenizer_default

sequence_len: 2048
micro_batch_size: 2
gradient_accumulation_steps: 4
num_epochs: 2
learning_rate: 0.0002
optimizer: paged_adamw_8bit
lr_scheduler: cosine

output_dir: ./outputs/lora-out
gradient_checkpointing: true
flash_attention: true
```

## Edge case

- **`chat_template choice is tokenizer_default but tokenizer's chat_template is null`** →
  set `chat_template: chatml` (atau template lain yang tersedia) di config.
- **Dataset tidak dikenali**: `field_messages` salah nama; pakai `type: chat_template` dengan
  kunci `messages` standar (`role`/`content`), atau `message_property_mappings`.
- **`fsdp_version: 1` error** → Axolotl hanya mendukung FSDP2; hapus atau set `2`.
- **OOM di multi-GPU**: naikkan ZeRO stage (1→2→3) atau pakai varian `zero3_bf16_cpuoffload_params.json`.
- **`lora_target_linear: true`** aman untuk mayoritas arsitektur; kalau tidak, set `lora_target_modules` eksplisit.
- **Versi config lama**: field `chat_template`/dataset berganti antar rilis — ikuti contoh dari
  `axolotl fetch examples` pada versi yang terpasang, bukan blog lama.

## Guardrail

- Jangan jalankan training pada `output_dir` yang sudah berisi hasil penting; Axolotl menimpa.
- Jangan set `learning_rate` > 1e-3 untuk LoRA — instabil; 2e-4 titik awal.
- Jangan menganggap config valid tanpa `axolotl train --help`/dry run; YAML yang lolos parser
  tetap bisa gagal karena nama field berubah.
- Jangan commit token HF atau path data pribadi ke git.

## Kriteria selesai

- [ ] `axolotl train config.yml` selesai dan menulis adapter ke `output_dir`.
- [ ] Loss turun dan tidak NaN; langkah pertama tidak OOM.
- [ ] Adapter dimuat untuk inference dan memberi jawaban sesuai format data.
- [ ] Config dan log tersimpan untuk reproduksi.

## Sumber

- https://docs.axolotl.ai/docs/getting-started.html
- https://docs.axolotl.ai/docs/dataset-formats/conversation.html
- https://docs.axolotl.ai/docs/multi-gpu.html
- https://github.com/axolotl-ai-cloud/axolotl/blob/main/docs/getting-started.qmd

Referensi lokal: `references/api.md`, `references/dataset-formats.md`, `references/index.md`.
