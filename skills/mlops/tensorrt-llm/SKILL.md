---
name: tensorrt-llm
description: 'Use when throughput LLM di GPU NVIDIA lewat TensorRT.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, inference, nvidia, tensorrt, serving]
triggers:
  - trtllm-serve
  - tensorrt_llm
  - tensor_parallel_size
  - nvcr.io/nvidia/tensorrt-llm
dependencies:
  - python>=3.10,<3.13
  - tensorrt_llm>=1.3
  - cuda>=13
metadata:
  hermes:
    category: mlops
---

# TensorRT-LLM — serving LLM throughput tinggi di GPU NVIDIA

NVIDIA mengompilasi graf LLM menjadi engine TensorRT lalu menyajikannya lewat API OpenAI-compatible
(`trtllm-serve`). Biaya utamanya waktu kompilasi; imbalannya throughput dan latensi terbaik di
H100/B200 untuk model yang sudah mapan.

## When to use

- Model akan dilayani terus-menerus di GPU NVIDIA (A100/H100/GB200) dan throughput penting.
- Butuh FP8/INT4/FP4, in-flight batching, paged KV cache, atau tensor/pipeline/expert parallelism.
- Sudah punya `vLLM` tetapi latensi/throughput belum cukup dan siap menerima langkah kompilasi.
- Butuh endpoint `/v1/chat/completions` yang kompatibel OpenAI dari satu proses milik sendiri.

Bukan untuk: AMD/CPU/Apple (pakai `serving-llms-vllm` untuk GPU non-NVIDIA, `llama-cpp` untuk
GGUF/CPU), eksperimen cepat yang modelnya sering ganti (vLLM lebih cepat mulai), atau fine-tuning
(pakai `trl-fine-tuning`/`peft`).

## Langkah kerja

1. Cek mesin: `nvidia-smi` (driver + CUDA), `python3 -V`. TensorRT-LLM 1.3.0 (2026-12-21) menuntut
   CUDA 13.x dan Python 3.10–3.12.
2. Pilih jalur pasang:
   - **Container NGC (disarankan)**: `docker run --gpus all -it --rm --ipc=host \
     nvcr.io/nvidia/tensorrt-llm/release:1.3.0` — image ada di `nvcr.io`, bukan Docker Hub.
   - **pip**: `pip install tensorrt_llm` setelah torch yang cocok terpasang. Docs memperingatkan pip
     bisa menimpa `torch==2.9.0+cu130` dengan wheel CUDA 12 (`torch==2.9.0`) sehingga install rusak.
     Cek setelahnya: `python3 -c "import torch; print(torch.__version__, torch.cuda.is_available())"`.
3. Uji API Python dulu (kompilasi + generate satu prompt):
   `llm = LLM(model="...", tensor_parallel_size=N)`, `llm.generate(prompts, SamplingParams(max_tokens=64))`.
4. Baru naik ke server: `trtllm-serve <model> --tp_size <N> --host 0.0.0.0 --port 8000`.
   `--pp_size` untuk pipeline, `--ep_size` untuk expert parallelism (MoE).
5. Uji endpoint: `curl localhost:8000/v1/models` lalu `/v1/chat/completions`. Untuk embedding ada
   `trtllm-serve embeddings`, untuk reranker `trtllm-serve rerank`.
6. Ukur: throughput token/s dan TTFT pada batch nyata; bandingkan dengan baseline sebelum menyebut
   "lebih cepat". Perhatikan cache engine agar start berikutnya tidak kompilasi ulang.
7. Naikkan `--tp_size` hanya setelah satu GPU terbukti benar; ukur lagi (skalinitas tidak linear).

## Contoh

```python
from tensorrt_llm import LLM, SamplingParams

llm = LLM(model="meta-llama/Llama-3.1-8B-Instruct", tensor_parallel_size=1)
out = llm.generate(["Sebut tiga warna dalam satu baris."],
                   SamplingParams(max_tokens=64, temperature=0.2))
print(out[0].text)
```

```bash
# Server OpenAI-compatible; model diunduh lalu dikompilasi saat pertama jalan
trtllm-serve meta-llama/Llama-3.1-8B-Instruct --tp_size 2 --host 0.0.0.0 --port 8000

curl -s localhost:8000/v1/chat/completions -H 'Content-Type: application/json' -d '{
  "model": "meta-llama/Llama-3.1-8B-Instruct",
  "messages": [{"role": "user", "content": "Halo"}],
  "max_tokens": 64
}' | jq -r '.choices[0].message.content'
```

## Pitfalls

- **Kompilasi lama / OOM saat build**: engine TensorRT dibangun per model + TP + dtype. Mulai dengan
  `tp_size=1` dan konteks kecil; jangan langsung 405B. Pertama kali jalan bisa puluhan menit.
- **`pip install tensorrt_llm` merusak torch**: cek `torch.__version__` sesudahnya; bila turun ke
  CUDA 12, pasang ulang wheel `+cu130`. Container NGC menghindari masalah ini.
- **Driver/CUDA tidak cocok**: `no kernel image is available` atau gagal cuInit = driver lebih tua
  dari CUDA yang dituntut. Perbarui driver, bukan menurunkan TensorRT sembarangan.
- **`--tp_size` melebihi GPU**: butuh `N` GPU yang kompatibel NVLink; cek `nvidia-smi -L`. TP lintas
  node butuh MPI (`mpirun`) dan jaringan cepat.
- **Model belum didukung**: arsitektur baru (Qwen3.6, model hybrid/MoE eksperimen) bisa gagal
  dikonversi. Cek daftar model yang didukung di repo sebelum menjanjikan.
- **FP8/FP4 tidak selalu lebih baik**: kuantisasi menurunkan kualitas; ukur pada tugas nyata dan
  simpan opsi fp16/bf16 sebagai pembanding.
- **Port bentrok**: default 8000 sama dengan vLLM; set `--port` eksplisit dan cek `ss -ltnp`.

## Verifikasi

- `curl -s localhost:8000/v1/models` mengembalikan id model yang diminta.
- Satu prompt deterministik (`temperature=0`) diulang 2× memberi teks sama.
- `nvidia-smi` menunjukkan proses memakai GPU yang dimaksud dan memori masuk akal.
- Catat throughput/TTFT terukur; jangan mengutip angka benchmark vendor tanpa menyebut GPU dan batch.

## Kriteria selesai

- [ ] `tensorrt_llm` terpasang di environment yang `torch.cuda.is_available()` True.
- [ ] Satu generate Python dan satu request HTTP berhasil.
- [ ] Tidak ada perubahan tak sengaja pada versi torch/CUDA (dicatat sebelum-sesudah).
- [ ] Angka throughput/TTFT berasal dari pengukuran sendiri.

## Sumber

- https://nvidia.github.io/TensorRT-LLM/latest/installation/installation-guide.html — wheel, container, peringatan torch/CUDA.
- https://nvidia.github.io/TensorRT-LLM/latest/commands/trtllm-serve/trtllm-serve.html — `trtllm-serve`, `--tp_size/--pp_size/--ep_size`, endpoint `/v1/*`.
- https://github.com/NVIDIA/TensorRT-LLM/releases/tag/v1.3.0 — rilis 1.3.0.
- https://nvidia.github.io/TensorRT-LLM/latest/release-notes.html — catatan rilis.

## Referensi

- `references/optimization.md`, `references/multi-gpu.md`, `references/serving.md`
