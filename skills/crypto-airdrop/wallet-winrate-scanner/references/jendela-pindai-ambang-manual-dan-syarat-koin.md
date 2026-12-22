# Jendela pindai, ambang manual, dan syarat koin SEUMUR HIDUP (aturan terbaru)

## Jendela pindai, ambang manual, dan syarat koin SEUMUR HIDUP (aturan terbaru)
- Jendela: 10/30/60/120/180/**240** menit (2/3/4 jam). Klaim server `max(1,min(240,…))`
  di `POST /wallet/api/pindai` **dan** di `GET /wallet/api/data`.
- Ambang winrate dan `min koin` **diisi manual** dari panel (input `#ambang`, `#minKoin`);
  keduanya ikut di body POST. Jangan menanam ambang di kode selain sebagai nilai awal.
- **Winrate = dari trade DI DALAM jendela.** **Jumlah koin = SEUMUR HIDUP, tanpa batas
  waktu** (aturan bos ku: "tidak ada batasan waktu, yang penting pernah beli di atas 10
  koin"). Diimplementasi dengan jejak permanen `data/koin_dompet.json`
  (`app/jejak.py`: `gabung(trade)` tiap putaran → `{dompet: jumlah koin}`), lalu
  `w['koin_all']` dipakai `ambil_bintang()`; `w['koin']` tetap = koin di jendela.
  Tanpa jejak ini, syarat 10 koin mustahil dipenuhi pada jendela 10 menit.
- **Cakupan Solana wajib lewat PROGRAM, bukan hanya mint dari DB.**
  `getSignaturesForAddress` pada program pump.fun (`6EF8rrect…`) dan pump-swap
  (`pAMMBay6…`) → transaksi dibaca borongan → `_deltas(tx)` mengembalikan SEMUA mint
  yang berubah untuk PEMBAYAR transaksi (bukan satu mint). Hasil terukur pada jendela
  4 jam: 69 dompet Solana vs 320 Robinhood, PnL Solana nyata ($201, $150). Sebelum ini
  Solana hampir selalu 0 dompet karena hanya mengandalkan mint di basis data.
- Biaya waktu: jendela 4 jam ≈ 2–3 menit (Robinhood dipotong per 20 ribu blok +
  pindai program 900 tx). Jendela pendek ≈ 30–60 detik.

