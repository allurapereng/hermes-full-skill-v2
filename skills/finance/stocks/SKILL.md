---
name: stocks
description: "Use when fetching stock quotes, history or comparisons."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [finance, stocks, market-data, yahoo-finance, crypto, ohlcv]
triggers: ["what is the price of AAPL", "stock history for NVDA", "compare these tickers", "BTC price"]
dependencies: [python3]
metadata:
  hermes:
    category: finance
---

# Stocks Skill

Data pasar **read-only** via Yahoo Finance. Lima perintah: `quote`, `search`,
`history`, `compare`, `crypto`. Python stdlib saja — tanpa API key, tanpa pip install.
Endpoint Yahoo tidak resmi dan bisa rate-limit/berubah.

## When to use

- "What is the price of AAPL/TSLA/MSFT?" (harga saat ini).
- "Cari ticker untuk nama perusahaan" / "history NVDA 6 bulan".
- "Compare AAPL MSFT GOOGL" atau "BTC/ETH/SOL price".
- Butuh OHLCV + statistik (min/max/avg/total return) untuk rentang tanggal.

**Bukan untuk:** penempatan order/eksekusi (tidak ada integrasi akun); analisis
fundamental mendalam (data `market_cap`/`pe_ratio` bisa null); prediksi sinyal/trading
(`crypto-analyst`/trading skill); data real-time tick (ini data tertunda/terbatas).

## Langkah kerja

1. Jalankan lewat `terminal`:
   ```bash
   SCRIPT=~/.hermes/skills/finance/stocks/scripts/stocks_client.py
   python $SCRIPT quote AAPL
   ```
   Keluaran JSON di stdout — pipe ke `jq` bila perlu.
2. Pilih perintah: `quote`, `search`, `history --range 1mo|3mo|6mo|1y|5y`,
   `compare`, `crypto` (kirim `BTC`, skrip menambah `-USD`).
3. Bila `market_cap`/`pe_ratio` null pada `quote`, set `ALPHA_VANTAGE_KEY` (kunci gratis:
   https://www.alphavantage.co/support/#api-key) untuk backfill.
4. Beri jeda kecil antar request massal agar tidak kena rate-limit.
5. Laporkan simbol, harga, perubahan, dan waktu data; jangan mengklaim real-time.

## Contoh

```bash
python $SCRIPT quote AAPL MSFT GOOGL TSLA
python $SCRIPT search "Tesla"
python $SCRIPT history NVDA --range 6mo
python $SCRIPT compare AAPL MSFT GOOGL
python $SCRIPT crypto BTC ETH SOL
```

## Edge case

- **Endpoint Yahoo berubah/429** → jelaskan penyebabnya; coba ulang dengan jeda,
  jangan mengarang harga.
- **`market_cap`/`pe_ratio` null** → sesi crumb belum terbentuk; pakai Alpha Vantage
  atau tandai tidak tersedia.
- **Simbol tidak dikenal** → `search` dulu; jangan menebak ticker.
- **Crypto** → `BTC` bukan `BTC-USD` (skrip menambahkannya).
- **Rentang tidak didukung** → hanya `1mo`, `3mo`, `6mo`, `1y`, `5y`; default `1mo`.
- **Pasar tutup** → harga terakhir yang tersedia, bukan error.

## Guardrail

- Read-only: JANGAN menempatkan order atau menghubungkan akun.
- JANGAN menyajikan data sebagai nasihat investasi; sebut keterbatasan dan tanggal data.
- JANGAN mencetak API key; simpan di env.
- JANGAN mengulang request agresif pada 429.

## Kriteria selesai

- `stocks_client.py quote AAPL` exit 0 dengan JSON `symbol` dan `price` numerik.
- Data yang dilaporkan memuat simbol, harga/perubahan, dan rentang waktu.
- Bila field null, sumber backfill atau status "tidak tersedia" dinyatakan.

## Sumber

- https://query1.finance.yahoo.com/v8/finance/chart/AAPL (endpoint chart, dicek langsung)
- https://www.alphavantage.co/documentation (backfill fundamental)
- https://www.alphavantage.co/support/#api-key (kunci gratis)
