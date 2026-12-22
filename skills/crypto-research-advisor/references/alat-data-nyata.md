# Sumber data terukur dari VPS ini (diukur 2026-12-14)

Agent ini **tidak punya tool market-data khusus**. Semua di bawah dipanggil lewat `terminal` (curl) atau `web_extract`. Angka = hasil ukur nyata, bukan asumsi.

## Hidup (200) tanpa kunci

```bash
# Harga spot
curl -s "https://api.coingecko.com/api/v3/simple/price?ids=ethereum,bitcoin,solana&vs_currencies=usd"
# -> {"ethereum":{"usd":1446.48},"bitcoin":{"usd":46744}}

# Market cap, volume 24j, high/low, rank
curl -s "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=ethereum&order=market_cap_desc"

# Detail token (market data + developer/community toggle)
curl -s "https://api.coingecko.com/api/v3/coins/ethereum?market_data=true&community_data=false&developer_data=false"

# TVL protokol (DefiLlama)
curl -s "https://api.llama.fi/tvl/aave"            # -> 13641962054.649157
curl -s "https://api.llama.fi/protocol/aave"       # metadata: chains, twitter, gecko_id, cmcId

# Fee/produk nyata protokol — field terverifikasi: total24h, total7d, total30d, total1y, totalAllTime
curl -s "https://api.llama.fi/summary/fees/aave?dataType=dailyFees"
# contoh ukur 2026-12-14: total24h=911.639 · total7d=6.905.170 (USD)
# inilah "fee nyata" — bandingkan dengan apyReward di daftar pool untuk memisahkan emisi token

# Yield semua pool (APY base vs reward — pembeda emisi vs fee nyata)
curl -s "https://yields.llama.fi/pools" | python3 -c "import json,sys;d=json.load(sys.stdin)['data'];d.sort(key=lambda p:-(p.get('tvlUsd') or 0));[print(f\"{p['project']:16} {p['chain']:10} {p['symbol'][:18]:18} tvl={p['tvlUsd']:>14,.0f} apyBase={p.get('apyBase')} apyRew={p.get('apyReward')}\") for p in d[:15]]"

# Stablecoin: supply + mekanisme + harga (cek de-peg)
curl -s "https://stablecoins.llama.fi/stablecoins?includePrices=true"

# Harga konversi lain (Coinbase, tanpa kunci)
curl -s "https://api.coinbase.com/v2/exchange-rates?currency=ETH"
```

## Hidup tapi perlu parameter lengkap

```bash
# Raydium v3 — WAJIB poolType + page + pageSize + poolSortField + sortType
curl -s "https://api-v3.raydium.io/pools/info/mint?mint1=<MINT>&poolType=all&page=1&pageSize=5&poolSortField=liquidity&sortType=desc"
# salah satu param hilang -> balasan hanya pesan error (mis. "query page type error"), bukan data
```

## Flaky / terbatas

| Sumber | Keadaan | Catatan |
|---|---|---|
| `api.dexscreener.com/latest/dex/search?q=...` | kadang 200, sering 429 dari IP ini | pakai sebagai pelengkap, bukan tulang punggung |
| `api.geckoterminal.com/api/v2/...` | 429 rate limit | butuh kunci/plafon lebih tinggi |
| `api.binance.com` / `fapi.binance.com` | **451** (restricted location) | jangan pakai untuk harga; OKX & CoinGecko & Coinbase jalan |
| `api-v3.raydium.io` pool list | butuh 5 param | lihat di atas |

## Cara memakai di jawaban

1. Ambil angka → sebut **sumber + tanggal** (mis. "CoinGecko, 14 Des 2026").
2. Untuk yield: tampilkan `apyBase` dan `apyReward` terpisah — itu pembeda "fee nyata" vs "emisi token".
3. Untuk stablecoin: tampilkan supply + mekanisme (fiat-backed/crypto-backed/algorithmic), bukan hanya harga.
4. Kalau endpoint gagal atau diblokir: tulis "tidak bisa diverifikasi dari sini" dan sebut di mana user bisa cek sendiri (block explorer, dashboard protokol, governance). Jangan rekonstruksi dari ingatan.
