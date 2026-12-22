## Panel BELIJUAL (`/belijual`, /root/belijual, port 8113)

- Gabungan dua panel: koin `status=NAIK` dari `/analisa` + koin lolos dari `/dexpaid`
  (digabung per mint; kalau muncul di dua-duanya, `dexpaid` ditandai true).
- Grafik: **candle 30 detik** dibangun dari snapshot `hidup` (bukan API candle pihak ketiga —
  GeckoTerminal dari VPS ini langsung 429). Lebar 30 dtk dipilih supaya RSI14/EMA masih terhitung
  dalam jendela data ±20 menit; dengan candle 1 menit RSI selalu kosong.
- Indikator: EMA (9/21 → 5/13 → 3/8 sesuai jumlah candle), RSI, momentum 6 candle, drawdown
  dari puncak. Label EMA ditampilkan apa adanya supaya tidak menipu.
- Skor → sinyal, lalu **override risiko**: RSI ≥78 & tren naik → `TUNGGU PULLBACK`;
  RSI ≥85 & momentum ≥50% → `JUAL SEBAGIAN`; drawdown ≤ −35% → `CUT LOSS`;
  candle <6 → `TUNGGU (DATA KURANG)`.
- Level: masuk = mcap kini, TP1 +35%, TP2 +70%, SL −20%, trailing setelah TP1.
- **Jebakan nyata:** `round(mcap, 2)` pada koin mcap < 0,01 menghasilkan 0 → `ZeroDivisionError`
  saat hitung momentum. Simpan presisi 6 desimal + guard pembagi nol.

