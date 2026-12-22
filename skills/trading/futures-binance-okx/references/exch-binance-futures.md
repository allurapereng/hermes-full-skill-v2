# SKILL: exch-binance-futures
versi: 1.0
bursa: Binance USDT-M / COIN-M Futures
sumber: dokumentasi API resmi Binance Futures + jadwal biaya bursa

## 1. MEKANIK WAJIB PAHAM
- Jenis akun: USDT-M (linear) dan COIN-M (inverse). Bot default: USDT-M.
- Mode posisi: One-way (positionSide=BOTH) dan Hedge (LONG/SHORT terpisah).
  Bot pemula: One-way. Bot multi-strategi paralel: Hedge.
- Mode margin: ISOLATED (default bot) dan CROSS. Isolated wajib untuk strategi berisiko terukur.
- Multi-Assets Mode: margin dari beberapa aset. Default: OFF (lebih mudah diprediksi).
- Leverage: diatur per simbol via endpoint leverage. Leverage ≠ risiko.
- Maintenance Margin (MMR) bertingkat by notional → leverage maksimum turun saat posisi membesar.
- Liquidation engine: likuidasi saat margin ratio tercapai, dihitung dari **MARK PRICE**.
- ADL (Auto-Deleveraging): posisi lawan bisa ditutup paksa saat bursa kekurangan likuiditas.
  Mitigasi: hindari posisi besar di simbol dengan OI ADL quantile rendah.
- Biaya: maker/taker tingkat standar dua digit-basis-point; diskon BNB 10%;
  turun mengikuti volume 30 hari + saldo BNB. Selalu tarik jadwal biaya terbaru per akun
  dan pakai angka nyata akun, jangan asumsi.

Rumus likuidasi (indikatif, long, isolated, one-way):
$$P_{liq} \approx \frac{P_{entry} \times W_{pos}}{W_{pos} + \text{margin} - P_{entry}\times W_{pos}\times\text{MMR}_{rate}}$$
Verifikasi selalu lewat endpoint positionRisk, jangan hitung manual saja.

## 2. PETA ENDPOINT (REST, USDT-M)
Base futures: host Binance Future. Path penting:
- Market data: `/fapi/v1/ping`, `/fapi/v1/time`, `/fapi/v1/exchangeInfo`,
  `/fapi/v1/depth`, `/fapi/v1/trades`, `/fapi/v1/historicalTrades`,
  `/fapi/v1/aggTrades`, `/fapi/v1/klines`, `/fapi/v1/continuousKlines`,
  `/fapi/v1/indexPriceKlines`, `/fapi/v1/markPriceKlines`, `/fapi/v1/premiumIndex`,
  `/fapi/v1/fundingRate`, `/fapi/v1/fundingInfo`, `/fapi/v1/ticker/24hr`,
  `/fapi/v1/ticker/price`, `/fapi/v1/ticker/bookTicker`,
  `/futures/data/openInterestHist`, `/futures/data/topLongShortAccountRatio`,
  `/futures/data/topLongShortPositionRatio`, `/futures/data/globalLongShortAccountRatio`,
  `/futures/data/takerlongshortRatio`, `/futures/data/basis`,
  `/fapi/v1/constituents`, `/fapi/v1/lvtKlines`, `/fapi/v1/indexInfo`
- Akun & trading: `/fapi/v2/balance`, `/fapi/v3/balance`, `/fapi/v2/account`,
  `/fapi/v3/account`, `/fapi/v2/positionRisk`, `/fapi/v3/positionRisk`,
  `/fapi/v1/order` (POST/DELETE/GET), `/fapi/v1/allOrders`, `/fapi/v1/openOrders`,
  `/fapi/v1/openOrder`, `/fapi/v1/order/test`, `/fapi/v1/batchOrders`,
  `/fapi/v1/countdownCancelAll`, `/fapi/v1/leverage`, `/fapi/v1/marginType`,
  `/fapi/v1/positionSide/dual`, `/fapi/v1/multiAssetsMargin`,
  `/fapi/v1/income`, `/fapi/v1/commissionRate`, `/fapi/v1/accountConfig`,
  `/fapi/v1/symbolConfig`, `/fapi/v1/forceOrders`, `/fapi/v1/adlQuantile`,
  `/fapi/v1/userTrades`, `/fapi/v1/positionMargin`, `/fapi/v1/positionMargin/history`
- Konversi & kredit: `/fapi/v1/assetIndex`, `/fapi/v1/multiAssetsMargin`,
  `/fapi/v1/pmExchangeInfo`, `/fapi/v1/pmIncome`
- Testnet tersedia; wajib dipakai untuk uji order sebelum live.

## 3. TIPE ORDER YANG DIDUKUNG
| Tipe | Pakai untuk |
|---|---|
| MARKET | eksekusi pasti, tapi taker + slippage |
| LIMIT (GTC / GTD / IOC / FOK / GTX post-only) | entry maker, kurangi biaya |
| STOP_MARKET / STOP_LIMIT | stop loss |
| TAKE_PROFIT_MARKET / TAKE_PROFIT_LIMIT | target profit |
| TRAILING_STOP_MARKET | trailing berbasis activationPrice + callbackRate |
| LIMIT + closePosition=true | tutup seluruh posisi |
| reduceOnly=true | cegah posisi balik arah |

Parameter krusial: `timeInForce`, `workingType` (MARK_PRICE / CONTRACT_PRICE),
`priceProtect`, `newClientOrderId` (idempotensi), `positionSide`, `closePosition`, `reduceOnly`.
Aturan bot: SL pakai `workingType=MARK_PRICE` + `priceProtect=true`.

## 4. STREAM WEBSOCKET
- Market: `<symbol>@aggTrade`, `@markPrice@1s`, `@kline_<interval>`, `@miniTicker`,
  `@bookTicker`, `@depth<level>@<speed>`, `@forceOrder` (likuidasi), `@ticker`.
- User data: buat listenKey via `/fapi/v1/listenKey`, stream `ACCOUNT_UPDATE`,
  `ORDER_TRADE_UPDATE`, `MARGIN_CALL`, `ACCOUNT_CONFIG_UPDATE`, `STRATEGY_UPDATE`,
  `GRID_UPDATE`, `CONDITIONAL_ORDER_TRIGGER_REJECT`.
- Aturan: perpanjang listenKey tiap <30 menit, rekonstruksi ulang saat putus.

## 5. BATAS & ERROR
- Rate limit berbasis WEIGHT per menit; header `X-MBX-USED-WEIGHT-*`.
  Order dibatasi jumlah order per 10s/1m/24h.
- Backoff: hormati header, jangan retry buta. Gunakan exponential backoff + jitter.
- Error umum yang harus ditangani khusus:
  `-1021` timestamp, `-1022` signature, `-2019` margin tidak cukup,
  `-2027` max leverage, `-4131` limit order, `-1003` rate limit,
  `-2011` CANCEL_REJECT, `-4164` min notional, `-4003` kuantitas.
  Semua error → catat, jangan diamkan.
- Presisi: ambil `tickSize`, `stepSize`, `minQty`, `minNotional` dari exchangeInfo
  lalu truncate (bukan round) dengan helper presisi.
- `countdownCancelAll` = jaring pengaman saat bot mati.

## 6. ATURAN KHUSUS BOT HERMES
1. Set leverage dan marginType SEKALI di inisialisasi, verifikasi hasilnya.
2. Selalu kirim `newClientOrderId` deterministik: `hermes-<strategy>-<ts>-<seq>`.
3. SL selalu tipe STOP_MARKET mark-price; TP boleh LIMIT post-only saat tenang.
4. Wajib `cancelAllOpenOrders` + `countdownCancelAll` tiap sesi.
5. Tarik `commissionRate` nyata akun, simpan, pakai di mesin expectancy.
6. Cek `adlQuantile` sebelum posisi besar; turunkan size bila skor ADL tinggi.
7. Rekonsiliasi posisi tiap 60 detik: bandingkan `/positionRisk` vs state lokal.
8. Uji tiap order baru di `order/test` sebelum ditembak di mode live kecil.
