---
name: accelerate
description: 'Use when jalankan training PyTorch di multi-GPU atau TPU.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, distributed, accelerate, fsdp, deepspeed]
triggers:
  - accelerate launch
  - Accelerator()
  - multi-GPU training
  - accelerate config
  - FSDP launch
dependencies:
  - python>=3.10
  - torch>=2.2
  - accelerate>=1.16
metadata:
  hermes:
    category: mlops
---

# Hugging Face Accelerate — satu skrip untuk semua perangkat

Accelerate hanya mengabstraksi boilerplate distributed (device placement, mixed precision, launcher).
Kode training tetap PyTorch murni; tidak ada framework baru yang harus dipelajari. Versi terbaru yang
tercatat: 1.16.0.

## When to use

- Skrip PyTorch sudah jalan di satu GPU dan ingin jalan di multi-GPU/TPU tanpa menulis `torchrun`.
- Butuh perpindahan backend yang sama: DDP, FSDP, DeepSpeed, atau Megatron lewat konfigurasi.
- Ingin gradient accumulation, mixed precision, dan checkpoint terdistribusi tanpa kode manual.
- Prototipe cepat yang nanti dipindah ke `torchtitan`/FSDP penuh.

Bukan untuk: training loop high-level dengan callback (pakai `pytorch-lightning`), orkestrasi
hyperparameter multi-node (Ray Train), atau tuning DeepSpeed langsung. Accelerate bukan pengganti
konfigurasi DeepSpeed/FSDP yang benar.

## Langkah kerja

1. Pasang `pip install accelerate` dan cek `accelerate launch --help`.
2. Bungkus loop: `accelerator = Accelerator()`; siapkan `model, optimizer, dataloader, scheduler =
   accelerator.prepare(...)`.
3. Ganti `loss.backward()` dengan `accelerator.backward(loss)`. Jangan memindahkan batch ke device
   manual lagi.
4. Gradient accumulation pakai `with accelerator.accumulate(model):` dan `optimizer.zero_grad()`,
   `accelerator.backward`, `optimizer.step` di dalam blok.
5. Checkpoint: simpan hanya di `accelerator.is_main_process` dengan `accelerator.save_state(dir)`;
   muat dengan `accelerator.load_state(dir)` di semua proses.
6. Set seed dengan `from accelerate.utils import set_seed; set_seed(42)`.
7. Jalankan `accelerate config` sekali per mesin (jawab pertanyaan backend), lalu
   `accelerate launch train.py`. Untuk override cepat: `accelerate launch --num_processes N
   --mixed_precision bf16 train.py`.
8. Verifikasi: cetak `accelerator.num_processes` dan `accelerator.process_index`, cek loss turun,
   lalu bandingkan satu batch dengan run single-GPU.

## Contoh

```python
import torch
from accelerate import Accelerator
from accelerate.utils import set_seed

def main():
    set_seed(42)
    accelerator = Accelerator(gradient_accumulation_steps=4)
    model = torch.nn.Linear(128, 2).to(accelerator.device)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-4)
    loader = torch.utils.data.DataLoader(dataset, batch_size=8)

    model, opt, loader = accelerator.prepare(model, opt, loader)
    for epoch in range(2):
        for batch in loader:
            with accelerator.accumulate(model):
                opt.zero_grad()
                loss = torch.nn.functional.cross_entropy(model(batch["x"]), batch["y"])
                accelerator.backward(loss)
                opt.step()
            if accelerator.is_main_process:
                accelerator.log({"loss": loss.item()}, step=epoch)
    accelerator.save_state("checkpoint/")
    accelerator.end_training()

if __name__ == "__main__":
    main()
```

```bash
accelerate config                     # tulis ~/.cache/huggingface/accelerate/default_config.yaml
accelerate launch train.py             # memakai config
accelerate launch --num_processes 4 --mixed_precision bf16 train.py
CUDA_VISIBLE_DEVICES=0,1 accelerate launch --num_processes 2 train.py
```

## Edge case (pitfalls)

- **`batch.to("cuda")` manual**: setelah `prepare()`, Accelerate yang menempatkan; pindah manual bisa
  salah device atau mengalahkan sharding.
- **Gradient accumulation tidak bekerja**: harus dibungkus `accelerator.accumulate(model)`; jika tidak,
  langkah optimizer dan skala loss salah.
- **Deadlock saat save**: `save_state` tanpa `wait_for_everyone()`/`is_main_process` bisa menggantung;
  simpan hanya dari main process dan sinkronkan sebelum lanjut.
- **Hasil beda dengan single-GPU**: batch size efektif berubah (num_processes × batch × accum), dan
  seed tiap proses harus diset; sesuaikan LR atau bandingkan loss per langkah.
- **FSDP/DeepSpeed butuh konfigurasi**: `accelerate config` memilih backend, tetapi `fsdp_config.yaml`
  atau deepspeed config tetap perlu benar; accelerator tidak menebak optimizer state sharding.
- **Multi-node**: `--num_machines` dan `--machine_rank` harus cocok di semua node, dan master address
  dapat dijangkau. Mulai dari satu node dulu.
- **Checkpoint antar-topologi**: `save_state` menyimpan shard; memuatnya dengan jumlah GPU berbeda
  butuh `accelerator.load_state` pada topologi sama atau konversi khusus.

## Guardrail

- Jangan menganggap `accelerate launch` otomatis memperbaiki OOM model besar; OOM tetap OOM tanpa
  FSDP/DeepSpeed yang dikonfigurasi.
- Jangan menyimpan checkpoint di path lokal yang tidak dibagi saat multi-node.
- Uji satu langkah dulu dengan `--num_processes 1` sebelum menaikkan proses; jangan meninggalkan job
  multi-GPU tanpa batas waktu.
- Jangan menaruh token/data sensitif di `accelerator.log` atau config.

## Kriteria selesai

- [ ] `accelerate launch` berjalan di topologi yang diminta dan mencetak jumlah proses benar.
- [ ] Loss pada 20–50 langkah pertama turun atau stabil (bukan NaN).
- [ ] `save_state` menghasilkan berkas dan `load_state` berhasil di run terpisah.
- [ ] Batch size efektif dan mixed precision dicatat di log eksperimen.

## Sumber

- https://huggingface.co/docs/accelerate/basic_tutorials/launch (`accelerate config`, `accelerate launch`, env)
- https://pypi.org/project/accelerate (1.16.0)
- https://huggingface.co/docs/accelerate/package_reference/cli

## Referensi

- `references/common-workflows.md`, `references/performance.md`
- `references/megatron-integration.md`, `references/custom-plugins.md`
