# Bentuk grafik & sumber data (belijual v2)

## Bentuk grafik & sumber data (belijual v2)

- **Sumber shape**: Dexscreener `/latest/dex/tokens/<mint,...>` (batch 30) → `priceChange{m5,h1,h6,h24}`,
  `txns.h1.buys/sells`, `volume.h1/h6`, `liquidity.usd`, `marketCap`. Cukup untuk klasifikasi
  SEHAT / SPIKE / FADE / TURUN / DATAR / LEMAH tanpa API candle berbayar.
- **Jangan** andalkan `io.dexscreener.com/dex/chart/...` (403, butuh token internal) dan
  GeckoTerminal `/ohlcv` (429 permanen dari IP VPS ini).
- Untuk pool baru (<1 jam) semua jendela Dexscreener berisi angka sama (sejak pool dibuat) →
  shape jadi bias; kalau rentang data sendiri ≥ 2 jam, pakai `_bentuk_lokal()` (rasio candle naik,
  lonjakan maks, posisi puncak, drawdown setelah puncak) yang lebih jujur.
- **Bonding**: kalau koin punya pool DEX → sudah lulus kurva = 100% (label “lulus kurva”);
  `bonding_pct` scanner 0/None jangan ditampilkan sebagai 0.
- **Holders**: scanner sering 0/None → tampilkan “tidak terukur”, dan ganti dengan metrik nyata
  dari chain: `getTokenSupply` + `getTokenLargestAccounts` → porsi top-1 & top-10 supply.
- Konsentrasi = 2 panggilan RPC/koin → batasi (hanya sinyal beli atau mcap ≥ $100K, maks 60/refresh)
  dan hangatkan cache di thread latar tiap 120 dtk, kalau tidak `/api/data` butuh puluhan detik.
- Level TP/SL dihitung dari **market cap**, bukan harga per koin — label UI harus menyebut “mcap”.
- Endpoint `/api/koin?ca=<mint>` untuk memeriksa CA tempelan user (di luar daftar scan).

