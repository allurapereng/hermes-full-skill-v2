---
name: serving-llms-vllm
description: 'Use when serving LLM throughput tinggi dengan vLLM.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [inference, vllm, llm, serving, openai-api, quantization]
triggers:
  - vllm serve
  - OpenAI compatible endpoint
  - gpu-memory-utilization
  - tensor-parallel-size
  - speculative decoding
dependencies:
  - python>=3.11
  - vllm>=0.35
  - cuda
metadata:
  hermes:
    category: inference
---

# vLLM - High-Performance LLM Serving

Serving LLM throughput tinggi lewat PagedAttention (KV cache berbasis blok) dan continuous batching.
Versi PyPI saat run: **0.35.0** (butuh Python ≥3.11, <3.15). Mendukung endpoint kompatibel OpenAI,
kuantisasi (GPTQ/AWQ/FP8), tensor/data parallel, dan speculative decoding.

## When to use

- Deploy API LLM produksi (banyak request/detik) dengan antarmuka OpenAI-compatible.
- GPU terbatas tetapi model besar: butuh offload/kuantisasi/TP dan kontrol `--max-model-len`.
- Butuh latensi rendah + throughput tinggi untuk chatbot/assistant multi-user.
- Offline batch inference cepat dengan `LLM` Python API.

Bukan untuk: CPU/edge single-user (pakai `llama-cpp`), riset/prototipe sekali jalan (pakai
`transformers`), atau butuh performa absolut NVIDIA-only (bandingkan `tensorrt-llm`).
Untuk benchmark kualitas model, pakai `evaluating-llms-harness` (backend vllm).

## Langkah kerja

1. Pasang: `pip install vllm` (0.35.0) di lingkungan dengan CUDA yang cocok; cek `vllm --version`.
2. Offline cepat: `LLM(model=...)` + `SamplingParams(temperature=..., max_tokens=...)`, lalu `llm.generate(...)`.
3. Server: `vllm serve <model> --host 0.0.0.0 --port 8000`.
4. Atur memori: `--gpu-memory-utilization 0.8` (alias `--device-memory-utilization`), `--max-model-len 4096`
   sesuai konteks yang benar-benar dipakai. Jangan isi 1.0 (sisakan ruang untuk activation/CUDA graph).
5. Skala: `--tensor-parallel-size N` (bilangan pangkat 2), atau data parallel multi-instance di belakang LB.
6. Optimasi: `--max-num-seqs`, `--enable-prefix-caching` (prompt berulang), `--enable-chunked-prefill`
   (prompt panjang), `--quantization awq|gptq|fp8`.
7. Verifikasi dengan `curl /v1/models` dan satu chat completion; ukur `nvidia-smi` (>80% utilization saat beban).
8. Untuk speculative decoding: `--speculative-config '{"model":"<draft>","num_speculative_tokens":5,"method":"draft_model"}'`
   (`--speculative-model` sudah dihapus).

## Contoh

```python
from vllm import LLM, SamplingParams

llm = LLM(model="meta-llama/Llama-3.1-8B-Instruct", max_model_len=8192,
          gpu_memory_utilization=0.85)
sampling = SamplingParams(temperature=0.7, max_tokens=256)
outputs = llm.generate(["Explain quantum computing"], sampling)
print(outputs[0].outputs[0].text)
```

```bash
vllm serve meta-llama/Llama-3.1-8B-Instruct \
  --host 0.0.0.0 --port 8000 \
  --gpu-memory-utilization 0.8 --max-model-len 8192 \
  --max-num-seqs 256 --enable-prefix-caching

python - <<'PY'
from openai import OpenAI
c = OpenAI(base_url="http://localhost:8000/v1", api_key="EMPTY")
r = c.chat.completions.create(model="meta-llama/Llama-3.1-8B-Instruct",
    messages=[{"role":"user","content":"Hello!"}])
print(r.choices[0].message.content)
PY
```

## Edge case

- **OOM saat load** → turunkan `gpu_memory_utilization` (0.7–0.85), `--max-model-len`, atau pakai AWQ/GPTQ/FP8.
- **OOM saat runtime (KV cache penuh)** → turunkan `--max-num-seqs`/`--max-model-len`, atau tambah GPU/TP.
- **Model tidak ditemukan/arsitektur kustom** → `--trust-remote-code` (hanya model yang dipercaya).
- **TTFT tinggi** → `--enable-prefix-caching` untuk system prompt berulang; chunked prefill untuk prompt panjang.
- **Throughput rendah** → cek `nvidia-smi`; naikkan `--max-num-seqs`, pastikan TP = pangkat 2.
- **Speculative decoding error** → gunakan `--speculative-config` JSON (flag lama dihapus); method harus cocok.
- **Port sudah dipakai** → ganti `--port` atau hentikan proses lama; jangan paksa kill tanpa cek.
- **Versi/Python** → 0.35.0 butuh Python ≥3.11 <3.15; wheel CUDA harus sesuai driver.

## Guardrail

- Jangan mengekspos endpoint tanpa auth/proxy; `api_key="EMPTY"` hanya untuk localhost.
- Jangan pakai `--trust-remote-code` untuk model tak dikenal (eksekusi kode dari repo).
- Sisakan VRAM untuk sistem; `gpu_memory_utilization=1.0` sering crash saat beban.
- Batasi `max_tokens` dan panjang input di gateway untuk mencegah biaya/latensi liar.

## Kriteria selesai

- `GET /v1/models` mengembalikan model, dan satu chat completion menghasilkan teks.
- Throughput/latensi terukur (mis. `vllm bench serve`) dan GPU utilization wajar.
- Restart server berhasil dengan flag yang sama; log tidak menunjukkan error OOM.

## When to use vs alternatives

- **llama.cpp**: CPU/edge, single-user. **transformers**: riset/prototipe. **TensorRT-LLM**: NVIDIA-only,
  performa maksimum. **TGI**: ekosistem HuggingFace.

## Hardware requirements

- 7B–13B: 1×A10 (24GB)/A100 (40GB); 30B–40B: 2×A100 40GB (TP); 70B+: 4×A100 40GB atau 2×A100 80GB + AWQ/GPTQ.
- Platform: NVIDIA (utama), AMD ROCm, Intel GPU, TPU.

## Advanced topics

- `references/server-deployment.md`, `references/optimization.md`, `references/quantization.md`,
  `references/troubleshooting.md`, `references/common-workflows.md`

## Resources

- Docs: https://docs.vllm.ai (CLI serve: `/cli/serve.html`)
- GitHub: https://github.com/vllm-project/vllm
- Paper: "Efficient Memory Management for Large Language Model Serving with PagedAttention" (SOSP 2023)
- Community: https://discuss.vllm.ai

## Sumber (dibuka saat run)

- https://pypi.org/pypi/vllm/json (0.35.0, Python ≥3.11 <3.15)
- https://docs.vllm.ai/en/latest/cli/serve.html (flag: max-model-len, gpu/device-memory-utilization,
  max-num-seqs, prefix/chunked, speculative-config)
- https://github.com/vllm-project/vllm (README)
- https://docs.vllm.ai/en/latest/

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
