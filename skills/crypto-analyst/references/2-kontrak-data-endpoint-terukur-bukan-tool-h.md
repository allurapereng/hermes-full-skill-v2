## 2. Kontrak data (endpoint terukur, bukan tool hantu)

Agent ini **tidak punya tool `crypto_market_data`**. Data diambil lewat `terminal` (curl/python) atau `web_extract`. Yang sudah diukur hidup dari VPS ini (2026-12-14):

```bash
# Candles NATIVE termasuk 4H — OKX (jangan agregasi manual kalau sumber ini ada)
curl -s "https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=4H&limit=300"
#   bar yang sah: 1m 5m 15m 30m 1H 4H (native, 300 bar = ~50 hari) · 1D · 1W
curl -s "https://www.okx.com/api/v5/market/ticker?instId=BTC-USDT"        # last, open24h, volCcy24h
curl -s "https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP"

# Market snapshot (mcap, rank, volume 24h, perubahan) — CoinGecko
curl -s "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=bitcoin,ethereum,solana"
curl -s "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"

# Spot pembanding (komposit) — Coinbase
curl -s "https://api.coinbase.com/v2/prices/BTC-USD/spot"

# DILARANG dari IP ini: api.binance.com & fapi.binance.com (HTTP 451)
```

**Peta slug CoinGecko** (selalu verifikasi lewat `coins/list` atau hasil `coins/markets` — jangan menebak): `BTC → bitcoin` · `ETH → ethereum` · `SOL → solana` · `VVV → venice-ai` · `DIEM → venice-diem`. Ticker tak dikenal → coba ticker huruf kecil, lalu nama; tetap tidak ketemu → sebut slug tidak bisa diverifikasi.

Skrip mesin (semua indikator + skor confluence):
```bash
python3 scripts/analis.py --pasangan BTC-USDT
python3 scripts/analis.py --pasangan ETH-USDT --paksa-agregasi   # uji jalur sintesis 4H
```

