# Resep Deployment Ubuntu

Semua perintah di bawah ini dijalankan pada Ubuntu 22.04/24.04 di node yang benar-benar dipakai. Verifikasi versi flag sebelum dipakai di produksi — CLI engine berubah cukup cepat.

## llama.cpp — single node

```bash
sudo apt update && sudo apt install -y build-essential cmake libcurl4-openssl-dev git
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
cmake -B build -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc)"
./build/bin/llama-server -m model.Q4_K_M.gguf \
  --host 127.0.0.1 --port 8080 \
  --ctx-size 8192 --n-gpu-layers 999 \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --jinja --parallel 2
```

## llama.cpp RPC — klaster antar mesin

```bash
# node worker (VRAM/RAM donor)
./build/bin/rpc-server -H 0.0.0.0 -p 50052

# node koordinator
./build/bin/llama-server -m model.Q4_K_M.gguf \
  --rpc 10.0.0.11:50052,10.0.0.12:50052 \
  --ctx-size 4096 --n-gpu-layers 999 --host 0.0.0.0 --port 8080
```

Catatan: `--rpc` di atas 1 GbE biasanya lebih lambat daripada satu node dengan kuantisasi lebih rendah. Ukur dulu.

## vLLM — throughput tinggi, GPU besar

```bash
docker run --gpus all --rm -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:latest \
  --model Qwen/Qwen3-8B-AWQ --quantization awq \
  --max-model-len 8192 --gpu-memory-utilization 0.90
```

## Ollama — paling cepat untuk coba-coba

```bash
# Selalu baca skrip installer sebelum menjalankannya; jangan pipa ke shell di node produksi tanpa review.
curl -fsSL https://ollama.com/install.sh -o /tmp/ollama.sh
sed -n '1,40p' /tmp/ollama.sh
OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NUM_PARALLEL=2 ollama serve
ollama pull qwen3:8b-q4_K_M
```

## systemd unit (llama-server)

```ini
[Unit]
Description=llama-server
After=network-online.target

[Service]
Type=simple
User=llm
WorkingDirectory=/srv/llm
ExecStart=/srv/llm/build/bin/llama-server -m /srv/llm/model.Q4_K_M.gguf --host 127.0.0.1 --port 8080 --ctx-size 8192 --n-gpu-layers 999 --jinja
Restart=on-failure
RestartSec=5
PrivateTmp=true
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/srv/llm

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now llama-server
```

## Jembatan MCP

Engine inferensi lokal umumnya bukan klien MCP. Dua jalur yang sah:

1. Pakai frontend yang memang bicara MCP (agent framework), dan arahkan agent itu ke endpoint OpenAI-compatible engine ini.
2. Pasang bridge MCP terpisah. **Jangan tempel nama image dari ingatan** — cari repo resmi bridge, ambil tag rilis yang ada, dan catat URL repo di laporan. Baris di bawah sengaja dibiarkan sebagai placeholder yang harus diisi dari sumber nyata:

```bash
# TODO: isi <registry>/<repo>:<tag> setelah repo bridge diverifikasi dari sumber resminya
docker run --rm -p 3000:3000 -v ~/mcp.json:/app/mcp.json <registry>/<repo>:<tag>
```

Uji dengan inspector resmi sebelum dipakai agent:

```bash
npx -y @modelcontextprotocol/inspector
```

Kriteria lulus: satu tool-call mengembalikan JSON valid dan tool benar-benar terpanggil.

## Hardening

- Bind ke `127.0.0.1`; pakai reverse proxy + auth untuk akses luar.
- Jalankan sebagai user khusus tanpa sudo.
- Batasi `--parallel` agar KV cache tidak OOM.
