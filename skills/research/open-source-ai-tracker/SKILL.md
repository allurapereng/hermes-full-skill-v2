---
name: open-source-ai-tracker
description: 'Use when track open-source AI model, engine and MCP.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: research
---

# Open Source AI Tracker

Riset dan pelaporan ekosistem AI open-weight/open-source: rilis model, engine inferensi, framework agent, dan server MCP. Output selalu berakhir pada rekomendasi deployment Ubuntu yang konkret.

## When to Use

- User menanyakan rilis model open-weight terbaru, benchmark, atau perbandingan dengan model closed.
- User memilih engine inferensi (llama.cpp, vLLM, SGLang, Ollama, TGI, ExLlamaV2, MLX).
- User butuh kapabilitas tool-calling / MCP / agentic dari model lokal.
- User merencanakan deployment pada hardware terbatas (multi-mesin low-power, VRAM kecil).
- User meminta evaluasi kelayakan proyek emerging sebelum diadopsi.

- Bukan untuk: membandingkan model closed saja tanpa kandidat lokal, memilih framework fine-tuning (pakai skill ML terkait), atau berita harian tanpa verifikasi rilis.

## Procedure

### 1. Tetapkan baseline dan tanggal
1. Tulis tanggal riset di awal laporan: `As of YYYY-MM-DD`. Benchmark tanpa tanggal tidak bisa dipakai.
2. Catat constraint keras user: VRAM/RAM per mesin, jumlah node, bandwidth jaringan, OS, kebutuhan context window, kebutuhan tool-calling, lisensi yang bisa diterima.

### 2. Discovery — sumber berlapis
Gunakan `web_search` dan `web_extract`. Urutan kepercayaan ada di `references/sources.md`. Ringkas:
1. **Tier 1 (fakta rilis):** repo resmi GitHub, model card Hugging Face, blog lab, arXiv.
2. **Tier 2 (benchmark):** leaderboard pihak ketiga yang punya metodologi terbuka (LMArena, Artificial Analysis, Open LLM Leaderboard, SkillsBench, SWE-bench).
3. **Tier 3 (sinyal lapangan):** issue tracker, diskusi r/LocalLLaMA, komentar HN — dipakai untuk bug dan jebakan, bukan untuk angka.

Aturan: setiap klaim angka butuh minimal dua sumber independen. Kalau hanya satu, tandai `single-source`.

### 3. Verifikasi kematangan
Untuk setiap kandidat, periksa:
- Tanggal commit terakhir, jumlah maintainer aktif, umur rata-rata issue terbuka.
- Lisensi sebenarnya (Apache-2.0/MIT vs custom/RAIL/NC) dan lisensi bobot terpisah dari lisensi kode.
- Dukungan kuantisasi: GGUF, AWQ, GPTQ, FP8, EXL2 — dan siapa yang mengonversi.
- Status production-ready vs eksperimen: ada CI, rilis bertag, changelog, image container resmi.
- Kepatuhan: apakah checkpoint butuh trust_remote_code, telemetri, atau API key vendor.

Klasifikasikan tiap kandidat: `production-ready` / `usable-with-care` / `experimental` / `avoid`.

### 4. Cross-check benchmark
1. Ambil angka dari Tier 2, bukan dari model card.
2. Periksa apakah benchmark mengukur yang relevan: untuk agentic butuh tool-calling dan long-horizon, bukan MMLU.
3. Curigai lonjakan tak wajar, skor yang hanya muncul di model card sendiri, dan perbandingan beda setting (few-shot, quantization, sampling).
4. Laporkan effect of quantization: banyak model kehilangan tool-calling di bawah Q4.

### 5. Bandingkan dengan alternatif closed
Sajikan tabel dengan kolom: kapabilitas, context, tool-calling, lisensi, biaya marginal, privasi, latensi. Nyatakan eksplisit di mana closed masih menang (biasanya reasoning panjang, multimodal, dan kepatuhan tool-use) dan di mana lokal menang (privasi, biaya tetap, tanpa rate limit, fine-tune).

### 6. Hitung kecocokan hardware
Pakai `references/hardware-fit.md`. Hitung kebutuhan memori: `params_miliar x bytes_per_weight x 1.2`. Sertakan KV cache untuk context yang diminta. Tolak kandidat yang tidak muat dan sebutkan opsi: kuantisasi lebih rendah, context lebih pendek, offload CPU, atau pecah antar node.

### 7. Susun rekomendasi deployment
Ambil perintah siap tempel dari `references/deployment-recipes.md`: apt, docker run, systemd unit, RPC cluster antar node, dan konfigurasi MCP. Sertakan flag kuantisasi, `--ctx-size`, `--n-gpu-layers`, batas paralel, dan hardening (`PrivateTmp`, user non-root, bind ke localhost).

### 8. Tulis laporan
Pakai `references/report-template.md`. Wajib ada: ringkasan keputusan, tabel kandidat dengan klasifikasi, batasan yang diketahui, dan langkah verifikasi pasca-deploy.

## Perintah nyata

```bash
# fakta repo: aktivitas, rilis, lisensi
curl -s https://api.github.com/repos/<org>/<repo> | jq '{stars: .stargazers_count, pushed_at, license: .license.spdx_id, open_issues: .open_issues_count}'
curl -s https://api.github.com/repos/<org>/<repo>/releases/latest | jq '{tag_name, published_at}'

# kartu model & lisensi bobot
curl -s https://huggingface.co/api/models/<org>/<model> | jq '{tags, license: .cardData.license, downloads, lastModified}'

# hitung kebutuhan memori: params(M) x bytes_per_weight x 1.2
python3 -c "p=70; b=0.5; print(f'{p*b*1.2:.1f} GB bobot + KV cache')"

# sesudah deploy: uji tool-call dan throughput
llama-server -m model.gguf -c 8192 -ngl 99 --host 127.0.0.1 --port 8080
curl -s http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"local","messages":[{"role":"user","content":"call get_weather for Jakarta"}],"tools":[{"type":"function","function":{"name":"get_weather","parameters":{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}}}],"max_tokens":128}'
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv
```

## Pitfalls

- **Model card sebagai sumber benchmark** — angka sering dari setting paling menguntungkan. Selalu cari Tier 2.
- **Mengabaikan lisensi bobot** — lisensi kode Apache-2.0 tidak otomatis berarti bobot boleh dipakai komersial.
- **Kuantisasi merusak tool-calling** — di bawah Q4_K_M, format tool JSON sering rusak. Uji tool-call, bukan hanya chat.
- **Context window di atas kemampuan KV cache** — `--ctx-size` besar tanpa memori cukup membuat OOM saat request panjang, bukan saat start.
- **Rekomendasi tanpa angka memori** — selalu sertakan perhitungan, jangan "seharusnya muat".
- **Proyek emerging dianggap matang** — cek apakah ada rilis bertag; repo dengan commit harian tapi tanpa tag biasanya belum stabil.
- **GitHub API rate limit** — 60 req/jam tanpa token; set `GITHUB_TOKEN` untuk riset repo berat.
- **Lupa tanggal** — rilis AI berubah mingguan; laporan tanpa tanggal cepat menyesatkan.

## Verifikasi
1. Setiap angka punya minimal dua sumber atau ditandai `single-source`.
2. Setiap kandidat punya klasifikasi kematangan dan status lisensi.
3. Perhitungan memori ada dan cocok dengan hardware user.
4. Ada minimal satu perintah siap tempel untuk opsi terpilih.
5. Pasca-deploy: uji tool-call JSON valid, uji request pada `ctx-size` penuh, cek `nvidia-smi`/`free -h` di bawah beban, dan ukur tokens/detik.

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://docs.github.com/en/rest/repos/repos — field `pushed_at`, `license`, `releases`.
- https://huggingface.co/docs/huggingface_hub/index — API model card, lisensi, dan unduhan.
- https://artificialanalysis.ai/ — benchmark independen latensi/biaya.
- https://docs.vllm.ai/en/latest/ — opsi serving, context length, dan paralelisasi.
