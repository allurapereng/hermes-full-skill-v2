---
name: evaluating-llms-harness
description: 'Use when benchmark LLM dengan lm-eval-harness.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [evaluation, lm-eval, benchmark, mmlu, gsm8k, vllm]
triggers:
  - lm-eval run
  - lm_eval --model
  - benchmark MMLU GSM8K
  - evaluasi model HF
  - lm-eval ls tasks
dependencies:
  - python>=3.10
  - lm-eval>=0.4.13
  - "lm_eval[hf] atau lm_eval[vllm]"
metadata:
  hermes:
    category: evaluation
---

# lm-evaluation-harness - LLM Benchmarking

Menilai LLM pada 60+ benchmark akademik (MMLU, HumanEval, GSM8K, TruthfulQA, HellaSwag) dengan prompt
dan metrik standar. Versi PyPI saat run: `lm-eval` 0.4.13 (butuh Python ≥3.10). Sejak rilis akhir 2025
paket dasar **tidak** menyertakan `transformers`/`torch`; pasang backend terpisah.

## When to use

- Benchmark model untuk paper/laporan, membandingkan kualitas antar-model pada task standar.
- Melacak progres training (checkpoint step-1000 vs step-2000) dengan prompt yang sama.
- Butuh evaluasi reproducible untuk MMLU/GSM8K/HellaSwag/ARC atau task kustom via YAML.
- Evaluasi model API (OpenAI/Anthropic) atau model GGUF lewat backend `hf`.

Bukan untuk: menilai kualitas percakapan multiturn (pakai MT-Bench/AlpacaEval), evaluasi fairness/kalibrasi
luas (pakai HELM), atau tuning prompt optimasi (pakai DSPy). Untuk multimodal gunakan `lmms-eval`.

## Langkah kerja

1. Pasang sesuai backend: `pip install "lm_eval[hf]"` (transformers/torch), `pip install "lm_eval[vllm]"`
   (vLLM), `pip install "lm_eval[api]"` (API), atau gabungan `"lm_eval[hf,vllm,api]"`.
2. Cari task: `lm-eval ls tasks` (atau `--tasks mmlu_stem` untuk subset). Jangan menebak nama task.
3. Jalankan: `lm-eval run --model hf --model_args pretrained=<model> --tasks mmlu --num_fewshot 5`.
   Antarmuka lama `lm_eval --model ...` masih kompatibel (otomatis menyisipkan `run`).
4. Atur batch: `--batch_size auto` atau angka tetap; `--limit 10` untuk uji cepat sebelum run penuh.
5. Simpan hasil: `--output_path results/` dan `--log_samples` untuk analisis per-contoh.
6. Untuk model besar/percepat: backend `vllm` dengan `tensor_parallel_size`/`data_parallel_size`.
7. Baca `results_*.json`; laporkan exact task name, `num_fewshot`, dan metrik (`acc`, `acc_norm`, `exact_match`).

## Contoh

```bash
# HF backend
lm-eval run --model hf \
  --model_args pretrained=meta-llama/Llama-3.1-8B-Instruct,dtype=bfloat16 \
  --tasks mmlu,gsm8k,hellaswag --num_fewshot 5 \
  --device cuda:0 --batch_size auto --output_path results/ --log_samples

# vLLM backend (cepat untuk model besar)
lm-eval run --model vllm \
  --model_args pretrained=<model>,tensor_parallel_size=2,dtype=auto,gpu_memory_utilization=0.8 \
  --tasks lambada_openai --batch_size auto

# Konfigurasi YAML (subcommand baru)
lm-eval run --config eval_config.yaml --tasks mmlu
```

## Edge case

- **Task mengeksekusi kode (HumanEval/MBPP)** ditolak tanpa `--confirm_run_unsafe_code`; flag ini wajib
  dan menandakan Anda paham risiko eksekusi kode model.
- **OOM** → `--batch_size 1`/`auto`, `load_in_8bit`/`dtype=bfloat16`, atau pindah ke backend `vllm`.
- **Hasil beda dari paper** → cek `--num_fewshot` (banyak paper 5-shot), nama task persis (`mmlu`, bukan
  varian lain), dan tokenizer sama dengan model.
- **Base install tidak punya torch** → error `No module named transformers`; pasang `lm_eval[hf]`/`[vllm]`.
- **Model GGUF** → backend `hf` dengan `--model gguf ...` (lihat README bagian GGUF).
- **Evaluasi lama/berat** → pakai `--limit` dan subset task dulu; `--tasks mmlu_stem` untuk MMLU.

## Guardrail

- Jangan pakai `--confirm_run_unsafe_code` pada kode yang tidak dipercaya; jalankan di sandbox/container.
- Jangan membandingkan skor dari fewshot/task/versi harness berbeda tanpa mencatat konfigurasinya.
- Simpan `--output_path` dan log; jangan klaim skor tanpa berkas hasil.
- Untuk model API, batasi `--limit` agar biaya tidak meledak; catat nama model persis.

## Kriteria selesai

- Berkas `results_*.json` ada dan berisi metrik untuk task yang diminta.
- Konfigurasi (model, task, fewshot, batch, versi lm-eval) tercatat di laporan.
- Uji dengan `--limit 10` selesai sebelum run penuh; exit code 0.
- Satu task dijalankan ulang dan skornya sama/stabil.

## Hardware requirements

- **GPU**: NVIDIA (CUDA), jalan di CPU (sangat lambat).
- **VRAM**: 7B ≈ 16 GB bf16 / 8 GB 8-bit; 13B ≈ 28 GB / 14 GB; 70B butuh multi-GPU atau kuantisasi.
- **Waktu** (7B, 1×A100): HellaSwag ~10 mnt, GSM8K ~5 mnt, MMLU penuh ~2 jam, HumanEval ~20 mnt.

## Resources

- GitHub: https://github.com/EleutherAI/lm-evaluation-harness
- Docs: https://github.com/EleutherAI/lm-evaluation-harness/tree/main/docs
- CLI reference: `docs/interface.md`; Task guide: `lm_eval/tasks/README.md`
- Leaderboard: https://huggingface.co/spaces/open-llm-leaderboard/open_llm_leaderboard

## Detail references

- `references/benchmark-guide.md`, `references/custom-tasks.md`, `references/api-evaluation.md`,
  `references/distributed-eval.md`, `references/common-workflows.md`

## Sumber (dibuka saat run)

- https://github.com/EleutherAI/lm-evaluation-harness (README: pip install lm_eval[hf]/[vllm], subcommand)
- https://pypi.org/pypi/lm-eval/json (0.4.13, Python ≥3.10)
- https://raw.githubusercontent.com/EleutherAI/lm-evaluation-harness/main/docs/interface.md (subcommand, flag)
- https://raw.githubusercontent.com/EleutherAI/lm-evaluation-harness/main/docs/task_guide.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
