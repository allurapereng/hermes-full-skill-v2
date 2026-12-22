# SKILL: exch-okx-futures
versi: 1.0
bursa: OKX Swap (perpetual) & Futures (delivery)
sumber: dokumentasi API resmi OKX v5 + jadwal biaya bursa

## 1. MEKANIK WAJIB PAHAM
- `instType`: SWAP, FUTURES, OPTION. Bot default: SWAP linear (USDT-margined).
- Ukuran posisi dalam KONTRAK, bukan koin. Konversi wajib:
  $$\text{qty}_{ct} = \frac{\text{notional}}{\text{ctVal} \times \text{harga}}$$
  `ctVal`, `lotSz`, `minSz`, `tickSz` wajib dibaca dari `/api/v5/public/instruments`.
- `tdMode`: cross, isolated, cash. Bot: isolated.
- `posSide`: long, short, net. Mode `net` untuk one-way; `long`/`short` untuk hedge.
- `mgnMode` + tier MMR bertingkat per notional.
- Likuidasi berbasis mark price + tier margin. OKX punya mekanisme
  ADL dan juga "insurance fund" — tetap anggap ekor risiko nyata.
- Biaya: maker/taker bertingkat sesuai level akun (volume 30 hari + aset).
  Diskon token platform tersedia. Selalu pakai angka level akun nyata dari endpoint biaya.
- Funding: interval umum 8 jam, dengan clamp; ada endpoint riwayat funding.
- OKX punya `quick_margin` (mode margin kilat) untuk menambah margin posisi isolated.
- OKX punya parameter `closeFraction` untuk menutup sebagian posisi pada order close.

## 2. PETA ENDPOINT (REST v5)
- Publik: `/api/v5/public/instruments`, `/public/delivery-exercise-history`,
  `/public/open-interest`, `/public/funding-rate`, `/public/funding-rate-history`,
  `/public/price-limit`, `/public/opt-summary`, `/public/estimated-price`,
  `/public/discount-rate-interest-free-quota`, `/public/time`,
  `/public/mark-price`, `/public/position-tiers`, `/public/interest-rate-loan-quota`,
  `/public/vip-loan-interest`, `/public/market-tickers`, `/public/books`,
  `/public/books-full`, `/public/candles`, `/public/candles-history`,
  `/public/history-candles`, `/public/trades`, `/public/history-trades`,
  `/public/instrument-tick-bands`, `/public/convert-contract-coin`
- Market: `/api/v5/market/tickers`, `/market/ticker`, `/market/books`, `/market/candles`,
  `/market/history-candles`, `/market/trades`, `/market/history-trades`,
  `/market/open-interest`, `/market/funding-rate`, `/market/funding-rate-history`,
  `/market/price-limit`, `/market/index-tickers`, `/market/exchange-rate`
- Trading: `/api/v5/trade/order`, `/trade/cancel-order`, `/trade/amend-order`,
  `/trade/close-position`, `/trade/order-algo`, `/trade/cancel-algos`,
  `/trade/amend-algos`, `/trade/cancel-advance-algos`, `/trade/order-precheck`,
  `/trade/orders-pending`, `/trade/orders-history`, `/trade/order-archive`,
  `/trade/fills`, `/trade/fills-history`, `/trade/orders-algo-pending`,
  `/trade/orders-algo-history`, `/trade/easy-convert`, `/trade/one-click-repay`,
  `/trade/mass-cancel`, `/trade/batch-orders`, `/trade/cancel-batch-orders`
- Akun: `/api/v5/account/balance`, `/account/positions`, `/account/positions-history`,
  `/account/account-position-risk`, `/account/bills`, `/account/bills-archive`,
  `/account/config`, `/account/leverage-info`, `/account/max-size`,
  `/account/max-avail-size`, `/account/position-mode`, `/account/set-leverage`,
  `/account/set-position-mode`, `/account/set-isolated-mode`, `/account/margin-balance`,
  `/account/set-fee-type`, `/account/trade-fee`, `/account/interest-accrued`,
  `/account/interest-rate`, `/account/max-loan`, `/account/adjust-leverage-info`,
  `/account/set-auto-loan`, `/account/greeks`, `/account/positions-risk`
- Copy trading & grid tersedia untuk ekspansi strategi.

## 3. TIPE ORDER
| `ordType` | Pakai untuk |
|---|---|
| market | eksekusi pasti |
| limit | entry maker |
| post_only | paksa maker |
| fok / ioc | kondisi terisi penuh / langsung |
| optimal_limit_ioc | eksekusi cepat batas harga |
| market + tpTriggerPx/slTriggerPx | TP/SL menempel langsung di entry |
| OCO (`/trade/order-algo`) | TP + SL bersamaan |
| trigger | stop entry / breakout entry |
| move_order_stop | trailing stop |
| iceberg | size tersembunyi |
| twap | eksekusi bertahap |

Parameter krusial: `tdMode`, `ccy`, `clOrdId` (idempotensi), `tag`, `posSide`,
`reduceOnly`, `tgtCcy`, `tpTriggerPxType`, `slTriggerPxType` (pakai `mark`),
`closeFraction`, `banAmend`.

## 4. STREAM WEBSOCKET
- Publik: `books`, `books5`, `books50-l2-tbt`, `bbo-tbt`, `trades`, `tickers`,
  `candle<interval>`, `mark-price`, `index-price`, `funding-rate`,
  `open-interest`, `liquidation-orders`, `price-limit`, `estimated-price`,
  `status`, `instruments`, `opt-summary`
- Privat: `account`, `positions`, `orders`, `orders-algo`, `balance_and_position`,
  `liquidity-insertion-orders`, `algo-advance`, `deposit-info`, `withdrawal-info`
- Aturan: login pakai tanda tangan + `passphrase` + `timestamp`, lalu `subscribe` per `instId`.
- Ping/pong manual (`ping` teks) tiap <25 detik, reconnect dengan backoff.

## 5. BATAS & ERROR
- Limit per endpoint (per 2 detik) dan limit order per instId.
- Error yang wajib ditangani: `50101` timestamp, `50102` expired,
  `50103` seq mismatch, `50104` signature, `50105` passphrase,
  `50111` invalid clOrdId, `50113` invalid sign, `51000` param,
  `51008` saldo kurang, `51020` leverage, `51121` price limit,
  `51149`/`51150` limit order, `51151` instId tidak ada,
  `51166`/`51167` bug order, `51177` jumlah posisi,
  `51603` algoid tidak ketemu, `52900`-`52919` seri algo.
- Presisi: truncate ke `lotSz` dan `tickSz`, hormati `minSz`, `maxLmtSz`.

## 6. ATURAN KHUSUS BOT HERMES
1. Selalu `/trade/order-precheck` sebelum order bernilai besar.
2. SL pakai `slTriggerPxType = mark` untuk hindari eksekusi oleh wick last-price.
3. Supply `clOrdId` deterministik untuk idempotensi.
4. Tarik `/account/trade-fee` nyata akun, simpan, pakai di mesin expectancy.
5. Konversi kontrak pakai `/public/convert-contract-coin` sebelum kirim size.
6. Karena size dalam kontrak, semua rumus R harus dikembalikan ke satuan koin dulu.
7. Rekonsiliasi `/account/positions` vs state lokal tiap 60 detik.
8. Waspadai `amend` — pakai untuk geser SL/TP tanpa cabut order (lebih hemat rate limit).
