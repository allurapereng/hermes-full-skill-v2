# 02 — Sumber data & cara cek

Aturan: **satu angka per klaim**, sebut sumber + waktu ambil. Bila sumber tidak tersedia, tulis "data tidak tersedia" dan turunkan keyakinan.

## Harga & struktur
- Harga spot/futures: exchange API publik (Binance/Bybit/OKX) atau `gmgn-market`, `stocks` (Yahoo) untuk acuan.
- OHLC multi-TF: 1W/1D/4H/1H untuk BOS/CHoCH, EMA 200, ATR.
- Volume & VWAP harian untuk konfirmasi.

## Derivatif
- **Funding rate**: endpoint publik exchange (mis. `GET /fapi/v1/premiumIndex`, `fundingRate` historis).
- **Open Interest**: `GET /fapi/v1/openInterest`, `openInterestHist`.
- **Long/short ratio**: `GET /futures/data/globalLongShortAccountRatio`, top trader ratio.
- **Basis**: futures price − spot index.
- **Likuidasi/heatmap**: agregator publik (Coinglass dsb.) — bila tidak bisa diakses, tulis "tidak tersedia".

## On-chain & ETF
- **ETF net flow**: tabel harian penerbit (Farside/CoinGlass) — catat tanggal & angka USD.
- **Exchange netflow**: CryptoQuant/Glassnode (bila berlangganan); alternatif: alamat exchange publik.
- **Stablecoin supply**: total supply USDT/USDC (API publik).
- **Miner/realized profit**: Glassnode/CryptoQuant; bila tidak ada → lapis diberi 0.

## Makro
- **DXY**: chart index (TradingView/Yahoo `DX-Y.NYB`).
- **US10Y & yield riil**: FRED (`DGS10`, `DFII10`).
- **NASDAQ**: `^IXIC` (Yahoo).
- **Kalender**: CPI, FOMC, NFP, ETF decision — catat tanggal & jam UTC.

## Disiplin pencatatan
1. Selalu sertakan **timestamp UTC** setiap angka.
2. Bila data diambil > 24 jam lalu untuk laporan harian → tandai **basi**.
3. Jangan mencampur satuan: funding dalam %, OI dalam USD atau kontrak (sebutkan).
4. Simpan laporan harian di `laporan/YYYY-MM-DD-btc.md` agar bisa dibandingkan.
