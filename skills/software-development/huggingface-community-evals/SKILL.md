---
name: huggingface-community-evals
description: "Run Inspect evals via HF Inference or local GPU."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [huggingface, inspect-ai, evals, vllm, inference-providers, gpu]
triggers:
  - menjalankan inspect eval lewat Hugging Face Inference Providers
  - menjalankan inspect-ai di GPU lokal dengan vLLM atau Transformers
  - memilih task inspect-evals lalu mengukur akurasi dengan limit sampel
dependencies:
  - uv (disarankan) atau python >= 3.10
  - inspect-ai dan inspect-evals (dipasang otomatis oleh header PEP 723 / uv)
  - HF_TOKEN untuk model gated/private
  - GPU + vLLM untuk run lokal, atau Inference Provider untuk run remote
metadata:
  hermes:
    category: software-development
    tags: [huggingface, inspect-ai, evals, vllm]
    related_skills: [hugging-face-community-evals, hugging-face-jobs, lighteval]
---

# Hugging Face community evals — menjalankan evaluasi Inspect

Menjalankan tugas `inspect-ai` (termasuk task dari paket `inspect-evals`) memakai
model di Hugging Face Hub: remote lewat Inference Providers, atau lokal di GPU
dengan vLLM/Transformers. Penerbitan `.eval_results`/`model-index` adalah skill
lain (`hugging-face-community-evals`).

## When to use

- Ingin mendapatkan skor model pada task Inspect yang sudah ada (mis. `mmlu`, `gsm8k`) dan butuh perintah siap jalan.
- Punya GPU lokal tetapi belum yakin konfigurasi vLLM/Transformers-nya memadai; perlu smoke test kecil dulu.
- Prompt/soal privat dan ingin eksekusi lokal, atau sebaliknya hanya punya akses Inference Provider tanpa GPU.
- Perlu membandingkan dua model pada task yang sama dengan `--limit` terkontrol.

**Bukan untuk:** menerbitkan `.eval_results`, mengedit `model-index`, membuka PR
community-evals (pakai `hugging-face-community-evals`); menjadwalkan job di
Hugging Face Jobs (pakai `hugging-face-jobs`); menjalankan lighteval (wrapper
lokal menolak eksekusi sampai kompatibilitas diperbaiki).

## Langkah kerja

1. Periksa lingkungan: `uv --version`, `printenv HF_TOKEN`, `nvidia-smi` (untuk mode lokal). Catat hasilnya sebelum menjalankan apa pun.
2. Pilih mode:
   - **A. Remote (Inference Providers)** — `scripts/inspect_eval_uv.py` atau `inspect eval` dengan `--model hf-inference-providers/<org>/<model>`.
   - **B. GPU lokal (vLLM)** — `scripts/inspect_vllm_uv.py`; fallback Transformers dengan `--backend hf --trust-remote-code`.
3. Cek task ada di `inspect-evals` (atau tunjuk direktori task dengan `--tasks-root`). Jangan mengarang nama task.
4. Smoke test dengan limit kecil positif: `--limit 10`. Tunggu selesai, lalu periksa jumlah sampel selesai, log, dan skor.
5. Naikkan limit hanya setelah smoke test bersih; jalankan dua model berurutan untuk perbandingan.
6. Simpan path log `.eval` dan tabel skor. Laporkan hanya angka dari log tersebut.

## Contoh

```bash
# Pemeriksaan awal
uv --version
printenv HF_TOKEN >/dev/null && echo token-ok
nvidia-smi

# A. Remote: orkestrasi lokal, inferensi di Inference Providers
uv run scripts/inspect_eval_uv.py \
  --model meta-llama/Llama-3.2-1B \
  --task mmlu \
  --limit 10

# B. Lokal: vLLM di GPU sendiri
uv run scripts/inspect_vllm_uv.py \
  --model meta-llama/Llama-3.1-8B-Instruct \
  --task gsm8k \
  --limit 20

# B2. Fallback Transformers
uv run scripts/inspect_vllm_uv.py \
  --model microsoft/phi-2 \
  --task mmlu \
  --backend hf \
  --trust-remote-code \
  --limit 20
```

`inspect_eval_uv.py` menerima `--model`, `--task`, `--limit`, `--tasks-root`,
dan `--sandbox`. `--sandbox` hanya penanda backend; eksekusi lokal bukan
kontainer untuk kode yang dihasilkan model.

## Edge case

- **CUDA/vLLM OOM**: turunkan `--max-connections`, turunkan `--gpu-memory-utilization`, atau ganti ke model lebih kecil untuk smoke test.
- **Model gated/private**: `HF_TOKEN` wajib ada di env; jangan tulis token ke argumen atau file proyek.
- **Task tidak dikenal**: cek daftar `inspect_evals`, atau pakai `--tasks-root` ke kopi lokal. Varian `suite|task|shots` dinormalisasi ke nama task saja.
- **Tanpa GPU**: pakai mode remote; jangan memaksakan vLLM.
- **lighteval**: `scripts/lighteval_vllm_uv.py` menolak jalan sampai kompatibilitas selesai — jangan diedit paksa.
- **Biaya provider**: inferensi remote dapat menagih; cek penerima, data, dan anggaran sebelum mengirim prompt.

## Guardrail

- Jangan mengklaim skor benchmark dari run `--limit 10`; sebut jumlah sampelnya.
- Jangan menyentuh bagian publikasi (`.eval_results`, `model-index`, PR) dari skill ini.
- Jangan menjalankan task yang belum diperiksa kode dan kebutuhan resource-nya, terutama yang mengeksekusi kode model.
- Klaim "lulus" hanya untuk pemeriksaan yang benar-benar dijalankan di sesi ini.

## Kriteria selesai

- Exit code 0 dari skrip yang dipilih, dengan log `.eval` tersimpan dan path dilaporkan.
- Jumlah sampel selesai sama dengan `--limit` (atau jumlah penuh bila tanpa limit), diverifikasi dari log.
- Skor dibaca dari hasil, bukan dihitung manual; perintah persis dan versi model dicatat.

## Sumber

- https://huggingface.co/docs/inference-providers/en/guides/evaluation-inspect-ai
- https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_evals/main/CONTRIBUTING.md
- https://huggingface.co/docs/hub/en/eval-results
