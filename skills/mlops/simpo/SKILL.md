---
name: simpo
description: 'Use when training SimPO preference alignment, no ref.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [simpo, dpo, preference-optimization, alignment, post-training, deepspeed]
triggers:
  - "latih SimPO tanpa reference model"
  - "punya data chosen/rejected untuk alignment"
  - "bandingkan SimPO dengan DPO"
dependencies:
  - python 3.10, PyTorch, flash-attn
  - deepspeed, accelerate
  - github.com/princeton-nlp/SimPO (scripts/run_simpo.py)
metadata:
  hermes:
    category: mlops
---

# SimPO - Simple Preference Optimization

SimPO adalah preference optimization **reference-free**: reward implisit = rata-rata log-probabilitas
sequence, jadi tidak perlu memuat model referensi seperti DPO. Paper: NeurIPS 2024 (v3, 1 Nov 2024),
repo: `princeton-nlp/SimPO` (MIT).

## When to use

- Punya dataset chosen/rejected dan ingin alignment lebih murah dari DPO (tanpa model referensi).
- Punya baseline DPO dan ingin membandingkan dengan metode yang lebih sederhana.
- Komputasi terbatas: satu node, ZeRO-3, tanpa slot GPU untuk model referensi.
- Domain reasoning (math/code) dengan LR rendah — lihat Workflow 3.

Bukan untuk: supervised fine-tuning biasa (`mlops/training/trl-fine-tuning`), RL dengan reward model (PPO/GRPO), atau tuning LoRA/QLoRA hemat VRAM (`mlops/peft`).

## Langkah kerja

1. Siapkan environment: clone repo, venv Python 3.10, PyTorch, `pip install .`, lalu flash-attn (`--no-build-isolation`).
2. Siapkan data: pasangan `chosen`/`rejected` (mis. `HuggingFaceH4/ultrafeedback_binarized`, split `train_prefs`).
3. Pilih config dari `training_configs/` (base vs instruct, model 7B/8B) dan cocokkan field-nya.
4. Set tiga hyperparameter kritis: `learning_rate` (5e-7; reasoning 3e-7), `beta` (2.0–2.5, jauh lebih besar dari DPO), `gamma_beta_ratio` (0.5–0.8); total batch size efektif 128.
5. Jalankan `accelerate launch` dengan DeepSpeed ZeRO-3; pantau loss dan reward margin.
6. Evaluasi di benchmark (AlpacaEval 2 / MT-Bench / Arena-Hard) dan bandingkan dengan baseline DPO memakai data uji yang sama.

## Quick start

SimPO is a reference-free preference optimization method that outperforms DPO without needing a reference model.

**Installation**:
```bash
# Create environment
conda create -n simpo python=3.10 && conda activate simpo

# Install PyTorch 2.2.2
# Visit: https://pytorch.org/get-started/locally/

# Install alignment-handbook
git clone https://github.com/huggingface/alignment-handbook.git
cd alignment-handbook
python -m pip install .

# Install Flash Attention 2
python -m pip install flash-attn --no-build-isolation
```

**Training** (Mistral 7B):
```bash
ACCELERATE_LOG_LEVEL=info accelerate launch \
  --config_file accelerate_configs/deepspeed_zero3.yaml \
  scripts/run_simpo.py \
  training_configs/mistral-7b-base-simpo.yaml
```

## Common workflows

### Workflow 1: Train from base model (Mistral 7B)

**Config** (`mistral-7b-base-simpo.yaml`):
```yaml
# Model
model_name_or_path: mistralai/Mistral-7B-v0.1
torch_dtype: bfloat16

# Dataset
dataset_mixer:
  HuggingFaceH4/ultrafeedback_binarized: 1.0
dataset_splits:
  - train_prefs
  - test_prefs

# SimPO hyperparameters
beta: 2.0                  # Reward scaling (2.0-10.0)
gamma_beta_ratio: 0.5       # Target margin (0-1)
loss_type: sigmoid          # sigmoid or hinge
sft_weight: 0.0             # Optional SFT regularization

# Training
learning_rate: 5e-7         # Critical: 3e-7 to 1e-6
num_train_epochs: 1
per_device_train_batch_size: 1
gradient_accumulation_steps: 8

# Output
output_dir: ./outputs/mistral-7b-simpo
```

**Launch training**:
```bash
accelerate launch --config_file accelerate_configs/deepspeed_zero3.yaml \
  scripts/run_simpo.py training_configs/mistral-7b-base-simpo.yaml
```

### Workflow 2: Fine-tune instruct model (Llama 3 8B)

**Config** (`llama3-8b-instruct-simpo.yaml`):
```yaml
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct

dataset_mixer:
  argilla/ultrafeedback-binarized-preferences-cleaned: 1.0

beta: 2.5
gamma_beta_ratio: 0.5
learning_rate: 5e-7
sft_weight: 0.1             # Add SFT loss to preserve capabilities

num_train_epochs: 1
per_device_train_batch_size: 2
gradient_accumulation_steps: 4
output_dir: ./outputs/llama3-8b-simpo
```

**Launch**:
```bash
accelerate launch --config_file accelerate_configs/deepspeed_zero3.yaml \
  scripts/run_simpo.py training_configs/llama3-8b-instruct-simpo.yaml
```

### Workflow 3: Reasoning-intensive tasks (lower LR)

**For math/code tasks**:
```yaml
model_name_or_path: deepseek-ai/deepseek-math-7b-base

dataset_mixer:
  argilla/distilabel-math-preference-dpo: 1.0

beta: 5.0                   # Higher for stronger signal
gamma_beta_ratio: 0.7       # Larger margin
learning_rate: 3e-7         # Lower LR for reasoning
sft_weight: 0.0

num_train_epochs: 1
per_device_train_batch_size: 1
gradient_accumulation_steps: 16
```

## When to use vs alternatives

**Use SimPO when**:
- Want simpler training than DPO (no reference model)
- Have preference data (chosen/rejected pairs)
- Need better performance than DPO
- Limited compute resources
- Single-node training sufficient

**Algorithm selection**:
- **SimPO**: Simplest, best performance, no reference model
- **DPO**: Need reference model baseline, more conservative
- **PPO**: Maximum control, need reward model, complex setup
- **GRPO**: Memory-efficient RL, no critic

**Use alternatives instead**:
- **OpenRLHF**: Multi-node distributed training, PPO/GRPO
- **TRL**: Need multiple methods in one framework
- **DPO**: Established baseline comparison

## Common issues

**Issue: Loss divergence**

Reduce learning rate:
```yaml
learning_rate: 3e-7  # Reduce from 5e-7
```

Reduce beta:
```yaml
beta: 1.0  # Reduce from 2.0
```

**Issue: Model forgets capabilities**

Add SFT regularization:
```yaml
sft_weight: 0.1  # Add SFT loss component
```

**Issue: Poor preference separation**

Increase beta and margin:
```yaml
beta: 5.0            # Increase from 2.0
gamma_beta_ratio: 0.8  # Increase from 0.5
```

**Issue: OOM during training**

Reduce batch size:
```yaml
per_device_train_batch_size: 1
gradient_accumulation_steps: 16  # Maintain effective batch
```

Enable gradient checkpointing:
```yaml
gradient_checkpointing: true
```

## Pitfalls

- **Batch total harus dijaga ~128.** README repo menyarankan total batch size efektif tetap 128; ubah `per_device_train_batch_size` dan `gradient_accumulation_steps` berpasangan, jangan salah satu saja.
- **`beta` SimPO jauh lebih besar dari DPO** (paper memakai 2.0–2.5, sering lebih tinggi). Memakai beta DPO (0.1) membuat margin terlalu kecil.
- **`gamma` sudah diganti `gamma_beta_ratio`** di repo (changelog). Config lama dengan `gamma:` diabaikan/error — cek nama field.
- **LR adalah hyperparameter paling kritis**; 1e-5 terlalu besar, 5e-7 titik aman, 3e-7 untuk math/code.
- **flash-attn butuh CUDA toolkit yang cocok** dengan wheel torch; kalau build gagal, jangan paksa — cek versi CUDA.
- **Repo terakhir aktif 2024** (v3 paper Nov 2024). Pin commit; untuk stack modern pertimbangkan jalur TRL yang punya loss simpo, tapi verifikasi dulu di docs TRL.
- **Base vs instruct**: `sft_weight` > 0 membantu instruct model tidak lupa kemampuan; base model biasanya 0.
- **Data split wajib** `train_prefs`/`test_prefs` seperti nama split di dataset; split salah = evaluasi bocor.

## Guardrail

- Jangan menjalankan pelatihan di GPU bersama tanpa cek `nvidia-smi`; ZeRO-3 memakan VRAM semua GPU yang terlihat.
- Jangan menimpa `output_dir` percobaan sebelumnya — pakai nama dengan tanggal/commit.
- Semua angka benchmark dilaporkan dengan model, dataset, dan commit yang sama; jangan membandingkan hasil lintas split.
- Jangan menganggap config contoh sebagai hasil terukur: catat loss/margin nyata dari log.

## Advanced topics

**Loss functions**: See [references/loss-functions.md](references/loss-functions.md) for sigmoid vs hinge loss, mathematical formulations, and when to use each.

**Hyperparameter tuning**: See [references/hyperparameters.md](references/hyperparameters.md) for beta, gamma, learning rate selection guide, and model-size-specific recommendations.

**Dataset preparation**: See [references/datasets.md](references/datasets.md) for preference data formats, quality filtering, and custom dataset creation.

## Hardware requirements

- **GPU**: NVIDIA A100/H100 recommended
- **VRAM**:
  - 7B model: 1× A100 40GB (DeepSpeed ZeRO-3)
  - 8B model: 2× A100 40GB
  - 70B model: 8× A100 80GB
- **Single-node**: DeepSpeed ZeRO-3 sufficient
- **Mixed precision**: BF16 recommended

**Memory optimization**:
- DeepSpeed ZeRO-3 (default config)
- Gradient checkpointing
- Flash Attention 2

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `accelerate launch` selesai tanpa error dan `trainer_state.json`/log tersimpan.
- [ ] Total batch efektif tercatat (mis. 1×8×16 = 128).
- [ ] Skor evaluasi sebelum/sesudah ada, dengan dataset uji yang disebut.
- [ ] Config final (beta, gamma_beta_ratio, lr, sft_weight) dan commit repo tercatat.

## Resources

- Paper: https://arxiv.org/abs/2405.14734 (NeurIPS 2024, v3 1 Nov 2024)
- GitHub: https://github.com/princeton-nlp/SimPO
- Config contoh: https://github.com/princeton-nlp/SimPO/blob/main/training_configs/mistral-7b-instruct-simpo.yaml
- Models: https://huggingface.co/princeton-nlp
- Alignment Handbook: https://github.com/huggingface/alignment-handbook
