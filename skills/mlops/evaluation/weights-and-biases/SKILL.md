---
name: weights-and-biases
description: 'Use when log eksperimen ML, sweep, dan artifact W&B.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, tracking, experiment, wandb, sweeps, artifacts]
triggers:
  - wandb init
  - wandb.log
  - hyperparameter sweep
  - W&B artifact
  - experiment tracking
dependencies:
  - python>=3.10
  - wandb>=0.32
metadata:
  hermes:
    category: evaluation
---

# Weights & Biases — tracking, sweep, artifact

W&B mencatat run, metrik, konfigurasi, artefak, dan garis keturunan model. Versi PyPI yang tercatat:
`wandb` 0.32.0. Untuk eksperimen tanpa internet, ada mode offline dan `wandb sync`.

## When to use

- Training yang perlu dibandingkan antar hyperparameter/seed dengan dashboard dan tabel.
- Hyperparameter search otomatis (sweep Bayes/grid/random).
- Melacak dataset/model sebagai artifact dengan alias dan menghubungkannya ke model registry.
- Tim perlu berbagi run dan membuat report.

Bukan untuk: logging produksi/APM (pakai OpenTelemetry/Prometheus), atau menyimpan data sensitif
dalam jumlah besar. Untuk memilih/menjalankan training, skill ini melengkapi `peft`/`accelerate`.

## Langkah kerja

1. Pasang dan login: `pip install wandb && wandb login`; di server/CI gunakan `WANDB_API_KEY` dari env.
2. Inisialisasi run dengan `wandb.init(project=..., config={...}, group=...)`. Satu proses hanya satu
   run aktif; tutup dengan `wandb.finish()` atau blok `with`.
3. Log metrik numerik per langkah: `wandb.log({"train/loss": loss, "lr": lr}, step=step)`. Hindari
   banyak nama metrik yang berubah-ubah.
4. Catat artefak: buat `wandb.Artifact`, tambah file/dir, `run.log_artifact(...)`, lalu
   `run.use_artifact("name:latest")` di run lain.
5. Untuk sweep: tulis YAML/JSON dengan `program`, `method`, `metric`, `parameters`; jalankan
   `wandb sweep sweep.yaml` lalu `wandb agent <sweep-id>`.
6. Di distributed: inisialisasi hanya di rank 0 (atau semua dengan `group` sama) dan jangan log dari
   semua rank tanpa alasan.
7. Tutup run dan cek di UI: status `finished`, grafik metrik, dan artefak muncul.

## Contoh

```python
import wandb

run = wandb.init(
    project="llm-sft",
    config={"model": "qwen2.5-7b", "lora_r": 16, "lr": 1e-4, "epochs": 2},
    tags=["lora", "baseline"],
)
for step in range(100):
    wandb.log({"train/loss": 1.0 / (step + 1), "train/lr": 1e-4}, step=step)

art = wandb.Artifact("sft-adapter", type="model", metadata={"r": 16})
art.add_file("out/adapter/adapter_model.safetensors")
run.log_artifact(art, aliases=["candidate"])
run.finish()
```

Sweep:

```yaml
program: train.py
method: bayes
metric:
  name: eval/accuracy
  goal: maximize
parameters:
  lr:
    distribution: log_uniform_values
    min: 1e-5
    max: 5e-4
  lora_r:
    values: [8, 16, 32]
```

```bash
wandb sweep sweep.yaml
wandb agent <entity>/<project>/<sweep-id>
```

## Edge case (pitfalls)

- **Log terlalu banyak metrik**: jumlah nama metrik berbeda lebih sering membebani daripada jumlah
  langkah. Free plan membatasi 500.000 nama metrik per run; setelah lewat, logging ditolak.
- **Nested dict**: W&B meratakan `{"a": {"b": 1}}` menjadi `a.b`; ini menambah hitungan nama metrik.
- **`wandb.init` berulang di notebook**: run lama masih aktif; panggil `wandb.finish()` atau pakai
  konteks `with wandb.init() as run:`.
- **Distributed**: semua rank `wandb.init` tanpa `group` menghasilkan run ganda; pilih rank 0 atau
  kelompokkan.
- **Offline**: `WANDB_MODE=offline` lalu `wandb sync wandb/offline-run-*`; jangan lupa sinkron.
- **Artefak besar**: `add_dir` bisa memakan waktu; pakai `add_file` untuk file tunggal dan hormati
  kebijakan retensi.
- **Alias registry**: `:latest` bisa berubah; untuk produksi pakai versi/alias eksplisit.
- **Kunci API di kode**: gunakan env/secret; rotasi bila bocor.

## Guardrail

- Jangan mencatat token, kunci API, atau data pribadi ke `config`/metrik/artefak.
- Jangan mengunggah dataset berlisensi ke project publik; cek visibilitas project.
- Jangan menghapus artefak/model registry yang dipakai produksi tanpa konfirmasi.
- Kuota dan harga berubah — cek halaman pricing sebelum mengandalkan batas free plan.

## Kriteria selesai

- [ ] Run muncul di UI dengan status `finished` dan config lengkap.
- [ ] Minimal satu metrik dan satu artefak tercatat; versi/alias dapat dilacak.
- [ ] Sweep (bila dipakai) menghasilkan beberapa run dan metrik tujuan terbandingkan.
- [ ] Tidak ada rahasia atau data pribadi di log.

## Sumber

- https://docs.wandb.ai/ref/python/run (`wandb.init`, `log`, `finish`, `group`)
- https://docs.wandb.ai/guides/track/limits (batas 500.000 nama metrik Free, kardinalitas)
- https://pypi.org/project/wandb (0.32.0)
- https://docs.wandb.ai/guides/artifacts/artifacts-faqs

## Referensi

- `references/hyperparameter-sweeps.md`, `references/artifacts.md`, `references/core-concepts.md`
- `references/integration-examples.md`, `references/best-practices.md`
