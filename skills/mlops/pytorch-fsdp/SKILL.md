---
name: pytorch-fsdp
description: 'Use when sharding large-model training across GPUs.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, fsdp, pytorch, distributed]
triggers:
  - FSDP
  - fully_shard
  - torchrun
  - sharded training
dependencies:
  - python>=3.10
  - torch>=2.4
  - torch.distributed.checkpoint
metadata:
  hermes:
    category: mlops
---

# PyTorch FSDP2 — sharding parameter, gradient, optimizer

FSDP memecah parameter, gradien, dan state optimizer ke semua rank, lalu all-gather
saat forward/backward dan reduce-scatter saat backward. FSDP1 sudah deprecated di
PyTorch modern; pakai API **FSDP2** (`fully_shard`) yang berbasis DTensor.

## When to use

- Model tidak muat di satu GPU (7B full fine-tune, 32B QLoRA, 70B di 8×A100).
- Butuh sharding tanpa berpindah ke DeepSpeed/Megatron.
- Melatih model HF dengan `torchrun` di satu node atau beberapa node.
- Melanjutkan checkpoint sharded di jumlah GPU berbeda (resize).

Bukan untuk: pipeline parallelism lintas node ribuan GPU (`torchtitan`), serving/inference
(`serving-llms-vllm`), atau model yang muat di satu GPU (DDP lebih sederhana).

## Langkah kerja

1. Pastikan `torch>=2.4` dan NCCL jalan: `torchrun --standalone --nproc_per_node=8 train.py`.
2. Inisialisasi process group: `dist.init_process_group("nccl")` lalu set device per rank.
3. Buat mesh 1D: `init_device_mesh("cuda", (world_size,))`.
4. Inisialisasi model (boleh di `meta` device), lalu panggil `fully_shard` per layer, **kemudian** root.
5. Buat optimizer setelah `fully_shard` (state optimizer akan ikut sharded).
6. (Opsional) `MixedPrecisionPolicy` bf16 dan `CPUOffloadPolicy` bila VRAM masih sempit.
7. Train loop biasa; gradient clipping pakai `model.clip_grad_norm_(1.0)`.
8. Simpan/muat dengan `torch.distributed.checkpoint` (DCP), bukan `torch.save(model.state_dict())`.

## Contoh

```python
import os, torch, torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.fsdp import fully_shard, MixedPrecisionPolicy, CPUOffloadPolicy

dist.init_process_group("nccl")
torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))
rank, world = dist.get_rank(), dist.get_world_size()
mesh = init_device_mesh("cuda", (world,))

model = MyTransformer().cuda()
for layer in model.layers:                      # per submodule dulu
    fully_shard(layer, mesh=mesh, mp_policy=MixedPrecisionPolicy(
        param_dtype=torch.bfloat16, reduce_dtype=torch.float32))
fully_shard(model, mesh=mesh, offload_policy=CPUOffloadPolicy())  # lalu root

optim = torch.optim.AdamW(model.parameters(), lr=3e-4)
loss = model(torch.randint(0, 100, (2, 512), device="cuda")).float().mean()
loss.backward(); optim.step(); optim.zero_grad()
```

Checkpoint DCP (semua rank harus memanggil):

```python
import torch.distributed.checkpoint as dcp
dcp.save({"model": model.state_dict(), "optim": optim.state_dict()},
         checkpoint_id="ckpt/step-100")
dcp.load({"model": model.state_dict(), "optim": optim.state_dict()},
         checkpoint_id="ckpt/step-100")
```

## Edge case

- **`fully_shard` hanya di root** → memori tidak turun; harus per layer/submodule.
- **Optimizer dibuat sebelum `fully_shard`** → state optimizer tidak sharded / error DTensor.
- **Load checkpoint dengan `map_location="cpu"`** → DCP butuh state dict yang cocok dengan sharding;
  gunakan `dcp.load` dengan state dict yang sudah di-`fully_shard`.
- **`Expected all tensors to be on the same device`** → lupa `torch.cuda.set_device(LOCAL_RANK)`.
- **Deadlock**: jumlah `fully_shard` yang dipanggil harus sama di semua rank; jangan bungkus
  dengan `if rank == 0`.
- **Resize dunia**: DCP membaca ulang sharding dari mesh saat ini; simpan config model agar
  arsitektur sama sebelum `dcp.load`.
- **NCCL timeout**: cek `NCCL_SOCKET_IFNAME`, firewall antar node, dan `--nnodes/--node_rank`.

## Guardrail

- Jangan pakai FSDP1 (`FullyShardedDataParallel`) di kode baru — deprecated, tidak dapat float8/NF4 hook.
- Jangan commit path checkpoint berisi data ke git; simpan di disk/objek store.
- Jangan mengklaim skalabilitas tanpa mengukur: catat `nvidia-smi` puncak per rank dan waktu step.
- Jangan set `reshard_after_forward=False` tanpa mengukur VRAM; itu menukar memori dengan komunikasi.

## Kriteria selesai

- [ ] `torchrun` 2+ rank selesai satu step tanpa error.
- [ ] VRAM per rank terukur lebih kecil dari single-GPU baseline.
- [ ] Checkpoint DCP tersimpan dan ter-load ulang di jumlah rank yang sama.
- [ ] Loss dibandingkan dengan baseline single-GPU pada langkah yang sama.

## Sumber

- https://docs.pytorch.org/tutorials/intermediate/FSDP_tutorial.html
- https://docs.pytorch.org/docs/main/distributed.fsdp.fully_shard.html
- https://huggingface.co/docs/transformers/en/fsdp
- https://github.com/pytorch/pytorch/blob/main/torch/distributed/checkpoint/examples/fsdp_checkpoint_example.py

Referensi lokal: `references/common-patterns.md`, `references/index.md`, `references/other.md`.
