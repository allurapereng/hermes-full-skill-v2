# Pola EMA60 (patokan wajib operator — jangan dilanggar)

## Pola EMA60 (patokan wajib operator — jangan dilanggar)
Arah ditentukan **bentuk kurva**, bukan skor gabungan. Dua besaran per koin 15M:
`slope = (EMA60[-1] − EMA60[-4]) / ATR` dan `accel = slope − ((EMA60[-4] − EMA60[-7]) / ATR)`.

1. **SHORT hanya bila kurva MELENGKUNG TURUN**: `slope ≤ −0,05` **DAN** `accel ≤ 0`. Slope negatif dengan accel positif berarti EMA masih turun tetapi **menekuk naik** — itu kesalahan fatal (pernah terjadi: slope −0,33/−0,11 dengan accel +0,10/+0,19 tetap di-short). Slope saja tidak pernah cukup.
2. **LONG hanya bila kurva melengkung naik** (`slope ≥ +0,05`, accel ≥ 0) **dan candle masih di bawah atau menempel EMA60** (pullback) — bukan mengejar harga yang sudah jauh di atas EMA.
3. **Larangan silang dua arah**: kurva turun → LONG dilarang (skor `−99`); kurva naik → SHORT dilarang (skor `−99`). Menegakkan satu arah saja tidak cukup — kasus DASH adalah short tepat saat EMA melengkung naik.
4. **Candle bullish dilarang di-short.** Close di ≥60% range = pantulan, bukan penolakan, walau EMA turun dan skor gabungan tinggi. SHORT sah butuh candle bearish dengan `close ≤ 40%` range.
5. **Skor pola SHORT 0–100**: slope turun +30 (≤−0,10) / +15 (≤−0,05) · close di bawah EMA60 +20 · candle bearish +15 · wick atas ≥2× body +20 (≥1,5× +12) · close ≤40% range +10 · wick menyentuh EMA60 (jarak ≤0,60%) +5. **`sah` hanya bila kelima syarat keras terpenuhi sekaligus**: slope turun, accel ≤0, close di bawah EMA60, wick ≥1,5× body, candle bearish.
6. Kemiringan diukur dalam **satuan ATR**, bukan persen, supaya sebanding antar koin.
7. Implementasi: `futures_scan.py::ema_sinyal()` (arah) dan `futures_scan.py::pola_short_ema()` (`{skor, sah, slope, accel, wick, melengkung_turun}`); `auto_uji.kandidat()` menolak SHORT bila `pola_short.sah` False.
8. **Kosong itu hasil yang benar.** Dengan lima syarat keras, sapuan 225 koin sering menghasilkan 0–3 kandidat, dan kandidat yang lolos beberapa detik lalu bisa berubah bullish saat diverifikasi. Verifikasi 3× (OHLC + syarat) sebelum entry; kalau gugur, jangan entry dan **jangan longgarkan syarat** demi terlihat aktif.
9. Untuk tetap menembak tanpa melanggar: jalankan pemantau `pemantau_pola.py` (PM2 `pola-watch`, siklus 60 dtk, 225 koin) yang entry sendiri begitu ada pola `sah` dengan skor ≥80 — resep di `references/pola-ema60-short.md`.

