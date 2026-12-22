---
name: torchtitan
description: 'Use when pretrain LLM skala besar dengan TorchTitan.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, pretraining, torchtitan, fsdp2, tensor-parallel, pytorch]
triggers:
  - torchtitan run_train.sh
  - MODEL config llama3_8b
  - FSDP2 pretraining
  - 4D parallelism PyTorch
  - torchtitan_recipes
dependencies:
  - python>=3.11
  - torchtitan>=0.4
  - torch-nightly
metadata:
  hermes:
    category: mlops
---

# TorchTitan - PyTorch Native Distributed LLM Pretraining

Platform resmi PyTorch untuk pretraining LLM skala besar dengan paralelisme 4D komposabel (FSDP2, TP, PP,
CP). Versi PyPI saat run: `torchtitan` 0.4.0 (butuh Python ≥3.11); stable release mem-pin `torch`/`torchao`
nightly tertentu. Sejak 0.4, **config adalah fungsi Python** (recipe), bukan file TOML yang dipilih lewat path.

## When to use

- Pretraining LLM dari nol (1B–405B+) dengan stack PyTorch native tanpa dependensi pihak ketiga.
- Butuh 4D parallelism (FSDP2, TP, PP, CP), Float8/MXFP8, atau checkpoint DCP yang bisa di-reshard.
- Ingin resep siap pakai: Llama 3 (8B/70B), Qwen3, Qwen3.5/3.6/3.8, Flux, dan RL.
- Ingin checkpoint interoperable dengan torchtune/HuggingFace.

Bukan untuk: fine-tuning (pakai `peft`/`axolotl`/`trl-fine-tuning`), pretraining skala kecil/edukasi
(pakai LitGPT), atau butuh dukungan inference production (pakai `serving-llms-vllm`). Untuk performa
maksimum NVIDIA-only skala besar, bandingkan dengan Megatron-LM.

## Langkah kerja

1. Clone + install (disarankan source): `git clone https://github.com/pytorch/torchtitan && cd torchtitan`;
   `pip install --pre torch --index-url https://download.pytorch.org/whl/nightly/cu132`;
   `pip install -r requirements.txt`. Alternatif: `pip install torchtitan` (stable) atau
   `pip install --pre torchtitan --index-url ...` (nightly).
2. Uji cepat di 1 GPU: `NGPU=1 ./run_train.sh` (Llama 3 debug, 10 langkah, tokenizer bawaan tests).
3. Unduh tokenizer: `python scripts/download_hf_assets.py --repo_id meta-llama/Llama-3.1-8B --assets tokenizer --hf_token=...`.
4. Pilih recipe lewat module + nama fungsi: `MODULE=torchtitan_recipes.models.llama3 CONFIG=llama3_8b ./run_train.sh`
   (8 GPU). Untuk 70B: `CONFIG=llama3_70b`.
5. Ubah topologi dengan menulis fungsi recipe baru yang memodifikasi config (bukan flag CLI), lalu
   `MODULE=my_recipes CONFIG=my_recipe ./run_train.sh`.
6. Pantau loss/TPS di log; simpan checkpoint DCP berkala; verifikasi jumlah langkah dan loss turun.
7. Untuk multi-node: pakai `scripts/multinode_trainer.slurm` (sesuaikan `--nnodes` dan `#SBATCH`).

## Contoh

```python
# my_recipes.py — recipe = fungsi yang mengembalikan config lengkap
from torchtitan_recipes.models.llama3 import llama3_8b

def llama3_8b_tp2():
    config = llama3_8b()
    config.parallelism.tensor_parallel_degree = 2
    return config
```

```bash
MODULE=my_recipes CONFIG=llama3_8b_tp2 ./run_train.sh
```

```bash
# Debug 1 GPU (tanpa download)
NGPU=1 ./run_train.sh

# Multi-node Slurm
sbatch scripts/multinode_trainer.slurm
```

## Common issues

**OOM / batch terlalu besar** → turunkan `local_batch_size`, naikkan `global_batch_size` (gradient
accumulation), atau aktifkan activation checkpointing penuh di recipe.

**TP + async collectives makan memori** → `export TORCH_NCCL_AVOID_RECORD_STREAMS=1`.

**Float8 tidak lebih cepat** → hanya GEMM besar yang untung; filter lapisan kecil lewat `filter_fqns`
(termasuk `auto_filter_small_kn`) dan pastikan `model_compile_enabled=True`.

**Checkpoint gagal dimuat setelah ubah paralelisme** → pakai DCP resharding:
`python -m torch.distributed.checkpoint.format_utils dcp_to_torch checkpoint/step-1000 checkpoint.pt`.

**PP initialization** → buat seed checkpoint dulu (lihat `references/common-workflows.md`).

## Edge case

- **MODULE lama `llama3` vs baru `torchtitan_recipes.models.llama3`** → README 0.4 memakai yang baru;
  bila error `ModuleNotFoundError`, cek `ls torchtitan_recipes/models`.
- **Stable vs nightly** → stable mem-pin torch/torchao; jangan campur wheel CUDA/ROCm beda index.
- **Tokenizer Llama gated** → butuh HF token dan akses model; tanpa itu unduhan 401.
- **Import dari luar repo** → `pip install -e . --no-deps` (jangan minta pip menyelesaikan ulang deps).
- **RL** → butuh `scripts/install_rl_env.sh` (vLLM, Monarch, TorchStore, FlashAttention) terpisah.

## Guardrail

- Jalankan smoke test 1 GPU/10 langkah sebelum job 8+ GPU berjam-jam.
- Jangan menimpa checkpoint terakhir; simpan berversi dan cek bisa dimuat sebelum menghapus yang lama.
- Pastikan `--nnodes` di `#SBATCH` dan `torchrun` sama untuk multi-node.
- Catat commit/versi torch/torchao/torchtitan di setiap run agar hasil reproducible.

## Kriteria selesai

- `NGPU=1 ./run_train.sh` selesai (exit 0) dan log menunjukkan step/loss nyata.
- Recipe target berjalan dijumlah GPU yang diminta, TPS/loss tercatat.
- Checkpoint tersimpan dan bisa dibaca ulang; untuk perubahan paralelisme, konversi DCP berhasil.

## Performance benchmarks (H100, dari repo)

| Model | GPU | Paralelisme | TPS/GPU |
|---|---|---|---|
| Llama 8B | 8 | FSDP | 5.762 |
| Llama 8B | 8 | FSDP+compile+FP8 | 8.532 |
| Llama 70B | 256 | FSDP+TP+AsyncTP | 876 |
| Llama 405B | 512 | FSDP+TP+PP | 128 |

## Supported models

| Model | Ukuran | Verified recipe |
|---|---|---|
| Llama 3 | 1B–405B | `llama3_8b`, `llama3_70b` |
| Qwen3 | 0.6B–32B dense; 30B-A3B, 235B-A22B MoE | `qwen3_14b` |
| Qwen3.5/3.6/3.8 | 0.8B–397B-A17B; 2.4T-A95B | (lihat README) |
| FLUX | Diffusion | recipe Flux |

## Advanced topics

- FSDP2 vs FSDP1/ZeRO: `references/fsdp.md`
- Float8 resep scaling: `references/float8.md`
- Checkpoint & konversi HF: `references/checkpoint.md`
- Model kustom (TrainSpec): `references/custom-models.md`
- Workflow lengkap: `references/common-workflows.md`

## Resources

- GitHub: https://github.com/pytorch/torchtitan
- Paper: https://arxiv.org/abs/2410.06511
- PyTorch Forum: https://discuss.pytorch.org/c/distributed/torchtitan/44

## Sumber (dibuka saat run)

- https://github.com/pytorch/torchtitan (README: install, MODULE/CONFIG recipe, models, Slurm)
- https://pypi.org/pypi/torchtitan/json (0.4.0, Python ≥3.11)
- https://github.com/pytorch/torchtitan/blob/main/torchtitan/config/README.md (panduan config/recipe)

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
