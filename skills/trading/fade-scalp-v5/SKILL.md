---
name: fade-scalp-v5
description: "Diagnosa bot futures FADE v5 dan aturan entry."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, futures, expectancy, diagnosis, pm2]
triggers: ["FADE v5", "bot tidak open", "rugi terus", "diagnosa trade"]
dependencies: [python3, pm2, binance-futures, state-json]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal, browser]
---

# FADE SCALP v5

Mesin: `/root/TRADE/uji/auto_uji.py` · panel `/trade` · aturan lengkap `/root/TRADE/uji/SKILL-TRADE-v5.md`.

## When to use

- Menjalankan atau mengubah bot futures paper/live di panel TRADE.
- Operator bertanya "kenapa bot tidak open" atau "kenapa rugi terus".
- Hasil trade perlu didiagnosis sebelum mengubah aturan.
- Memeriksa eksekusi live (Algo Order, tutup posisi, breaker).

Bukan untuk: mengganti presisi tick/SL (`futures-entry-precision`), memilah pelajaran per koin (`futures-real-market-learning`), atau menyusun rencana trade manual (`futures-trading-playbook`).

## Langkah kerja

1. Baca `state.json` + endpoint `/trade/uji` untuk kondisi sekarang.
2. Kelompokkan trade per `sebab`, hitung expectancy per posisi.
3. Ubah satu gerbang, ukur ≥20 trade baru, catat versi.
4. Verifikasi endpoint, log pm2, dan `pause_until`/`breaker_at_n`.

## Titik impas matematis

Menang 1,4–1,8R vs kalah 1,0R → WR impas ≈ 40%. Versi TP 0,5R butuh WR 72% sehingga mudah rugi meski sering menang. Hitung dengan rumus: `WR_impas = (1 + fee_R) / (1 + RR_efektif)` dan, dengan hasil nyata, `E = WR*avg_win − (1−WR)*avg_loss`. Kalau `WR aktual < WR_impas`, ubah **rasio** (TP/trail), jangan mengecilkan margin.

**Biaya yang wajib masuk `fee_R`** (USDⓈ-M, Regular/VIP0 = maker 0.0200% / taker 0.0500%):

- Round-trip taker (masuk + keluar) = **0,10% notional**. Pada leverage 20× itu **2,0% dari margin**; 15× = 1,5%; 10× = 1,0%. Scap TP 0,5R jadi kehilangan seperlima hasil sebelum slippage — angka ini yang membuat TP rapat terlihat "menang" di hitungan kasar lalu rugi di PnL nyata.
- **Funding** dibayar tiap interval (umumnya 8 jam: 00:00/08:00/16:00 UTC, ada simbol yang 1/2/4 jam). 0,01% per interval × 20× = 0,2% margin. Scalp yang tidur melewati batas funding bisa berubah dari tipis untung jadi rugi — cek `GET /fapi/v1/premiumIndex` (funding rate berjalan + `nextFundingTime`) sebelum menahan posisi.
- Baca `GET /fapi/v1/fundingRate?symbol=...&startTime=...` untuk riwayat; jangan mengasumsikan funding selalu 0,01%.

## Diagnosa sebelum mengubah aturan

1. Baca `state.json` → `trades`; kelompokkan per `sebab`, durasi (menit), jam UTC, `ctx.rsi15`, `ctx.move_atr`, `ctx.tier`, dan `margin`. Satu sesi 78 trade memperlihatkan: SL 12× = seluruh kerugian, TP1/TRAIL/TIME-STOP positif.
2. Hitung expectancy dan WR per posisi (bukan per record: TP1 50% + sisa = satu posisi).
3. Ubah **satu** gerbang per iterasi, lalu ukur ≥20 trade baru sebelum menyimpulkan — dan sebut bahwa 20 trade masih kecil: irisan < 30 trade hanya petunjuk (aturan praktis backtest: 30 untuk edge besar, 100–300 untuk edge moderat).
4. Perbaiki mekanisme yang menumpuk kerugian: SL terlalu sempit (naikkan ke 1,3% atau struktural), trail terlalu rapat (memotong di +0,12R), time-stop terlalu cepat, entry melawan arah dorongan.
5. **Margin bukan penyebab.** Dua kelompok trade dengan margin berbeda bisa berbeda WR karena aturan entry-nya berbeda; memperkecil margin hanya memperkecil untung dan rugi, tidak membalik edge.

## Saat bot kosong (operator akan bertanya)

Kosong adalah keputusan yang sah **hanya bila bisa dijelaskan dengan angka**: sebut komposit 15M, syarat FADE yang tidak terpenuhi, kandidat teratas + skornya, dan gerbang mana yang menahan. Jangan menurunkan ambang diam-diam agar terlihat aktif, dan jangan menyebut bot rusak kalau `open: []` berasal dari filter.

## Preferensi operator (tetap)

- Ukuran/leverage/max posisi **berubah mengikuti perintah operator** ($30→$15, maks 6→4→3, lev 15→20, modal $500→$50). Baca dari panel/`state.cfg` tiap kali; jangan menganggap angka sesi lama berlaku.
- Semua open memakai nominal yang **sama rata** (satu angka, bukan rentang). Posisi lama dengan nominal berbeda dinormalisasi di siklus.
- Jangan menjanjikan "anti kalah". Sampaikan risiko per posisi, drawdown maksimum, dan profit factor.
- Panel wajib menampilkan **menang dan kalah** berdampingan, **WR per posisi** di samping WR per trade, dan **PnL realisasi (net setelah fee) terpisah dari uPnL**; satu angka per metrik.
- Operator boleh memerintahkan **entry manual 1 kandidat**: sebut alasan indikator (5 TF, komposit, ADX, Ichimoku, Squeeze, MFI, PALU), ukuran, SL/TP dalam % margin dan $, jeda `live-bot` sebentar, catat ke `live_ledger.jsonl` + cooldown, lalu nyalakan lagi.

## Eksekusi live Binance (fakta endpoint)

- TP/SL dan trailing stop di USD-M Futures memakai `POST /fapi/v1/algoOrder` dengan `algoType=CONDITIONAL`; tipe yang didukung: `STOP_MARKET`, `TAKE_PROFIT_MARKET`, `STOP`, `TAKE_PROFIT`, `TRAILING_STOP_MARKET`.
- Parameter penting: `triggerPrice`, `workingType` (`MARK_PRICE` atau `CONTRACT_PRICE`, default `CONTRACT_PRICE`), `quantity` tidak boleh dikirim bersamaan dengan `closePosition=true`.
- Bobot: 1 pada limit order 10 detik (`X-MBX-ORDER-COUNT-10S`) dan 1 pada limit 1 menit; 0 pada berat IP. Tetap sisakan `recvWindow` dan tangani `-2021`/`-2010` saat harga trigger sudah terlewati.
- Referensi lengkap: `references/live-binance-algo-orders.md`.

## Contoh

```bash
curl -s localhost:8080/trade/uji | python3 -c "import json,sys;m=json.load(sys.stdin)['metrics'];print(m['trades'],m['winrate'],m['winrate_pos'],m['pnl_total'],m['open'])"
pm2 logs auto-uji --lines 5 --nostream | tail -3
python3 -c "import json;d=json.load(open('/root/TRADE/uji/state.json'));print(d.get('pause_until'),d.get('breaker_at_n'))"
```

## Edge case

- `pause_until` / `breaker_at_n` menyandera bot setelah rugi beruntun → cek dan jelaskan sebelum menyebut "tidak open".
- Bot hidup tapi 0 open berjam-jam: pastikan bukan `state.cfg` lama terbaca (cache) dan bukan simbol yang blocklist.
- Data 20 trade baru belum cukup untuk klaim edge; jangan naikkan ukuran.
- Pergantian jam UTC / sesi tipis → WR per jam berbeda; jangan generalisasi dari satu jam.

## Guardrail

- Satu perubahan parameter per iterasi; catat versi dan tanggal.
- Jangan menurunkan ambang atau melonggarkan gerbang serangan diam-diam.
- Jangan menyebut "bot rusak" tanpa log dan angka; jangan menjanjikan profit.
- Uang nyata: selalu konfirmasi ukuran/leverage dengan operator bila berbeda dari `state.cfg`.

## Kriteria selesai

- [ ] `metrics` dari endpoint dan log pm2 dikutip (3 baris cukup) sebelum menyebut selesai.
- [ ] Diagnosis menyebut `sebab` dengan jumlah dan expectancy per posisi.
- [ ] Setiap perubahan aturan tercatat dan diuji dengan ≥20 trade baru.
- [ ] Eksekusi live diverifikasi (order id/algo id) dan posisi tertutup sesuai aturan.

## Sumber

- `https://www.binance.com/en/fee/futureFee` — USDⓈ-M Regular/VIP0 maker 0.0200% / taker 0.0500%.
- `https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History` — `/fapi/v1/fundingRate` untuk riwayat funding.
- `https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-Info` — funding berjalan & `nextFundingTime` (`/fapi/v1/premiumIndex`).
