---
name: polymarket
description: "Use when querying Polymarket odds, orderbooks or history."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, prediction-markets, polymarket, clob, gamma-api, data-api]
triggers: ["what are the odds of X", "Polymarket market price", "orderbook for this market", "prediction market history"]
dependencies: [python3]
metadata:
  hermes:
    category: research
---

# Polymarket — Prediction Market Data

Ambil data pasar prediksi Polymarket lewat REST API publik. Semua endpoint read-only,
tanpa autentikasi. Referensi lengkap + contoh curl: `references/api-endpoints.md`.

## When to use

- "What are the odds of X?" / "Polymarket market price".
- User minta harga, orderbook, atau riwayat harga pasar prediksi.
- User ingin memantau pergerakan pasar atau mencari event lewat kata kunci.
- Butuh probabilitas implisit dari harga Yes/No.

**Bukan untuk:** trading/penempatan order (butuh auth wallet EIP-712); berita/opini
umum (`web_search`); taruhan olahraga non-Polymarket; analisis fundamental saham
(`stocks`).

## Langkah kerja

1. **Cari** lewat Gamma API (`gamma-api.polymarket.com`, endpoint public-search).
2. **Parse** respons: event berisi `markets[]`; ambil `question`, `outcomePrices`,
   `volume`, `clobTokenIds`, `conditionId`.
3. **Sajikan**: harga sebagai persen — `["0.652","0.348"]` → "Yes: 65.2%, No: 34.8%";
   selalu sertakan pertanyaan pasar + volume.
4. **Deep dive**: `clobTokenIds` untuk orderbook, `conditionId` untuk price history
   (`https://clob.polymarket.com/prices-history`).
5. **Data API v2** untuk posisi/trade: `https://data-api.polymarket.com/v2/...`
   (amplop `data` + `pagination`; tanpa API key). Lihat
   https://docs.polymarket.com/api-reference/data-api/overview
6. Skrip bantu: `python scripts/polymarket.py`.

## Contoh

```bash
curl -s "https://gamma-api.polymarket.com/markets?limit=1&active=true" | head -c 400
curl -s "https://data-api.polymarket.com/v2/positions?user=0x...&limit=1"
```

Konsep kunci: Events 1:many Markets; pasar biner Yes/No dengan harga 0.00–1.00;
harga = probabilitas; volume dalam USDC.

## Edge case

- **Field double-encoded** (`outcomePrices`, `outcomes`, `clobTokenIds` berupa string
  JSON di dalam JSON) → `json.loads(market['outcomePrices'])` di Python.
- **Data API v1 vs v2** → v2 di `/v2`, amplop `data` + `pagination`, kosakata ID
  terpadu; klien v1 perlu migrasi.
- **Riwayat harga kosong** pada pasar baru → sebut belum ada data, jangan isi 0.
- **Pasar tidak aktif/resolved** → cek status sebelum mengutip odds.
- **Rate limit** longgar tetapi tetap: Gamma 4.000/10 dtk, CLOB 9.000/10 dtk, Data
  1.000/10 dtk (umum) — beri jeda untuk batch besar.
- **Beberapa pasar untuk satu event** → pilih pasar yang cocok dengan pertanyaan.

## Guardrail

- Read-only: JANGAN menempatkan trade; trading butuh wallet + signature EIP-712.
- JANGAN menyajikan harga pasar sebagai kepastian; ini probabilitas implisit.
- JANGAN mengarang odds untuk pasar yang tidak ditemukan.
- JANGAN mencetak/menyalin kunci atau data dompet pribadi.

## Kriteria selesai

- Pertanyaan pasar, persentase Yes/No, dan volume (bila ada) dilaporkan.
- Sumber API/endpoint disebut; respons mentah dapat direproduksi.
- Tidak ada klaim odds tanpa pasar yang benar-benar ditemukan.

## Sumber

- https://docs.polymarket.com/api-reference/data-api/overview
- https://docs.polymarket.com/developers/gamma-markets-api/gamma-structure
- https://docs.polymarket.com/api-reference/markets/get-prices-history
- https://gamma-api.polymarket.com/markets?limit=1&active=true (dicek langsung)
