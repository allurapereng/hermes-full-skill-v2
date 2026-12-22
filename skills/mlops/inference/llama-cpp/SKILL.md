---
name: llama-cpp
description: 'Use when jalankan model GGUF lokal lewat llama.cpp.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, inference, llama-cpp, gguf, local]
triggers:
  - llama-server -hf
  - llama-cli
  - GGUF
  - quant Q4_K_M
dependencies:
  - llama.cpp
  - python>=3.10
metadata:
  hermes:
    category: inference
---

# llama.cpp + GGUF

Untuk inferensi GGUF lokal (CPU, Apple Silicon, CUDA, ROCm, Intel), pemilihan quant, dan penemuan
repo/model di Hugging Face yang sudah mendukung llama.cpp.

## When to use

- Run local models on CPU, Apple Silicon, CUDA, ROCm, or Intel GPUs.
- Find the right GGUF for a specific Hugging Face repo.
- Build a `llama-server` or `llama-cli` command from the Hub.
- Search the Hub for models that already support llama.cpp.
- Enumerate available `.gguf` files and sizes for a repo.
- Decide between Q4/Q5/Q6/IQ variants for the user's RAM or VRAM.

Bukan untuk: GPU server throughput tinggi (pakai `serving-llms-vllm` atau `tensorrt-llm`),
fine-tuning (pakai `peft`/`trl-fine-tuning`), atau menyajikan API tanpa model lokal (pakai klien API
provider).

## Langkah kerja

1. Pasang: `brew install llama.cpp` (macOS/Linux), `winget install llama.cpp` (Windows), atau build:
   ```bash
   git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
   cmake -B build -DGGML_CUDA=ON      # CPU: tanpa -DGGML_CUDA; Metal: -DGGML_METAL=ON
   cmake --build build --config Release -j
   ```
   Cek: `llama-cli --version` (llama.cpp bergerak cepat; catat build/commit bila melapor).
2. Cari repo: `https://huggingface.co/models?apps=llama.cpp&sort=trending` atau
   `...?search=<term>&apps=llama.cpp`.
3. Ambil daftar file + ukuran lewat tree API:
   `https://huggingface.co/api/models/<repo>/tree/main?recursive=true`.
4. Jalankan: `llama-cli -hf <repo>:<quant>` atau `llama-server -hf <repo>:<quant> -c 4096`.
   Untuk nama file khusus: `llama-server --hf-repo <repo> --hf-file <file.gguf> -c 4096`.
5. Uji endpoint OpenAI-compatible: `curl localhost:8080/v1/chat/completions ...` (default port 8080).
6. Catat RAM/VRAM terpakai dan kecepatan token/s; turunkan quant atau `-ngl` (lapisan GPU) bila OOM.

## Memilih quant

Gunakan halaman Hub dulu, heuristik kedua.

- Utamakan quant yang ditandai kompatibel untuk perangkat pengguna.
- Chat umum: mulai `Q4_K_M`.
- Kode/teknis: `Q5_K_M` atau `Q6_K` bila memori cukup.
- RAM sangat ketat: `Q3_K_M`, `IQ` variant, atau `Q2` hanya bila pengguna memprioritaskan muat.
- Multimodal: sebut `mmproj-*.gguf` terpisah; itu proyektor, bukan model utama.
- Jangan menormalkan label repo: bila halaman menulis `UD-Q4_K_M`, laporkan `UD-Q4_K_M`.

## Mengambil daftar GGUF dari repo

Kembalikan: filename, ukuran, label quant, dan apakah model utama atau proyektor. Abaikan kecuali
diminta: README, BF16 shard, imatrix/calibration. Contoh: repo `unsloth/Qwen3.6-35B-A3B-GGUF`
menampilkan chip `UD-Q4_K_M`/`Q8_0`, sedangkan tree API memberi path
`Qwen3.6-35B-A3B-UD-Q4_K_M.gguf` + ukuran byte — pakai tree API untuk nama file persis.

## Pola URL

```text
https://huggingface.co/models?apps=llama.cpp&sort=trending
https://huggingface.co/models?search=<term>&apps=llama.cpp&sort=trending
https://huggingface.co/models?search=<term>&apps=llama.cpp&num_parameters=min:0,max:24B&sort=trending
https://huggingface.co/<repo>?local-app=llama.cpp
https://huggingface.co/api/models/<repo>/tree/main?recursive=true
```

## Format jawaban

```text
Repo: <repo>
Recommended quant from HF: <label> (<size>)
llama-server: <command>
Other GGUFs:
- <filename> - <size>
Source URLs:
- <local-app URL>
- <tree API URL>
```

## Pitfalls

- **`-hf` gagal 401**: repo gated butuh `HF_TOKEN`; jangan menempel token di chat.
- **OOM setelah load**: turunkan `-ngl` (mis. 20), pakai quant lebih kecil, atau `-c` lebih pendek.
- **`llama-cli` tampak hang**: ia membuka mode chat interaktif; untuk satu kali jalan pakai
  `-p "<prompt>" -n 128 --no-display-prompt` atau `llama-server`.
- **Model tidak menjawab sesuai chat template**: `llama-server` memakai template dari metadata GGUF;
  bila salah, set `--chat-template` atau pakai `--jinja`.
- **Port 8080 dipakai**: set `--port 8081` dan cek `ss -ltnp`.
- **Quant terlalu kecil**: Q2/Q3 pada model kecil sering tidak berguna; selalu bandingkan jawaban
  pada satu prompt yang sama sebelum merekomendasikan penghematan memori.
- **Build CUDA gagal**: pastikan CUDA toolkit + driver cocok, lalu `-DGGML_CUDA=ON` bersih
  (`rm -rf build` sebelum cmake ulang). Untuk Apple Silicon pakai `-DGGML_METAL=ON`.

## Verifikasi

- `llama-cli --version` mencetak versi; `curl -s localhost:8080/v1/models` mengembalikan model.
- Satu prompt deterministik (`temperature=0`) dua kali menghasilkan teks sama.
- Catat token/s dan RAM/VRAM; bila quant diganti, bandingkan kualitas pada prompt sama.
- Kasus salah: file GGUF yang tidak ada harus error jelas, bukan memuat model lain.

## Kriteria selesai

- [ ] Sumber model + nama file GGUF persis (dari tree API) tercatat.
- [ ] Perintah `llama-server`/`llama-cli` berhasil dan endpoint merespons.
- [ ] Angka RAM/VRAM/token-s diukur, bukan dikira.
- [ ] Rekomendasi quant disertai alasan ukuran/VRAM pengguna.

## Sumber

- https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md — build CMake, `GGML_CUDA`, backend CPU/GPU.
- https://huggingface.co/docs/hub/gguf-llamacpp — GGUF + llama.cpp di Hub.
- https://huggingface.co/docs/hub/main/local-apps — halaman local-app dan chip quant.
- https://huggingface.co/api/models/unsloth/Qwen3.6-35B-A3B-GGUF/tree/main?recursive=true — contoh tree API (dibuka 2026-12-21).

## Referensi

- `references/hub-discovery.md`, `references/model-discovery-workflow.md`
- `references/quantization.md`, `references/server.md`, `references/optimization.md`
- `references/advanced-usage.md`, `references/troubleshooting.md`, `references/python-bindings-llama-cpp-python.md`
