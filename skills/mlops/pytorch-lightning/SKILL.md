---
name: pytorch-lightning
description: 'Use when loop latih PyTorch dirapikan jadi Trainer.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, lightning, pytorch, distributed]
triggers:
  - LightningModule
  - Trainer(max_epochs
  - DDPStrategy
  - pip install lightning
dependencies:
  - python>=3.10
  - lightning>=2.6
  - torch
metadata:
  hermes:
    category: mlops
---

# PyTorch Lightning — loop latih jadi LightningModule + Trainer

Lightning memisahkan kode riset (`LightningModule`) dari mesin latih (`Trainer`): DDP/FSDP,
precision, checkpoint, logging, dan early-stop menjadi argumen, bukan kode tempelan.

## When to use

- Loop latih PyTorch tumbuh dengan `if cuda`, `DistributedSampler`, dan scatter manual.
- Perlu pindah CPU → 1 GPU → multi-GPU tanpa menulis ulang loop.
- Butuh checkpoint, early stopping, dan log terstruktur tanpa memasang TensorBoard sendiri.
- Prototipe riset harus bisa dijalankan ulang oleh orang lain dengan perintah sama.

Bukan untuk: konversi model tanpa framework (pakai loop PyTorch biasa atau `accelerate`), serving
(pakai `serving-llms-vllm`, `tensorrt-llm`, atau `llama-cpp`), atau fine-tune LoRA/QLoRA rezim PEFT
(pakai `peft`/`trl-fine-tuning`; Trainer Lightning boleh, tetapi cerita utamanya di sana).

## Langkah kerja

1. Pasang dan cek versi: `pip install "lightning>=2.6"` lalu
   `python3 -c "import lightning as L; print(L.__version__)"` (2.6.6 pada 2026-12-21).
2. Bungkus model dalam `L.LightningModule`: `training_step`, `configure_optimizers`, opsional
   `validation_step`/`test_step`.
3. Kembalikan `DataLoader` dari `train_dataloader`/`val_dataloader` di module, atau kirim ke `fit`.
4. Pilih `Trainer(accelerator=..., devices=..., precision=...)`. Mulai `accelerator="cpu", devices=1`;
   naik ke `accelerator="gpu", devices=2` hanya setelah satu langkah CPU terbukti benar.
5. Untuk multi-GPU: `strategy="ddp"` (default di GPU) atau `strategy="fsdp"`; multi-node pakai
   `num_nodes` + `strategy="ddp"`. Jangan campur `strategy="ddp_spawn"` dengan notebook.
6. Pasang callback hanya yang dipakai: `ModelCheckpoint`, `EarlyStopping`, `LearningRateMonitor`.
7. Latih, lalu periksa `trainer.callback_metrics`, berkas checkpoint, dan satu batch validasi.

## Contoh minimal

```python
import lightning as L
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from lightning.pytorch.callbacks import ModelCheckpoint, EarlyStopping

class LitMLP(L.LightningModule):
    def __init__(self, hidden=128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(28 * 28, hidden), nn.ReLU(), nn.Linear(hidden, 10))

    def training_step(self, batch, batch_idx):
        x, y = batch
        loss = nn.functional.cross_entropy(self.net(x), y)
        self.log("train_loss", loss, prog_bar=True)
        return loss

    def validation_step(self, batch, batch_idx):
        x, y = batch
        self.log("val_loss", nn.functional.cross_entropy(self.net(x), y), prog_bar=True)

    def configure_optimizers(self):
        return torch.optim.Adam(self.parameters(), lr=1e-3)

x = torch.randn(1024, 28 * 28)
y = torch.randint(0, 10, (1024,))
train_loader = DataLoader(TensorDataset(x[:768], y[:768]), batch_size=32)
val_loader = DataLoader(TensorDataset(x[768:], y[768:]), batch_size=64)

L.seed_everything(42, workers=True)
module = LitMLP()
trainer = L.Trainer(
    max_epochs=5, accelerator="cpu", devices=1, precision="32-true",
    callbacks=[ModelCheckpoint(dirpath="out/ckpt", monitor="val_loss"),
               EarlyStopping(monitor="val_loss", patience=2)],
)
trainer.fit(module, train_loader, val_loader)
print(trainer.callback_metrics)
```

Multi-GPU:

```python
trainer = L.Trainer(accelerator="gpu", devices=2, strategy="ddp", precision="bf16-mixed")
# multi-node: devices=8, num_nodes=4, strategy="ddp"
```

## Pitfalls

- **Validation tidak jalan**: `val_dataloader` tidak dikirim dan tidak didefinisikan di module.
  `trainer.fit(module, train_loader, val_loader)` atau definisikan `val_dataloader()`.
- **OOM**: turunkan `batch_size`, pakai `accumulate_grad_batches=4`, `precision="bf16-mixed"`.
  `precision="bf16-mixed"` butuh GPU Ampere+; di CPU gunakan `"32-true"` atau `"bf16-cpu"`.
- **DDP memunculkan proses di luar dugaan**: Lightning memilih `ddp` bila `devices>1`. Set
  `devices=1` untuk debug; jangan pakai `ddp_spawn` — seam `ddp` sudah default.
- **`self.log` di `training_step` batch terlalu kecil**: set `batch_size` di logger atau
  `self.log(..., on_step=False, on_epoch=True)` agar tidak membanjiri log.
- **Checkpoint tidak bisa di-resume**: `ModelCheckpoint(dirpath=...)` wajib; `trainer.fit(module, ckpt_path="out/ckpt/last.ckpt")`
  untuk melanjutkan. Jangan menyalin `.ckpt` antar-versi Lightning tanpa uji muat.
- **Modul di notebook**: `LightningModule` mendefinisikan `__init__` lalu `trainer.fit` aman; untuk
  `ddp_spawn` objek harus picklable, dan itu sering gagal di Jupyter — pakai `strategy="ddp"` di skrip.
- **Versi**: Lightning 2.x memakai `import lightning as L` (bukan `pytorch_lightning`); paket
  `pytorch-lightning` masih ada tetapi API utamanya sudah pindah ke namespace `lightning`.

## Verifikasi

- Jalankan `trainer.fit` dua kali dengan `L.seed_everything(42, workers=True)`; `train_loss` epoch
  pertama harus sama (deterministik) atau selisihnya dijelaskan.
- Satu kasus sah: 1 epoch CPU selesai dan `trainer.callback_metrics["train_loss"]` bertipe tensor.
- Satu kasus salah: `resume` dari checkpoint yang tidak ada harus gagal dengan pesan jelas, bukan
  diam-diam mulai dari nol.
- Pastikan berkas checkpoint benar-benar ada: `ls -lh out/ckpt/*.ckpt`.

## Kriteria selesai

- [ ] `python3 -c "import lightning"` mengembalikan versi yang dicatat di laporan.
- [ ] Satu run CPU selesai; `callback_metrics` dan checkpoint tercatat.
- [ ] Multi-GPU (bila dipakai) memakai `strategy` eksplisit dan `devices` eksplisit.
- [ ] Tidak ada klaim multi-GPU tanpa `nvidia-smi`/`torch.cuda.device_count()` yang mendukung.

## Sumber

- https://pypi.org/project/lightning — versi 2.6.6 (dibuka 2026-12-21).
- https://lightning.ai/docs/pytorch/stable/core-api/trainer — flag `accelerator`, `devices`, `precision`.
- https://lightning.ai/docs/pytorch/stable/reference/extensions/strategy — `ddp`, `fsdp`, `deepspeed`.
- https://lightning.ai/docs/pytorch/stable/ — dokumentasi utama.

## Referensi

- `references/callbacks.md`, `references/distributed.md`
- `references/hyperparameter-tuning.md`, `references/common-workflows.md`
