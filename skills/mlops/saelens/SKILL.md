---
name: saelens
description: 'Use when training sparse autoencoders on model acts.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [saels, sparse-autoencoder, interpretability, mechanistic, transformer-lens, neuronpedia]
triggers:
  - "melatih atau menganalisis sparse autoencoder"
  - "membedah fitur polysemantic pada aktivasi model"
  - "memuat SAE pra-latih dari Neuronpedia"
dependencies:
  - Python 3.10+
  - sae-lens 6.57.2 (per 2026-12-21)
  - transformer-lens >= 2.0
  - references/, tutorial notebook
metadata:
  hermes:
    category: mlops
---

# SAELens: Sparse Autoencoders for Mechanistic Interpretability

SAELens is the primary library for training and analyzing Sparse Autoencoders (SAEs) - a technique for decomposing polysemantic neural network activations into sparse, interpretable features. Based on Anthropic's groundbreaking research on monosemanticity.

**GitHub**: [decoderesearch/SAELens](https://github.com/decoderesearch/SAELens) (eks `jbloomAus/SAELens`, 1,588+ stars per 2026-12-21) · **Docs**: https://decoderesearch.github.io/SAELens/

## When to use

- Membedah aktivasi model menjadi fitur sparse yang bisa dibaca (SAE pra-latih atau latih sendiri).
- Studi superposition/feature geometry dan analisis fitur yang terkait safety (deception, bias).
- Feature-based steering/ablation pada hook tertentu (mis. `blocks.0.hook_mlp_out`).
- Memuat SAE dari Neuronpedia untuk inspeksi cepat layer+fitur.

Bukan untuk: analisis aktivasi dasar tanpa SAE (pakai TransformerLens langsung), eksperimen intervensi kausal (pyvene), atau steering produksi (activation engineering langsung).

## Langkah kerja

1. Pasang `pip install sae-lens` (6.57.2 per 2026-12-21); pastikan Python 3.10+ dan `transformer-lens>=2.0`.
2. Muat SAE pra-latih: `sae = SAE.from_pretrained(release, sae_id)` — di v6 hasilnya **hanya SAE** (tuple masih jalan dengan peringatan deprecation).
3. Tentukan hook & model: `model_name` harus ada di tabel TransformerLens atau HF `AutoModelForCausalLM` bila `model_class_name` diset.
4. Untuk melatih: susun `LanguageModelSAERunnerConfig(sae=<...TrainingSAEConfig>, model_name=..., hook_name=..., dataset_path=..., logger=LoggingConfig(...))` dengan field nested (v6).
5. Jalankan `LanguageModelSAETrainingRunner(cfg).run()` atau CLI `python -m sae_lens.llm_sae_training_runner --architecture topk ...`.
6. Evaluasi: rekonstruksi (MSE), sparsity (L0/L1), dan bandingkan fitur dengan Neuronpedia/manusia; simpan checkpoint + config.
7. Untuk analisis fitur, ikuti `references/workflow-3-feature-analysis-and-steering.md`, lalu catat feature id + nilai aktivasi nyata.

## The Problem: Polysemanticity & Superposition

Individual neurons in neural networks are **polysemantic** - they activate in multiple, semantically distinct contexts. This happens because models use **superposition** to represent more features than they have neurons, making interpretability difficult.

**SAEs solve this** by decomposing dense activations into sparse, monosemantic features - typically only a small number of features activate for any given input, and each feature corresponds to an interpretable concept.

## When to Use SAELens

**Use SAELens when you need to:**
- Discover interpretable features in model activations
- Understand what concepts a model has learned
- Study superposition and feature geometry
- Perform feature-based steering or ablation
- Analyze safety-relevant features (deception, bias, harmful content)

**Consider alternatives when:**
- You need basic activation analysis → Use **TransformerLens** directly
- You want causal intervention experiments → Use **pyvene** or **TransformerLens**
- You need production steering → Consider direct activation engineering

## Installation

```bash
pip install sae-lens
```

Requirements: Python 3.10+, transformer-lens>=2.0.0

## Core Concepts

### What SAEs Learn

SAEs are trained to reconstruct model activations through a sparse bottleneck:

```
Input Activation → Encoder → Sparse Features → Decoder → Reconstructed Activation
    (d_model)       ↓        (d_sae >> d_model)    ↓         (d_model)
                 sparsity                      reconstruction
                 penalty                          loss
```

**Loss Function**: `MSE(original, reconstructed) + L1_coefficient × L1(features)`

### Key Validation (Anthropic Research)

In "Towards Monosemanticity", human evaluators found **70% of SAE features genuinely interpretable**. Features discovered include:
- DNA sequences, legal language, HTTP requests
- Hebrew text, nutrition statements, code syntax
- Sentiment, named entities, grammatical structures

## Integration with Neuronpedia

Browse pre-trained SAE features at [neuronpedia.org](https://neuronpedia.org):

```python
# Features are indexed by SAE ID
# Example: gpt2-small layer 8 feature 1234
# → neuronpedia.org/gpt2-small/8-res-jb/1234
```

## Key Classes Reference

| Class | Purpose |
|-------|---------|
| `SAE` | Sparse Autoencoder model |
| `LanguageModelSAERunnerConfig` | Top-level training configuration (nests `sae=` and `logger=`) |
| `StandardTrainingSAEConfig` / `TopKTrainingSAEConfig` / `GatedTrainingSAEConfig` / `JumpReLUTrainingSAEConfig` | SAE-type-specific sub-configs (v6) |
| `LoggingConfig` | Logging/W&B sub-config (v6) |
| `LanguageModelSAETrainingRunner` | Training loop manager (alias: `SAETrainingRunner`) |
| `ActivationsStore` | Activation collection and batching |
| `HookedSAETransformer` | TransformerLens + SAE integration |

## Reference Documentation

For detailed API documentation, tutorials, and advanced usage, see the `references/` folder:

| File | Contents |
|------|----------|
| [references/README.md](references/README.md) | Overview and quick start guide |
| [references/api.md](references/api.md) | Complete API reference for SAE, TrainingSAE, configurations |
| [references/tutorials.md](references/tutorials.md) | Step-by-step tutorials for training, analysis, steering |

## External Resources

### Tutorials
- [Basic Loading & Analysis](https://github.com/decoderesearch/SAELens/blob/main/tutorials/basic_loading_and_analysing.ipynb)
- [Training a Sparse Autoencoder](https://github.com/decoderesearch/SAELens/blob/main/tutorials/training_a_sparse_autoencoder.ipynb)
- [ARENA SAE Curriculum](https://www.lesswrong.com/posts/LnHowHgmrMbWtpkxx/intro-to-superposition-and-sparse-autoencoders-colab)

### Papers
- [Towards Monosemanticity](https://transformer-circuits.pub/2023/monosemantic-features) - Anthropic (2023)
- [Scaling Monosemanticity](https://transformer-circuits.pub/2024/scaling-monosemanticity/) - Anthropic (2024)
- [Sparse Autoencoders Find Highly Interpretable Features](https://arxiv.org/abs/2309.08600) - Cunningham et al. (ICLR 2024)

### Official Documentation
- [SAELens Docs](https://decoderesearch.github.io/SAELens/)
- [Neuronpedia](https://neuronpedia.org) - Feature browser

## SAE Architectures

| Architecture | Description | Use Case |
|--------------|-------------|----------|
| **Standard** | ReLU + L1 penalty | General purpose |
| **Gated** | Learned gating mechanism | Better sparsity control |
| **TopK** | Exactly K active features | Consistent sparsity |

```python
from sae_lens import (
    LanguageModelSAERunnerConfig, TopKTrainingSAEConfig, LoggingConfig,
)

# TopK SAE (exactly 50 features active) — `k` is set on the SAE sub-config in v6
cfg = LanguageModelSAERunnerConfig(
    sae=TopKTrainingSAEConfig(d_in=768, d_sae=768 * 8, k=50),
    model_name="gpt2-small",
    hook_name="blocks.0.hook_mlp_out",
    dataset_path="apollo-research/roneneldan-TinyStories-tokenizer-gpt2",
    is_dataset_tokenized=True,
    streaming=True,
    training_tokens=10_000_000,
    train_batch_size_tokens=4096,
    context_size=512,
    lr=5e-5,
    logger=LoggingConfig(log_to_wandb=False),
)
```

## Pitfalls

- **v6 mengubah struktur config.** `sae=` dan `logger=` sekarang nested; opsi lama `expansion_factor`, `hook_layer`, ghost grads, decoder init, dan normalisasi MSE **dihapus**. Config 5.x tidak jalan apa adanya.
- **`SAE.from_pretrained()` v6 mengembalikan SAE saja.** Pola lama `sae, cfg_dict, sparsity = SAE.from_pretrained(...)` masih jalan tapi mengeluarkan deprecation warning; pakai `SAE.load_from_pretrained_with_cfg_and_sparsity()` bila memang butuh tuple.
- **`d_sae` eksplisit, bukan `expansion_factor`.** Lebar SAE ditetapkan langsung; 8× `d_in` adalah titik awal umum.
- **`hook_name` harus hook TransformerLens yang valid** untuk model itu; salah hook = aktivasi kosong/error.
- **Repositori pindah** dari `jbloomAus/SAELens` ke `decoderesearch/SAELens`; URL tutorial lama bisa redirect, tapi issue/rilis ada di repo baru.
- **Versi cepat berubah** (6.49→6.57 dalam hitungan hari per PyPI). Pin versi di requirements dan catat di laporan.
- **Feature id Neuronpedia terikat ke release+layer**; jangan membandingkan feature id lintas release tanpa menyebut release-nya.
- **GPU/VRAM**: `training_tokens` dan `train_batch_size_tokens` menentukan beban; mulai kecil (10M token) sebelum 100M.

## Guardrail

- Jangan mengklaim "fitur X berarti Y" tanpa bukti aktivasi/abatemen nyata; sertakan feature id, release, dan hook.
- Jangan menimpa checkpoint latihan lama; `checkpoint_path` unik per percobaan.
- Jangan menyimpan dataset/model besar di disk tanpa cek ruang (`df -h`) — SAE training mudah memenuhi disk.
- Pin `sae-lens` + `transformer-lens` di requirements; catat keduanya di laporan.

## Detail references
- `references/workflow-2-training-a-custom-sae.md` — Workflow 2: Training a Custom SAE
- `references/workflow-3-feature-analysis-and-steering.md` — Workflow 3: Feature Analysis and Steering
- `references/common-issues-solutions.md` — Common Issues & Solutions
- `references/workflow-1-loading-and-analyzing-pre-trained.md` — Workflow 1: Loading and Analyzing Pre-trained SAEs

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `pip show sae-lens` menampilkan versi yang dicatat; import `sae_lens` sukses.
- [ ] Config/runner berjalan dan menghasilkan checkpoint atau SAE termuat.
- [ ] Metrik rekonstruksi + sparsity tercatat (angka, bukan "terlihat bagus").
- [ ] Feature yang diklaim disertai release, hook, dan nilai aktivasi.
- [ ] `df -h` dicek sebelum/sesudah training.

## Sumber

- https://pypi.org/project/sae-lens — versi 6.57.2 (dicek 2026-12-21), requires Python 3.10+.
- https://decoderesearch.github.io/SAELens/latest/migrating — perubahan v6: config nested, `from_pretrained` mengembalikan SAE, opsi legacy dihapus.
- https://decoderesearch.github.io/SAELens/v6.50.0/training_saes — `LanguageModelSAETrainingRunner`, `sae` nested, CLI `python -m sae_lens.llm_sae_training_runner`.
- https://github.com/decoderesearch/SAELens — repo aktif (1,588 stars), MIT.
