# Riset mendalam otonom (`scripts/research.py`)

Menjalankan agen Deep Research untuk laporan bersitasi. Butuh Python 3.9+ dan `httpx`.

## Alur

```bash
python3 -m venv .venv && . .venv/bin/activate       # requirements.txt dari arsip
pip install -r requirements.txt
export GEMINI_API_KEY="…"                            # secret manager, jangan di repo
export DEEP_RESEARCH_CACHE_DIR="$PWD/.cache-riset" DEEP_RESEARCH_TIMEOUT=600
```

```bash
python3 scripts/research.py --query "Riwayat Kubernetes"
python3 scripts/research.py --query "Bandingkan framework web Python" \
  --format "1. Ringkasan\n2. Tabel perbandingan\n3. Rekomendasi"
python3 scripts/research.py --stream --query "…"      # progres real-time
python3 scripts/research.py --continue <interaction_id>
```

- Catat `interaction_id` yang dikembalikan; durasi dan biaya bervariasi.
- Tanpa `--stream`, pantau dengan `--status`. Streaming hanya teks: kombinasi `--format`/`--raw`/`--continue`
  ditolak, bukan diabaikan diam-diam.
- Keluaran baku markdown; `--raw` mengembalikan respons provider (tanpa streaming).
- Cocok untuk riset pasar, landskap pesaing, tinjauan pustaka, due diligence. Bukan untuk fakta tunggal
  (cukup `web_search`).
## Jebakan

- Cache lokal default bisa memuat data klien; arahkan ke direktori privat.
- `--stream` + `--format` ditolak; pilih satu.
