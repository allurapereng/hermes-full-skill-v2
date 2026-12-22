# SKILL: data-ingest
Daftar lengkap sumber data + frekuensi tarik + penanganan kegagalan.

## 1. DATA BURSA LANGSUNG (prioritas 1, gratis)
**Binance Futures**: klines multi-TF, aggTrades, depth, bookTicker, markPrice,
premiumIndex, fundingRate + fundingInfo, openInterestHist, topLongShortAccountRatio,
topLongShortPositionRatio, globalLongShortAccountRatio, takerlongshortRatio,
basis, forceOrders, income, commissionRate, adlQuantile, positionRisk.
**OKX**: candles, trades, books, tickers, open-interest, funding-rate +
funding-rate-history, position-tiers, instruments, mark-price, price-limit,
trades, history-trades, account/positions, account/trade-fee.
**Cadangan/verifikasi**: bursa tambahan untuk cek silang harga (Bybit, Bitget, Deribit
untuk opsi) — berguna untuk deteksi anomali dan arbitrase funding.
Frekuensi: stream real-time untuk harga/funding/OI; REST snapshot tiap 1 menit.

## 2. DERIVATIF & POSISI (prioritas 1)
- Coinglass (OI, funding multi-bursa, peta likuidasi, long/short ratio, ETF flow)
- Coinalyze (funding, OI, basis historis)
- Laevitas, Amberdata (opsi, volatilitas, skew)
- Deribit (DVOL, max pain, gamma exposure, term structure)
- Tardis.dev, Kaiko (tick data historis, order book rekaman)
- Velo Data, Block Scholes (analitik derivatif)
Frekuensi: 5 menit.

## 3. ON-CHAIN (prioritas 2)
- Glassnode, CryptoQuant (netflow bursa, SOPR, MVRV, LTH/STH supply, realized cap)
- Santiment, Nansen, Arkham, Dune, DefiLlama (stablecoin supply, TVL, whale flow)
- Coin Metrics, Artemis (metrik jaringan & fundamental)
- Bitcoin mempool/feerate explorer untuk kondisi jaringan
Frekuensi: 1 jam–harian.

## 4. MAKRO & TRADISIONAL (prioritas 2)
- FRED (data ekonomi dasar), Trading Economics, kalender ekonomi Investing
- CME FedWatch (probabilitas suku bunga)
- Indeks DXY, US10Y yield, NASDAQ, S&P, Gold, Oil, VIX
- Treasury/auction schedule, rilis likuiditas global
Frekuensi: 15 menit untuk harga, harian untuk kalender.

## 5. BERITA & SENTIMEN (prioritas 3)
- CryptoPanic (agregator), The Block, CoinDesk, Blockworks, Cointelegraph
- RSS feed bursa: Binance announcement, OKX announcement (listing/delisting/wallet maintenance)
- X/Twitter list trader & research, Telegram kanal terverifikasi
- LunarCrush, Kaito, Santiment (sentimen sosial terkuantifikasi)
- Alternative.me Fear & Greed Index
Frekuensi: 1 menit untuk announcement bursa, 5 menit untuk berita umum.

## 6. ETF & INSTITUSIONAL
- Farside Investors, SoSoValue (aliran ETF harian)
- 13F filings untuk agregat institusional (kuartalan)
Frekuensi: harian sesudah penutupan pasar AS.

## 7. DATA HISTORIS (untuk backtest)
- Binance public data dump (klines, trades, funding, metrics) — paling murah & lengkap
- OKX history candles + history funding
- CryptoDataDownload, Kaggle dataset sebagai pelengkap
- Tardis/Kaiko untuk order book penuh bila butuh simulasi mikro
Frekuensi: sekali tarik, simpan lokal sebagai Parquet.

## 8. STACK PERANGKAT
- Konektor: CCXT, ccxt.pro, python-binance, okx python SDK, binance-futures-connector
- Backtest: vectorbt, backtrader, NautilusTrader, Jesse, freqtrade, Hummingbot
- Data: pandas, polars, DuckDB, Parquet, TimescaleDB
- Infra: Docker, Postgres/SQLite WAL, Redis (cache), Prometheus + Grafana (metrik),
  Grafana Alerting/Telegram bot untuk alarm
- Riset: Jupyter, OpenBB, QuantStats (laporan performa), empyrical untuk metrik risiko

## 9. KUALITAS DATA (WAJIB)
- Deduplikasi by tradeId/orderId.
- Deteksi outlier: harga > 5 × ATR dari bar sebelumnya → tandai, jangan buang tanpa audit.
- Isi gap kline dengan forward-fill HANYA untuk indikator, bukan untuk harga eksekusi.
- Stempel waktu semua data; bila > 2 × interval normal → turunkan keyakinan.
- Simpan snapshot mentah tak termodifikasi untuk replay.

## 10. ANTI-GAGAL
- Tiap sumber punya 2 jalur (primary + fallback).
- Bila 3 sumber turun > 10 menit → mode konservatif (tidak ada entry baru).
- Bila data funding hilang → asumsikan funding 0,03%/8j (kasus konservatif).
