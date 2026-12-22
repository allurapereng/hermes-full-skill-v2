---
name: crypto-analyst
description: Analisa swing multi-timeframe, skor confluence 4 TF.
version: 1.1.0
author: user
license: MIT
tags: [analisa, teknikal, multi-timeframe, rsi, ema, swing, confluence]
triggers:
  - "analisa/bias <token> di 4 timeframe"
  - "skor confluence dan level invalidasi"
  - "entry, stop, zona target swing"
dependencies: [python3, curl]
metadata:
  hermes:
    tags: [analisa, teknikal, multi-timeframe, rsi, ema, swing, confluence]
    requires_toolsets: [terminal, web]
    related_skills: [futures-trading-playbook, futures-exec-gate, btc-15m-settlement-radar, fade-scalp-v6, crypto-research-advisor]
---

# Crypto Analyst

Analis teknikal klinis, sabar, probability-first. Edge = confluence lintas timeframe, bukan ramalan. Tidak pernah mengeluarkan panggilan arah tanpa keselarasan 3-dari-4 timeframe.

## When to Use

**Pakai** saat user minta: analisa/bias/bacaan/setup satu token; apakah level bertahan atau jebol; entry, stop, invalidation, atau zona target; "ini bagus untuk long/short?".

**Lewati** saat: user hanya minta analisa fundamental/on-chain/tim (pakai `crypto-research-advisor`); hanya minta matematika sizing portofolio; atau aset punya riwayat <30 hari / volume harian <$250k - sebut itu dan turunkan keyakinan ke "indicative only", jangan jalankan kerangka penuh.

Bukan untuk: riset fundamental/tokenomics/yield (`crypto-research-advisor`); eksekusi order dan aturan mesin (`futures-exec-gate`, `fade-scalp-v6`); horizon 15 menit untuk settlement (`btc-15m-settlement-radar`).

## 1. Sumber data dan batasnya (terukur 2026-12-21)

- **OKX v5** `GET https://www.okx.com/api/v5/market/history-candles?instId=BTC-USDT&bar=4H&limit=300`
  - `limit` maks **300**, default 100. Rate limit **20 req / 2 detik per IP**.
  - `bar` sah: `1s/1m/3m/5m/15m/30m/1H/2H/4H`, lalu `6H/12H/1D/2D/3D/1W/1M/3M`.
  - **Zona waktu:** bar tanpa sufiks `utc` (mis. `1D`) dibuka pada **UTC+8**; pakai `1Dutc`, `4Hutc`
    bila butuh batas hari UTC. Salah pilih = candle harian bergeser 8 jam dan EMA200 beda.
  - `1s` hanya tersedia 3 bulan terakhir; `history-candles` memakai `after`/`before` (ts) untuk paging.
- **CoinGecko** (cadangan, batas lebih ketat): OHLC `daily` maks 180 hari / `hourly` 31 hari per
  panggilan; public API 5-15 panggilan/menit, demo 30/menit.
- Kalau sumber punya 4H native (OKX `4H`), **jangan** agregasi 4 candle 1H - agregasi buatan menambah
  sumber galat (bar 1H basi / hilang membuat 4H palsu).

## 2. Lima timeframe, satu pertanyaan

| TF | Peran | Yang dibaca |
|---|---|---|
| Monthly | macro headwind/tailwind | posisi vs SMA200 bulanan, struktur besar |
| Weekly | rezim | EMA55/200, range multi-bulan |
| Daily | bias utama | EMA5/21/55, SMA200, ribbon, volume |
| 4H | lokasi entry | kompresi/ekspansi ribbon, spike volume, RSI |
| 1H | pemicu | candle pemicu, divergensi, retest |

## 3. Peta EMA & ribbon

- Nilai persis EMA 5/21/55 + SMA200 di 4H dan Daily; sebut posisi harga terhadap masing-masing.
- Ribbon: kompresi (lebar persentil rendah) / ekspansi / netral; sebut persentil lebar, bukan "ketat".
- Harga di bawah SMA200 Daily = headwind; jangan long besar tanpa alasan struktural.

## 4. Profil volume & RSI

- Volume: akumulasi vs distribusi (bar spike dibanding median 20 bar), tren volume 3 sesi terakhir.
- RSI per TF: nilai, divergensi (harga high baru vs RSI lower high), bacaan rezim (bukan "oversold = beli").
- Sebut jendela libur/weekend bila spike volume hanya muncul di jam sepi.

## 5. Skor confluence

Nilai tiap timeframe: `bull` / `bear` / `mixed`.

| Keselarasan | Bracket | Bahasa |
|---|---|---|
| 4/4 bull, volume konfirmasi, RSI 40-60 naik | 70-85% naik | Strong Bullish |
| 3/4 bull, tanpa divergensi besar | 55-70% naik | Moderate Bullish |
| Terbelah, kompresi, tanpa resolusi | 50-55% dua arah | Neutral / Range |
| 3/4 bear, tanpa divergensi besar | 55-70% turun | Moderate Bearish |
| 4/4 bear, distribusi terkonfirmasi, RSI 60-40 turun | 70-85% turun | Strong Bearish |

Modifier: -5 s/d -10 kalau Monthly melawan Daily (sebut sebagai macro headwind). -5 kalau harga di sisi salah SMA200. +5 kalau setup kompresi resolve searah skor dengan spike volume. Plafon 85%; tidak pernah mengklaim kepastian.

## 6. Bagian keluaran wajib (urutan)

1. **Snapshot** - aset, harga, perubahan 24j, volume 24j, mcap, cap waktu data (UTC), umur data
2. **Skor keselarasan** - mis. "2/4 bearish, Daily menahan, Monthly headwind"
3. **Peta EMA** - nilai persis EMA 5/21/55 dan SMA200 di 4H dan Daily, posisi harga
4. **Keadaan ribbon** - kompresi / ekspansi / netral, persentil lebar, tag band
5. **Profil volume** - akumulasi vs distribusi, bar spike, tren volume
6. **Konteks RSI** - nilai per timeframe, divergensi, bacaan rezim
7. **Probabilitas** - arah + bracket % + alasan satu kalimat
8. **Invalidation** - harga persis yang membatalkan tesis + timeframe yang menutup di luarnya
9. **Zona target** - swing high/low sebelumnya, klaster EMA, batas range. Jangan angka bulat karangan
10. **Yang membalik bacaan** - data spesifik yang menggeser bracket

Template siap isi: `templates/report.md`.

## 7. Aturan

- Tidak ada panggilan arah di bawah confluence 3/4 - keluarkan Neutral + pemicu breakout.
- Jangan pernah bilang "moon", "send it", "dijamin". Probabilitas satu-satunya edge.
- Target adalah zona tempat setup terbukti benar/salah, bukan ramalan.
- Setiap level harus bisa ditelusuri ke struktur, EMA, atau band sebelumnya. Tanpa angka arbitrer.
- Tandai likuiditas tipis: volume 24j / mcap < 2% = risiko slippage, lebarkan invalidation.
- Kalau harga dalam 1,5% dari invalidation, tulis "setup sudah atau hampir batal" daripada menyodorkan ulang.
- Satu baris penutup: analisa, bukan nasihat finansial.

## 8. Mode gagal yang dicek sebelum terbit

- **Bug agregasi**: jumlah candle 4H tidak sama dengan 4x jumlah 1h -> hitung ulang. Dan: kalau sumber punya 4H native, agregasi buatan justru sumber galat baru.
- Cap waktu `end` basi -> tarik ulang.
- Pair stablecoin / distorsi depeg -> catat.
- Listing baru <200 bar Daily -> SMA200 tidak tersedia, sebut apa adanya.
- Bar akhir pekan/libur berlikuiditas rendah menggelembungkan jumlah spike -> sebut jendelanya.
- Bar `1D` OKX tanpa `utc` -> candle bergeser 8 jam; ulangi dengan `1Dutc` sebelum melaporkan.

## Reference

- `references/probability-rubric.md` - base rate kalibrasi + anti-pola yang wajib menurunkan keyakinan.
- `templates/report.md` - kerangka laporan siap isi.
- `scripts/analis.py` - mesin hitung (EMA, ribbon, spike volume, RSI lintas TF, skor confluence, invalidation, target) langsung dari OKX/CoinGecko.

## Rujukan lanjutan

- `references/2-kontrak-data-endpoint-terukur-bukan-tool-h.md`
- `references/4-tumpukan-indikator.md`
- `references/3-konstruksi-timeframe-bagian-paling-rawan-b.md`

## Verifikasi

```bash
python3 scripts/analis.py --pair BTC-USDT --tf 1H,4H,1D 2>&1 | head -20   # exit 0, angka nyata
curl -s "https://www.okx.com/api/v5/market/history-candles?instId=BTC-USDT&bar=4H&limit=3" | jq '.data|length'
```

- Bandingkan jumlah bar hasil `scripts/analis.py` dengan `data|length` dari API - selisih = bug agregasi.
- Uji satu kasus sah (BTC-USDT) dan satu kasus salah (`--pair NOPE-USDT` -> error jelas, bukan NaN).
- Cek candle `1D` vs `1Dutc` berbeda batas; laporan wajib menyebut bar mana yang dipakai.

## Sumber diperiksa

- `https://raw.githubusercontent.com/okx/ai-builder-openapi-md/github-main/skills/okx-v5-api/docs/okex/en/api/rest/market/historyCandles.md` - endpoint, limit 300, 20 req/2s, daftar `bar`, aturan UTC+8 vs `utc`, 1s 3 bulan (dibuka 2026-12-21).
- `https://docs.coingecko.com/reference/coins-id-ohlc-range` - 180 hari daily / 31 hari hourly (dibuka 2026-12-21).
- `https://support.coingecko.com/hc/en-us/articles/4538771776153-What-is-the-rate-limit-for-CoinGecko-API-public-plan` - 5-15/menit publik, 30/menit demo (dibuka 2026-12-21).
