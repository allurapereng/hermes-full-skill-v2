---
name: btc-directional-analysis
description: "Analisa arah BTC: skor enam lapis dan invalidasi."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, btc, bitcoin, multi-timeframe, skor, analisa]
triggers: ["analisa BTC", "arah bitcoin", "bias BTC", "skor BTC harian"]
dependencies: [python3, okx-api, yahoo-finance, state-json]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal]
---

# BTC Directional Analysis (Hermes-BTC)

Mesin resmi operator. Bobot, peta komposit, dan rumus keyakinan di bawah adalah SATU-SATUNYA versi sah — jangan
pakai bobot karangan sendiri walau terasa lebih masuk akal.

## When to Use
- "analisa BTC", "arah bitcoin", "bias BTC", "BTC sekarang", atau jadwal harian/jam.
- Butuh skor arah terkuantifikasi + rencana eksekusi (level, invalidasi, keyakinan).
- Panel `/trade` atau laporan berkala perlu disegarkan; koin lain lewat pola `/koin`.
- Menyegarkan panel BTC (`/trade`) atau laporan berkala.

Bukan untuk: probabilitas kontrak binary 15 menit (`btc-15m-settlement-radar` — horizon menit,
Deribit, kalibrasi Brier), rencana entry futures per trade (`futures-trading-playbook`), atau
eksekusi bot FADE (`fade-scalp-v5`).

## Mesin: enam lapis (bobot resmi)

| # | Lapisan | Bobot | Dinilai |
|---|---|---|---|
| 1 | Makro & Likuiditas | 15 | DXY, yield 10Y/riil, likuiditas global, NASDAQ, risk regime |
| 2 | On-chain & Supply | 15 | exchange netflow, LTH supply, SOPR, MVRV, stablecoin supply, ETF flow |
| 3 | Derivatif & Posisi | 20 | funding, OI, long/short, basis, liq heatmap, max pain |
| 4 | Struktur Harga | 25 | 1W/1D/4H: HH-HL vs LH-LL, BOS/CHoCH, posisi range |
| 5 | Momentum & Volume | 15 | RSI/MACD divergence, CVD, volume profile, kekuatan relatif |
| 6 | Timing & Level | 10 | siklus halving, musiman, zona Fibo premium/discount, likuiditas terdekat |

```
KOMPOSIT = Σ(skor_lapis × bobot) / 2      → −100..+100     (skor tiap lapis −2..+2)
```

Peta: **+60..+100** SANGAT BULLISH · **+30..+59** BULLISH · **+10..+29** CENDERUNG NAIK · **−9..+9** NETRAL/RANGE ·
**−10..−29** CENDERUNG TURUN · **−30..−59** BEARISH · **−60..−100** SANGAT BEARISH.

Keyakinan: `40 + (|komposit| × 0,45)`, **maks 90%**, **−10** bila 3 argumen kontra kuat, **−10** bila data > 24 jam. Jangan pernah 100%.

## Prosedur (urut)
1. Kumpulkan data tiap lapis; catat TF + stempel waktu tiap angka.
2. Skor tiap lapis **independen** dengan bukti satu baris. Lapis tanpa data = **0** + tulis "data tidak tersedia",
   lalu potong keyakinan 10 poin — jangan isi dengan tebakan.
3. Struktur vs derivatif berlawanan → bobot derivatif dipotong 30%.
4. Jumlahkan komposit → label dari peta.
5. Tulis **3 argumen kontra**; turunkan keyakinan bila kuat.
6. Skenario base 50–60% + bull + bear, probabilitas **berjumlah 100%**.
7. Level: zona beli, zona jual, invalidasi struktural, target, trigger pemecah range.
8. Risiko: size dari risiko 1% modal, RR ≥ 1:2, liq price, partial 40% @1R / 30% @2R / sisanya trailing.

## Horizon: jangan tertukar mesin

| Mesin | Horizon | Keluaran | Sumber utama |
|---|---|---|---|
| `btc-directional-analysis` | harian–mingguan, 6 lapis | komposit −100..+100, keyakinan ≤90% | OKX OHLC + Yahoo makro |
| `btc-15m-settlement-radar` | menit (slot 15 mnt/jam) | probabilitas settle, NO-EDGE, Brier | Deribit + indeks + `hitung.py` |
| `fade-scalp-v5` | menit, futures | entry/SL/TP bot | `auto_uji.py`, panel `/trade` |

Sebut horizon di baris pertama jawaban. Skor harian tidak boleh dipakai sebagai alasan entry kontrak
15 menit; angka keyakinan 90% bukan probabilitas menang kontrak binary.

## Pitfall yang sudah menggigit
- **Hitung RR dari HARGA ENTRY ACUAN (titik tengah zona), bukan dari tepi zona.** SL duduk di tepi jauh
  (mis. EMA200) sementara zona punya lebar; mengukur dari tepi membuat risiko menyusut dan RR menggelembung
  3–8× (pernah keluar 1:11 / 1:20 / 1:24 — angka yang tidak bisa dieksekusi). Cek: `risk = |SL − entry_ref|`,
  `RR = |TP − entry_ref| / risk`, dan pastikan `entry_ref` benar-benar bisa diisi.
- **Zona entry tidak boleh selebar jarak SL.** Kalau lebar zona ≈ jarak SL, itu bukan rencana — persempit ke satu
  level (Fibo/EMA/order block) sebelum menulis angka.
- **Jangan chase harga yang sudah oversold/overbought** hanya karena komposit bearish/bullish; tulis status `TUNGGU`
  + level retest. Membedakan rencana dari FOMO.
- Komposit netral → keluarkan **NETRAL** tanpa memaksa arah.

## Sumber data (terbukti jalan dari VPS ini)
- **OKX publik** (tanpa kunci): `GET /api/v5/market/candles?instId=BTC-USDT&bar=1D|4H|1W&limit=N` ·
  `GET /api/v5/public/funding-rate?instId=BTC-USDT-SWAP` ·
  `GET /api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP`.
- **Yahoo chart** untuk makro: `query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB|^IXIC|^TNX?range=6mo&interval=1d`.
- **Diverifikasi 21 Des 2026 dari VPS ini:** candles BTC 200 (`code:"0"`, `data` 3 bar), funding-rate
  BTC-USDT-SWAP 200 (`fundingRate`, `fundingTime` ms, `maxFundingRate`, `minFundingRate`,
  `interestRate`), open-interest 200 (`instId`, `instType`, `oi`, `oiCcy`). Pakai `bar=1D|4H|1W` dan
  `limit`; `fundingTime` dalam milidetik — konversi sebelum ditampilkan.
- Hitung indikator sendiri (EMA20/50/200, RSI14, MACD 12-26-9, ATR14, swing HH/HL) supaya bisa direproduksi.
- Lapis 2 (netflow/LTH/SOPR/MVRV/ETF) tidak tersedia gratis → skor 0 + catatan jujur di laporan.

## Analisa koin lain (pola `/koin`, bukan hanya BTC)
Mesin multi-TF dibuat parametrik tanpa menduplikasi perhitungan: impor `multi_tf`, lalu **monkey-patch**
`m.candles` dan `m.funding` agar memakai `instId` koin yang diminta, dan panggil `m.analyze(candles(bar, 400), tf, fund)`
per TF. Susun `timeframes` + `confluence` dengan logika yang sama, tulis ke `koin_tf.json` terpisah dari `trade_tf.json`
(BTC) supaya panel BTC tidak terganggu.
- PM2 loop 30 dtk; koin aktif dibaca dari file target (`koin_target.txt`) sehingga halaman bisa berganti koin lewat
  `POST /koin/set` tanpa restart proses.
- Rute panel: `GET /koin` (HTML), `GET /koin/data` (JSON), `POST /koin/set {koin}` (tulis file target). Halaman
  memakai struktur kartu 6 TF yang sama dengan `#tfcard` + auto-refresh 10 dtk.
- Verifikasi wajib: buka halaman, cek `errs` konsol = 0, lalu uji ganti koin (POST → tunggu satu siklus → nama koin
  di header berubah) sebelum menyatakan panel selesai.

## Format jawaban operator
Kesimpulan dulu (label + komposit + keyakinan) → tabel 6 lapis (skor/bobot/kontribusi/bukti) → level kunci →
rencana (entry/SL/TP/RR/size) → skenario % → 3 kontra-argumen → "yang membuat analisa ini salah" → catatan data.
Bahasa Indonesia, angka dengan bukti, tanpa "mungkin/sepertinya", tanpa basa-basi pembuka.

## Indeks berkas pendukung

- `references/01-mesin-skor.md` — 01 — Mesin skor: rubrik detail & contoh
- `references/02-sumber-data.md` — 02 — Sumber data & cara cek
- `references/03-penjaga-bias.md` — 03 — Penjaga bias (wajib sebelum keluarkan kesimpulan)
- `references/04-mode-gagal-kadens.md` — 04 — Mode gagal, kadens, dan alarm panggil ulang
- `references/05-pemasangan-manifest.md` — 05 — Pemasangan (manifest, cron, output, fallback)
- `templates/laporan-btc.md` — LAPORAN BTC — TEMPLATE

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/multi-timeframe-acuan-entry-skor-terpisah-da.md` — Multi-timeframe (acuan entry) — skor terpisah dari mesin 6 lapis
- `references/panel-otomasi-proyek-root-trade-analisa-bitc.md` — Panel & otomasi (proyek `/root/TRADE/analisa bitcoin/`)
