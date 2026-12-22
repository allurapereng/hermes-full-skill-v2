# Trend + RSI pullback — hasil backtest (45 hari, 153 koin, fee 0,05%/sisi)

Mesin: `/root/TRADE/uji/trend_rsi.py` (backtest + sinyal), pembuka `buka_tren.py`
(PM2 `buka-tren`), angka mentah `trsi_bt.json`, laporan `LAPORAN-ATURAN-TREN-RSI.md`.

Berkas ini adalah tempat SEMUA hasil backtest aturan TREND+RSI. Menjalankan ulang backtest di tanggal lain
TIDAK membuat berkas baru — tambahkan baris ke tabel dan catat parameter yang berubah (lihat bagian terakhir).

## Angka inti (run 2026-12-01)

| varian | n | WR | EV/trade | PF | portofolio net | DD |
|---|---|---|---|---|---|---|
| lokasi range 200c (aturan lama) | 43.670 | 38,8% | −$0,80 | 0,79 | −$2.805,92 | >100% |
| literal TP 0,6–0,8×ATR / SL 1,2×ATR | 6.631 | 60,0% | −$0,72 | 0,68 | −$1.779,15 | >100% |
| literal tanpa RSI (tren saja) | 103.315 | 61,9% | −$0,53 | 0,76 | −$923,00 | >100% |
| literal RSI15 + tren 15M (gerbang saling meniadakan) | 6 | — | — | — | — | — |
| DIPAKAI: tren 1H+4H · RSI15 ≤35/≥65 · dekat EMA50 15M ≤1,2×ATR15 · TP 3×ATR1H · SL 1×ATR1H · lev≤10 | 107 | 43,9% | +$2,94 | 2,01 | +$195,61 | 13,7% |

## Empat hukum yang dipaku

1. **Geometri TP tipis butuh WR mustahil.** Impas WR = SL/(TP+SL). TP 0,7×ATR + SL 1,2×ATR → 63,2%
   sebelum fee; fee 0,1% notional pada ATR15 0,6% (= 0,17 ATR) menaikkannya ke 71,9%. WR terukur 60%.
   Sebelum memilih TP, hitung impas WR + fee lebih dulu; jangan pilih geometri karena terasa aman.
2. **Rasio TP/SL harus >1 bila edge <70% WR.** Ganti TP tipis → TP 2–4×ATR pada TF lebih besar
   (ATR 1H), dan biarkan time-stop (8 jam) yang menutup sisa.
3. **Gerbang tren 15M membunuh pullback 15M.** Kalau RSI yang dipakai TF 15M, tren jangan dikunci di 15M
   (harga di atas EMA50 15M hampir tak pernah punya RSI15 ≤35 → 6 sinyal/45 hari). Pakai tren 1H+4H.
4. **Pullback harus MENDARAT di support, bukan jatuh bebas.** Syarat `|harga − EMA50 15M| ≤ 1,2×ATR15`
   menaikkan EV dari +$1,65 (tren+RSI saja) ke +$3,99, dan menahan n=157→107 (membuang yang jauh = noise).

## Dua gerbang wajib sebelum menyebut "EV positif"

- **Jackknife koin**: buang 5 koin penyumbang laba terbesar lalu hitung EV + t. Kasus ini: EV penuh +$2,94
  (t 2,44) tapi setelah jackknife +$0,52 (t 0,63) → **edge belum terbukti**. Jangan naikkan ke uang nyata.
- **Split waktu**: paruh1 vs paruh2 harus sama-sama positif (di sini +$2,28 / +$3,58). Banyak varian yang
  lolos total-tapi-gagal-paruh2 (mis. tren4 atr4h: paruh2 −$0,05).

## Jebakan teknis sumber data (VPS ini)

- OKX `market/candles` maks 300 bar; `history-candles` 100/permintaan → 60 hari 5M = 58 permintaan/koin (tak layak).
- Bitget `/candles` 1000 bar tapi hanya ~31 hari ke belakang (endTime lebih tua = kosong).
- MEXC `contract/kline` 2.000 bar/jendela & riwayat panjang → dipakai untuk 98 koin; Bitget menutup 56 koin sisanya
  (mereka otomatis gugur di varian ber-EMA200 4H karena butuh 33 hari data).
- Leverage per koin: `GET /api/v5/public/instruments?INSTTYPE=SWAP` → field `lever`; pakai `min(kap, lever)`.
  Kap 10 dipilih karena hanya itu yang memenuhi gerbang DD ≤15% (20× → DD 18,5%).
- `{val}` di f-string style printf Python ≠ format JS toFixed — bandingkan sebagai angka, bukan teks.

## Cara menambah hasil (tanpa membuat berkas baru)

1. Jalankan `python3 /root/TRADE/uji/trend_rsi.py bt <varian>` → simpan JSON-nya dengan nama varian di dalam berkas.
2. Tambahkan **satu baris** ke tabel di atas dengan kolom tanggal run + parameter yang berubah.
3. Kalau sebuah klaim lama gugur, hapus/koreksi baris itu di sini dan di tabel "klaim yang SUDAH gugur" pada SKILL.md —
   jangan menumpuk baris kedua yang bertentangan.
