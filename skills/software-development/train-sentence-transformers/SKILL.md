---
name: train-sentence-transformers
description: "Use when training or fine-tuning sentence encoders."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - sentence-transformers
  - embedding
  - fine-tuning
  - retrieval
triggers:
  - latih atau fine-tune SentenceTransformer/CrossEncoder/SparseEncoder
  - pilih loss, evaluator, atau format dataset untuk retrieval
  - jalankan training di GPU besar atau Hugging Face Jobs
dependencies:
  - sentence-transformers[train]>=5.0
  - python 3.9+
metadata:
  hermes:
    category: software-development
---

# Train sentence transformers

## When to use

- "fine-tune embedding model untuk retrieval dokumen internal" — SentenceTransformer.
- "latih reranker untuk pencarian" — CrossEncoder.
- "buat sparse encoder SPLADE" atau "distilasi model embedding".
- Perlu memilih loss/evaluator/dataset dan menjalankan training di GPU/HF Jobs.

Bukan untuk: sekadar inferensi embedding tanpa training (pakai library pemanggil), atau training LLM generatif (pakai `trl-fine-tuning`/`unsloth`).

## Alur kerja

1. Identifikasi tipe model: SentenceTransformer vs CrossEncoder vs SparseEncoder vs Router/static (§1); tanya bila ambigu.
2. Muat berkas bacaan wajib untuk tipe itu (lihat `Peta materi` di bawah) — loss, evaluator, arsitektur.
3. Salin `scripts/train_<type>_example.py` sebagai titik awal; jangan menulis loop dari nol.
4. Cocokkan format dataset (`references/dataset_formats.md`): nama kolom label terdeteksi otomatis; urutan kolom bukan nama.
5. Smoke test dengan dataset mini dan evaluator mini dalam scope eksekusi yang disetujui — `max_steps=1` saja tidak membatasi preprocessing.
6. Tentukan `BatchSamplers.NO_DUPLICATES` untuk keluarga MNRL; cek kompatibilitas `Cached*` ↔ `gradient_checkpointing`.
7. Jalankan training sesuai scope compute/data; catat argumen, versi, dan seed.
8. Pilih `metric_for_best_model` dengan format `eval_{name}_{primary_metric}` (named) atau `eval_{primary_metric}`.
9. Setelah run, append hasil ke `logs/experiments.md`; usulkan iterasi bila verdict lemah/marginal.

```bash
pip install "sentence-transformers[train]>=5.0"
python scripts/train_sentence_transformer_example.py
python scripts/mine_hard_negatives.py
```

## Peta materi

- Identify the model type (§1). Ask if ambiguous.
- Load the §2 required-reading files for that type.
- Open `scripts/train_<type>_example.py` and copy it as your starting point.
- With explicit execution scope, smoke-test using tiny prepared datasets and a tiny evaluator (`max_steps=1` alone does not bound preprocessing).
- Run only within the agreed compute and data scope.
- After the run, append to `logs/experiments.md` and propose iteration if the verdict is weak/marginal.
- 1. Identify the model type
- 2. Required reading
- Per-type — always required
- Cross-cutting — always required (regardless of task)
- Cross-cutting — load when applicable
- Variant scripts (open when the task matches)

## Aturan kerja

- `references/losses_sentence_transformer.md` — loss-to-data-shape mapping; `BatchSamplers.NO_DUPLICATES` requirement for MNRL-family; `Cached*` ↔ `gradient_checkpointing` incompatibility.
- `references/evaluators_sentence_transformer.md` — evaluator-to-task mapping; `metric_for_best_model` key construction (named vs unnamed); per-evaluator `primary_metric` values.
- `references/model_architectures.md` — encoder vs decoder vs static vs Router pipelines; pooling rules (mean / cls / lasttoken); auto-mean-pooling behavior for fresh-start MLM bases.
- `scripts/train_sentence_transformer_example.py` — production template; copy this as your starting point.
- `references/evaluators_cross_encoder.md` — `CrossEncoderRerankingEvaluator` recipe; named-evaluator key format `eval_{name}_{primary_metric}`.
- `scripts/train_cross_encoder_example.py` — production template; copy this as your starting point.
- `references/losses_sparse_encoder.md` — `SpladeLoss` wrapper requirement; FLOPS regularizer weights; smoke-test active-dim ramp behavior.
- `references/evaluators_sparse_encoder.md` — `SparseNanoBEIREvaluator` (English-only) and the in-domain alternative; `eval_{name}_{primary_metric}` key format.
- `scripts/train_sparse_encoder_example.py` — production template; copy this as your starting point.
- `references/dataset_formats.md` — column-matching rules (label name auto-detection; column-order-not-name); reshaping recipes; hard-negative mining options.
- `references/hardware_guide.md` — VRAM sizing, multi-GPU, FSDP / DeepSpeed, HF Jobs flavors. Required for >24GB models, multi-GPU, or HF Jobs runs.
- `references/hf_jobs_execution.md` — required when running on HF Jobs.
- `references/prompts_and_instructions.md` — required when using prompt-tuned bases (E5, BGE, GTE, Qwen3-Embedding, Instructor, Nomic, etc.) or adding `query: ` / `passage: ` style prefixes.
- **[SentenceTransformer]** `scripts/train_sentence_transformer_<matryoshka|multi_dataset|with_lora|distillation|make_multilingual|static_embedding>_example.py`.
- **[CrossEncoder]** `scripts/train_cross_encoder_<distillation|listwise>_example.py`.
- **[SparseEncoder]** `scripts/train_sparse_encoder_distillation_example.py`.

## Perintah kunci

```
pip install "sentence-transformers[train]>=5.0"        # add [train,image] / [audio] / [video] for [SentenceTransformer] multimodal
pip install trackio                                    # optional tracker; or wandb / tensorboard / mlflow
 # Private/gated downloads may need a read-scoped token in approved secret storage.
# Hub writes require a separate destination/visibility approval.
```

## Jebakan

- **`BatchSamplers.NO_DUPLICATES` wajib** untuk loss MNRL-family; tanpa itu batch bisa berisi duplikat.
- **`Cached*` tidak kompatibel dengan `gradient_checkpointing`** — pilih salah satu.
- **`max_steps=1` tidak membatasi preprocessing**; dataset tetap dimuat penuh. Smoke test dengan dataset mini.
- **Nama kolom label terdeteksi otomatis**, urutan kolom bukan nama — periksa `dataset_formats.md`.
- **Named vs unnamed evaluator** mengubah kunci `metric_for_best_model` (`eval_{name}_{primary_metric}` vs `eval_{primary_metric}`).
- **SparseEncoder butuh pembungkus `SpladeLoss`**; tanpa itu regularizer FLOPS tidak aktif.
- **`SparseNanoBEIREvaluator` hanya Inggris**; pakai evaluator in-domain untuk bahasa lain.
- **Model >24GB, multi-GPU, atau HF Jobs** wajib baca `hardware_guide.md` / `hf_jobs_execution.md`.
- **Prompt-tuned base** (E5, BGE, GTE, Qwen3-Embedding, Instructor, Nomic) butuh prefix `query: ` / `passage: ` — baca `prompts_and_instructions.md`.
- **Auto-mean-pooling** untuk base MLM fresh-start bisa mengubah hasil; cek `model_architectures.md`.

## Guardrail

- Jangan menjalankan training di luar scope compute/data yang disetujui.
- Jangan mengunggah model ke Hub tanpa persetujuan destinasi/visibilitas terpisah.
- Token privat/gated hanya dari penyimpanan rahasia yang disetujui.
- Jangan menghapus `logs/experiments.md`; append saja.
- Jangan mengklaim verdict dari satu run smoke.

## Kriteria selesai

- [ ] Tipe model dan berkas bacaan wajib sudah dipilih.
- [ ] Dataset lolos cek kolom dan format.
- [ ] Smoke test dijalankan dan keluarannya nyata.
- [ ] Metrik evaluator tercatat dengan kunci yang benar.
- [ ] Hasil run ditambahkan ke `logs/experiments.md`.
- [ ] Verdict dan usulan iterasi ditulis eksplisit.

## Sumber

- `https://sbert.net/docs/training/overview.html` — panduan training resmi Sentence Transformers.
- `https://github.com/UKPLab/sentence-transformers` — repo, contoh, dan catatan rilis.
- `https://huggingface.co/docs/huggingface_hub/guides/jobs` — menjalankan job di Hugging Face Jobs.
- `https://www.sbert.net/docs/pretrained_models.html` — daftar model pre-trained dan karakteristiknya.

## Rujukan

- references/asli.md
- references/base_model_selection.md
- references/dataset_formats.md
- references/evaluators_cross_encoder.md
- references/evaluators_sentence_transformer.md
- references/evaluators_sparse_encoder.md
- references/hardware_guide.md
- references/hf_jobs_execution.md
- scripts/mine_hard_negatives.py
- scripts/train_cross_encoder_distillation_example.py
- scripts/train_cross_encoder_example.py
- scripts/train_cross_encoder_listwise_example.py
- scripts/train_sentence_transformer_distillation_example.py
- scripts/train_sentence_transformer_example.py
- scripts/train_sentence_transformer_make_multilingual_example.py
- scripts/train_sentence_transformer_matryoshka_example.py

## Verifikasi

- Jalankan `scripts/mine_hard_negatives.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
