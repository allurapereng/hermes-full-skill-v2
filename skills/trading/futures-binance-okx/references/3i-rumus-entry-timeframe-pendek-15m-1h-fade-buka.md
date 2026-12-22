# 3i. RUMUS ENTRY TIMEFRAME PENDEK (15M + 1H) — **FADE, BUKAN CHASING**
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 3i. RUMUS ENTRY TIMEFRAME PENDEK (15M + 1H) — **FADE, BUKAN CHASING**

Entry scalping ditentukan TF pendek; TF besar hanya memberi bias. **Kesalahan kelas yang paling mahal: menunggu
konfirmasi "sudah berbalik" (cross turun dari puncak untuk short) — itu artinya masuk setelah harga bergerak, dan
operator menyebutnya "membeli koin yang sudah berjalan". Yang benar: masuk saat harga sedang STRETCH melawan arah.**

- **SHORT saat rally**: `RSI15 ≥ 60` ATAU `Stoch15 ≥ 75` ATAU `BB%B ≥ 0,90` ATAU dorongan `≥ +1,2 ATR` (8 candle 15M).
- **LONG saat dump**: `RSI15 ≤ 40` ATAU `Stoch15 ≤ 25` ATAU `BB%B ≤ 0,10` ATAU dorongan `≤ −1,2 ATR`.
- **Filter 1H**: SuperTrend 1H searah tetap dipakai sebagai *filter kualitas* (bukan pemicu). Saat filter ini dilepas
  seluruhnya di uji lapangan, hasilnya **WR 20% (1 menang : 4 kalah), equity −19,3% dalam ~10 menit**.
- **Arah tetap dari BTC** (0,6×4H + 0,4×1D); 15M/1H menentukan *kapan* masuk, bukan *ke mana*.
- **Ambang stretch adaptif**: dibaca dari berkas ilmu (`adaptasi.stretch_min_atr`, default 1,2 ATR; naik bila bucket
  dorongan lemah kalah). Jadi rumus entry berubah karena hasil trade, bukan konstanta di kode.
- **Guard RSI 4H jangan dipakai sebagai syarat arah setelah FADE**: RSI 4H rendah justru kondisi normal untuk short
  saat rally kecil. Cukup tolak ekstrem (mis. RSI 4H < 18) — guard utama ada di stretch 15M + skor koin + blocklist.

Bug wajib dicurigai saat sinyal 15M tidak pernah muncul: **StochRSI yang menghitung %K dan %D dengan periode sama**
menghasilkan dua angka identik (52,3/52,3) sehingga cross mustahil. Pola benar: `%K = SMA3(raw stochastic)` lalu
`%D = SMA3(%K)`; verifikasi satu kasus dan pastikan dua angkanya berbeda sebelum menyimpulkan "pasar tidak ada sinyal".

Rumus, contoh angka, jebakan fade di tren kuat: `references/entry-fade-mean-reversion.md`.

**Gerbang bentuk candle/EMA di atas pemicu 15M:** trigger stretch boleh `ok` sementara arah justru berlawanan — hal itu
tidak cukup untuk entry. Untuk SHORT, wajib tambahan pola penolakan: EMA60 **melengkung turun** (`slope ≤ −0,05` **dan**
`accel ≤ 0`, yaitu kemiringan makin tajam, bukan menekuk naik), candle **bearish** dengan `close ≤ 40%` range, dan wick
atas `≥1,5×` body, dengan close **di bawah** EMA60. Candle bullish (close ≥60% range) dilarang di-short walau skor tinggi —
itu pantulan. Aturan lengkap + penapis 225 koin ada di skill `fade-scalp-v5` (berkas `pola-ema60-short.md` di skill itu).

Skala screener: **analisa semua koin likuid** (volume 24 jam ≥ $5 juta → ±128 dari 528 swap USDT), bukan 30 teratas.
Biaya: 2 candle/koin + trigger 15M/1H untuk 60 kandidat teratas ≈ **66 detik** dengan `time.sleep(0.12)` per request
dan 4 worker (di bawah batas OKX ~10 req/s). Jalankan scan di **thread terpisah** di dalam loop live (20 detik) supaya
harga real-time dan analisa TF tidak ikut tertahan.

Skala posisi (permintaan operator: sampai 5 posisi bersamaan): `max_open=5`, `margin=$60`, lev 20× → notional $1.200,
TP 0,5R = 0,625% harga = **12,5% margin** ($7,5 bruto · ±$6,3 net), SL 25% margin ($15). Risiko gabungan 5 posisi =
$75 = **15% equity** — sebutkan angka ini ke operator; posisi berkorelasi tinggi bisa kena SL serentak.

