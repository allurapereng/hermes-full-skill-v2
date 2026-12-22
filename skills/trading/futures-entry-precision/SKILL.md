---
name: futures-entry-precision
description: "Gerbang presisi tick, SL/TP, dan ukuran futures."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, futures, tick-size, position-sizing, risk]
triggers: ["presisi tick", "SL/TP tidak kena", "ukuran posisi futures", "leverage instrumen"]
dependencies: [python3, okx-api, binance-exchangeinfo, state-json]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal]
---

# Gerbang presisi entry futures

## When to use

- Menyusun atau meninjau entry futures ber-leverage: memilih koin, menghitung SL/TP, menetapkan margin/leverage.
- Mendiagnosa kenapa satu trade merugi jauh melampaui SL (gap, pembulatan tick, ukuran).
- Memeriksa aturan leverage per instrumen sebelum membuka posisi.

Bukan untuk: diagnosa agregat semua trade (`fade-scalp-v5`), memilah pelajaran per koin (`futures-real-market-learning`), atau rencana swing manual (`futures-trading-plan`/`btc-directional-analysis`).

## Langkah kerja

1. Ambil `tickSz`, `lotSz`, `lever` dari instrumen (segar/TTL pendek).
2. Hitung entry/SL/TP dari ATR, bulatkan ke tick ke arah aman.
3. Validasi urutan sisi dan jarak SL ≤ 3%.
4. Tetapkan margin/leverage sesuai mandat dan `min(20, lever_max_koin)`.
5. Pastikan penjaga lokal (uPnL ≤ −140% margin) aktif sebelum entry.

## 1. Pelajaran mahal: satu tick bisa menghapus akun

Insiden nyata (SATS, paper): entry `7.575e-09`, exit tercatat `1e-08` — selisih 1 tick bursa = **+32% harga**, hasilnya **−687% margin** dalam satu trade. SL tidak tersentuh karena pembulatan tick menggeser level SL/TP melampaui harga pasar.

Aturan yang lahir dari itu:

1. **Tolak koin mikro**: harga < `1e-6` USDT (SATS, koin meme desimal-8) → SL/TP tidak dapat dipercaya.
2. **Validasi sisi wajib**: LONG = `sl < entry < tp1 < tp2`; SHORT = `sl > entry > tp1 > tp2`. Tidak urut → **jangan entry**.
3. **Batas jarak SL**: `|sl − entry| / entry ≤ 3%`. Lebih jauh = risiko tak terkendali di leverage tinggi.
4. **Jaring pengaman kerugian**: bila uPnL ≤ −140% margin → tutup paksa di harga pasar. SL bursa bisa dilewati; penjaga lokal tidak.

## 2. Ukuran sesuai mandat

| parameter | nilai |
|---|---|
| margin per entry | $30 (perintah operator bisa mengubah) |
| leverage | 20× (notional $600) — dibatasi `lever_max_koin` |
| risiko per trade | SL 1,3×ATR ≈ 1,0–1,8% harga → **$6–11** (20–37% margin) |
| maks posisi | 2–5 sesuai mandat aktif |
| fee | 0,05%/sisi → 0,10% notional = $0,60 per trade |

**Leverage mengikuti batas instrumen, bukan angka tetap.** Pakai `min(20, lever_max_koin)`; koin maks 10× dibuka 10×. Baca `lever`, `tickSz`, `lotSz` dari `GET /api/v5/public/instruments?instType=SWAP` (OKX) dan simpan di cache universe supaya tidak di-query tiap siklus. Leverage lebih kecil memperkecil fee dalam satuan margin — biaya turun.

Konsekuensi: WR impas = `SL/(SL+TP)`. SL 1,3×ATR, TP1 1,1×ATR → impas ≈ 54%; TP2 1,9×ATR untuk sisa → EV positif selama WR ≥ 55%.

## 3. Tick dan lot: wajib query, tidak boleh diasumsikan

- Harga order harus kelipatan `tickSz`; kuantitas kelipatan `lotSz`. Bulatkan ke arah **aman** (SL lebih jauh, TP lebih dekat) lalu validasi ulang urutan sisi.
- **Tick size berubah.** Binance mengumumkan perubahan tick size kontrak USDⓈ-M (beberapa batch pada 2025–2026); tick yang di-cache berhari-hari bisa basi dan membuat order ditolak atau SL bergeser. Ambil `tickSize` dari `exchangeInfo` segar (atau simpan dengan TTL) sebelum menghitung level.
- Simpan `tickSz`/`lotSz` per simbol bersama `lever_max`; kalau instrumen tidak ditemukan, tolak koin.
- Jangan membuka posisi yang `entry`-nya sudah tidak valid terhadap tick terbaru.

### Filter Binance USDⓈ-M yang harus lolos (bukan cuma tick)

`GET /fapi/v1/exchangeInfo` → `symbols[].filters[]`. Empat yang menggigit di praktik:

| filter | aturan lulus |
|---|---|
| `PRICE_FILTER` | `minPrice <= price <= maxPrice` **dan** `(price − minPrice) % tickSize == 0` — perhatikan `minPrice` ikut dikurangi, bukan hanya `price % tickSize` |
| `LOT_SIZE` | `minQty <= qty <= maxQty` dan `(qty − minQty) % stepSize == 0` |
| `MARKET_LOT_SIZE` | batas qty untuk order MARKET (bisa beda dari `LOT_SIZE`) |
| `MIN_NOTIONAL` / `NOTIONAL` | `price × qty >= notional` (ada `applyMinToMarket`/`applyMaxToMarket`) — qty kecil yang lolos lot bisa tetap ditolak |

- `closePosition=true` tidak boleh dikirim bersama `quantity`; untuk TP/SL penuh pakai `STOP_MARKET`/`TAKE_PROFIT_MARKET` + `closePosition`.
- Batas akun (dari `exchangeInfo.rateLimits`): **2400 weight/menit** dan **1200 order/menit**; `X-MBX-ORDER-COUNT-10S` juga dihitung. Jangan polling `exchangeInfo` tiap siklus — cache dengan TTL.
- `newOrderRespType=RESULT` untuk melihat fill langsung; default `ACK` hanya mengembalikan orderId (bukan harga fill). `workingType` default `CONTRACT_PRICE`; pakai `MARK_PRICE` kalau ingin SL mengikuti mark, bukan last.

## 4. Referensi

- `references/insiden-sats.md` — kronologi + angka kerugian presisi tick.
- `references/copy-trader-playbook.md` — sumber data copy-trader OKX, statistik 460 posisi, aturan yang lolos/tidak lolos backtest.
- `references/trend-rsi-backtest.md` — hasil ukur TREND+RSI (45 hari/153 koin), dua gerbang wajib (jackknife koin + split waktu).
- `references/setelan-tunggal-tren-rsi5.md` — setelan tunggal dari 70 varian + cara reproduksi + pitfall cache klines.
- Aturan strategi: `fade-scalp-v5` · ilmu lapangan: `futures-real-market-learning`.

## Contoh

```bash
curl -s 'https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId=BTC-USDT-SWAP' \
  | jq '.data[0] | {tickSz, lotSz, minSz, lever}'
python3 - <<'PY'
entry, sl, tp1, tp2, tick = 60000.0, 59400.0, 61200.0, 62400.0, 0.1
r = lambda x: round(x/tick)*tick
print(r(entry), r(sl), r(tp1), r(tp2), "long_ok=", r(sl) < r(entry) < r(tp1) < r(tp2))
PY
```

## Edge case

- Harga sangat kecil (desimal 8) → tolak, jangan hanya "hati-hati".
- Leverage maksimum turun saat volatilitas naik → query ulang sebelum entry.
- Tick berubah di antara hitung dan kirim → order ditolak; validasi ulang lalu hitung ulang.
- TP1 terisi separuh tapi sisa posisi tidak punya TP → pastikan exit rule untuk sisa ada sebelum entry.
- Gap melewati SL → penjaga lokal (−140% margin) yang menutup; catat sebagai gap, bukan pelanggaran aturan.

## Guardrail

- Jangan menaikkan leverage melebihi `lever_max_koin`; jangan memaksa 20× pada koin 10×.
- Jangan entry bila urutan sisi atau jarak SL gagal — satu pun gagal = tidak entry.
- Jangan melebihi mandate ukuran/maks posisi tanpa perintah operator yang tercatat.
- Sebutkan risiko likuidasi dan fee; jangan menjanjikan hasil.

## Kriteria selesai

- [ ] `sl < entry < tp1 < tp2` (atau kebalikannya) tervalidasi setelah pembulatan tick.
- [ ] `tickSz`, `lotSz`, `lever` diambil dari instrumen dan dicantumkan di log entry.
- [ ] Jarak SL ≤ 3% dan risiko per trade dalam dolar dihitung.
- [ ] Penjaga lokal uPnL ≤ −140% margin aktif dan teruji.

## Sumber

- `https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/common-definition` — `PRICE_FILTER`/`LOT_SIZE`/`MIN_NOTIONAL`, `(price−minPrice)%tickSize==0`, rate limit 2400 weight & 1200 order/menit, `workingType`, `newOrderRespType`.
- `https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Exchange-Information` — `/fapi/v1/exchangeInfo` (sumber `tickSize`/`stepSize` segar).
- `https://www.okx.com/docs-v5/en/#public-data-rest-api-get-instruments` — `tickSz`, `lotSz`, `minSz`, `lever` untuk SWAP.
