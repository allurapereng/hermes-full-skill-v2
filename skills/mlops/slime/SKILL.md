---
name: slime
description: 'Use when RL post-training Megatron + SGLang via slime.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, rl, grpo, megatron, sglang]
triggers:
  - slime RL
  - GRPO training
  - Megatron SGLang
  - train_async.py
  - rollout batch
dependencies:
  - python>=3.10
  - cuda>=12.3
  - megatron-lm
  - sglang
metadata:
  hermes:
    category: mlops
---

# slime — RL post-training dengan Megatron + SGLang

Framework post-training LLM dari THUDM (Tsinghua): Megatron-LM untuk training dan SGLang untuk rollout
generation ber-throughput tinggi. Dipakai untuk seri GLM. Repo: `THUDM/slime`; dokumentasi:
`thudm.github.io/slime`.

## When to use

- Butuh RL (GRPO/PPO) dengan training Megatron dan rollout SGLang dalam satu stack.
- Model keluarga GLM, Qwen3, DeepSeek V3/R1, Llama 3 dengan skrip model siap pakai di `scripts/models/`.
- Ingin mode async untuk menimpa rollout dan training.
- Riset yang butuh buffer data dan alur data generation kustom.

Bukan untuk: fine-tune SFT biasa (pakai `peft`/`unsloth`), serving produksi (pakai `serving-llms-vllm`),
atau GPU tunggal kelas konsumen — stack ini dirancang untuk multi-GPU data center. Alternatif: `verl`
(backend fleksibel), `miles` (stabilitas enterprise), `torchforge`.

## Langkah kerja

1. Cek hardware: H100/H200 atau B200/B300 (image CUDA 13), driver NVIDIA + Container Toolkit.
2. Ambil image resmi: `slimerl/slime:latest-cu130` untuk Hopper/Blackwell; `latest` untuk CUDA 12 lama.
3. Klon dan mount: `git clone https://github.com/THUDM/slime.git`; jalankan container dengan
   `--gpus all --ipc=host --shm-size=16g --ulimit memlock=-1` dan volume data.
4. Di dalam container: `pip install -e . --no-deps`; cek `python -c "import slime, sglang,
   megatron.core; print(torch.cuda.device_count())"`.
5. Muat konfigurasi model: `source scripts/models/qwen3-4B.sh` (atau model lain), siapkan
   `prompt_data` JSONL.
6. Jalankan GRPO sinkron dengan `train.py`; untuk throughput lebih tinggi gunakan `train_async.py`
   dan `--async-buffer-size`.
7. Pantau reward rollout, KL, grad norm, dan loss; simpan checkpoint secara berkala.
8. Verifikasi checkpoint bisa dimuat ulang dan evaluasi satu prompt set.

## Contoh

```bash
# sinkron, 4 GPU actor + 4 GPU rollout
python train.py \
  --actor-num-nodes 1 --actor-num-gpus-per-node 4 --rollout-num-gpus 4 \
  --advantage-estimator grpo --use-kl-loss --kl-loss-coef 0.001 \
  --rollout-batch-size 32 --n-samples-per-prompt 8 --global-batch-size 256 \
  --num-rollout 3000 --prompt-data /data/train.jsonl \
  ${MODEL_ARGS[@]} ${CKPT_ARGS[@]}

# async: buffer rollout untuk menimpa training
python train_async.py \
  --actor-num-nodes 1 --actor-num-gpus-per-node 8 --rollout-num-gpus 8 \
  --advantage-estimator grpo --async-buffer-size 4 \
  --update-weights-interval 2 --prompt-data /data/train.jsonl ${MODEL_ARGS[@]}
```

```bash
# cek lingkungan di dalam container
python -c "import slime, sglang, megatron.core, torch; print('GPUs:', torch.cuda.device_count())"
```

## Edge case (pitfalls)

- **Image/versi salah**: stack ini peka terhadap versi SGLang/Megatron/PyTorch; gunakan image resmi
  dan `pip install -e . --no-deps` agar dependensi pin tidak tertimpa.
- **GPU kurang**: `rollout-num-gpus` + GPU actor harus muat dalam node; jangan mengasumsikan rollout
  memakai GPU yang sama dengan actor tanpa membaca konfigurasi.
- **CUDA 13 di driver lama**: image `latest-cu130` menyertakan forward-compat untuk driver 535/570;
  bila driver lebih lama, pilih image CUDA 12 yang tersedia.
- **Data JSONL salah format**: satu baris satu prompt; cek field yang dibaca `data-buffer-system`.
- **KL loss tidak stabil**: `--kl-loss-coef` terlalu besar mematikan eksplorasi; pantau reward vs KL.
- **Async buffer memori**: `--async-buffer-size` besar menambah tekanan memori; mulai kecil.
- **Mode async lebih sulit di-debug**: biasakan sinkron dulu sampai reward naik, baru async.

## Guardrail

- Jangan menjalankan di GPU tunggal/consumer; kegagalan bukan bug, memang tidak dirancang untuk itu.
- Jangan mengubah pin dependensi di dalam image tanpa mencatat versi; reproduktifitas hilang.
- Batasi `--num-rollout` dan biaya GPU; hentikan job yang reward-nya tidak bergerak setelah beberapa
  ratus rollout.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- [ ] `import slime, sglang, megatron.core` sukses dan jumlah GPU sesuai.
- [ ] Run contoh (`train.py` atau `train_async.py`) melewati beberapa rollout tanpa error.
- [ ] Reward/advantage dan KL tercatat; tidak ada NaN.
- [ ] Checkpoint tersimpan dan bisa dimuat ulang.

## Sumber

- https://thudm.github.io/slime/get_started/quick_start.html (image CUDA 13, hardware, `pip install -e . --no-deps`)
- https://github.com/THUDM/slime (repo, `scripts/models/`, contoh train)

## Referensi

- `references/workflow-1-standard-grpo-training.md`, `references/workflow-3-multi-turn-agentic-training.md`
- `references/configuration-reference.md`, `references/data-buffer-system.md`
- `references/troubleshooting.md`, `references/architecture-overview.md`
