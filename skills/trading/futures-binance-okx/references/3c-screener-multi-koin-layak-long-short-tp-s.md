# 3c. SCREENER MULTI-KOIN (layak LONG / SHORT + TP/SL)

## 3c. SCREENER MULTI-KOIN (layak LONG / SHORT + TP/SL)
Data publik, tanpa kunci: `instType=SWAP` → saring `state=live` + settle USDT → volume 24 jam USD =
`volCcy24h x last` (**bukan** `volCcy24h` mentah) → 30 koin teratas (≥ $15 juta) → candle 4H (200) + 1D (120) + funding.

| Komponen | Bobot |
|---|---|
| Struktur 4H (HH/HL vs LH/LL + BOS) | 30 |
| Struktur 1D | 25 |
| EMA20/50/200 4H | 20 |
| Momentum (RSI + MACD hist + volume relatif) | 15 |
| Posisi range 4H | 10 |

`komposit = Σ(skor x bobot)/2` · masuk rekomendasi bila **|komposit| ≥ 20** · grade **A** ≥ 40, **B** 20–39 ·
SL = swing terakhir ± 0,5·ATR(4H) · **TP1 = 2R, TP2 = 3R** (jangan 1,5R — di bawah gerbang `min_rr`).

Pitfall screener:
- **Jangan potong sufiks simbol dengan slice.** `instId[:-9]` pada `BTC-USDT-SWAP` menghasilkan `BTC-USDT`, lalu
  instrumen dibentuk `BTC-USDT-USDT-SWAP` → semua klines gagal → laporan "0 long, 0 short" yang palsu. Pakai
  `instId.replace("-USDT-SWAP", "")`.
- Screener berat (60–90 request) → jalankan tiap 300 detik, bukan tiap siklus harga 20 detik.
- Bedakan "tidak ada edge" dari "gagal parsing": cetak `scanned` vs `eligible`.
- Output wajib memuat `struct_4h`, `struct_1d`, `funding_pct`, `vol_usd_24h` supaya rekomendasi bisa ditinjau ulang.
- **Tabel rekomendasi wajib memakai guard yang SAMA dengan engine**: baca berkas ilmu yang sama (`min_skor`, `blocklist`),
  terapkan RSI/Stoch/VWAP, lalu tampilkan kolom `LULUS`/`TOLAK` + alasan singkat per koin, filter "Lulus Guard", dan
  catatan asal aturan (`ilmu v… · N trade nyata · min_skor …`). Ambang berbeda antara tabel dan engine = dua sumber
  kebenaran: operator melihat koin "layak" yang tidak pernah dieksekusi bot, lalu menyimpulkan botnya rusak.
- **0 kandidat adalah hasil sah** dan harus dinyatakan apa adanya: "tidak ada yang lulus guard — sistem sengaja tidak
  entry". Jangan mengisi tabel dengan koin yang sudah ditolak guard hanya agar tampak ada rekomendasi.

