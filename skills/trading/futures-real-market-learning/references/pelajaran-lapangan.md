
## 2026-11-13T17:59:12Z — v1

## 2026-11-13T18:25:31Z — v1

## 2026-11-13T19:04:00Z — v1

## 2026-11-13T19:10:36Z — v1

## 2026-11-13T19:17:53Z — v1
- [analisa] Jangan SHORT saat RSI < 35: 3 dari 3 entry short kita punya RSI 24-38 dan 2 di antaranya rugi (UNI -1,08R, WLD -0,89R berjalan). Short di lantai jenuh jual = jual di dasar rebound.

## 2026-11-13T19:17:53Z — v1
- [analisa] Jangan SHORT saat RSI < 35: 3 dari 3 entry short kita punya RSI 24-38 dan 2 di antaranya rugi (UNI -1,08R, WLD -0,89R berjalan). Short di lantai jenuh jual = jual di dasar rebound.
- [analisa] Wajib searah VWAP24: WLD & PUMP di-short saat harga DI ATAS VWAP (aliran intraday naik) → keduanya minus (-0,89R dan -0,43R). Short hanya bila harga < VWAP24, long hanya bila > VWAP24.

## 2026-11-13T19:17:53Z — v1
- [analisa] Jangan SHORT saat RSI < 35: 3 dari 3 entry short kita punya RSI 24-38 dan 2 di antaranya rugi (UNI -1,08R, WLD -0,89R berjalan). Short di lantai jenuh jual = jual di dasar rebound.
- [analisa] Wajib searah VWAP24: WLD & PUMP di-short saat harga DI ATAS VWAP (aliran intraday naik) → keduanya minus (-0,89R dan -0,43R). Short hanya bila harga < VWAP24, long hanya bila > VWAP24.
- [analisa] Ambang skor koin untuk scalping harus ≥45, bukan 25: NEAR (skor -40) dan PUMP (-27,5) masuk tanpa momentum kuat → NEAR -0,93R, PUMP -0,43R berjalan.

## 2026-11-13T19:17:53Z — v1
- [analisa] Jangan SHORT saat RSI < 35: 3 dari 3 entry short kita punya RSI 24-38 dan 2 di antaranya rugi (UNI -1,08R, WLD -0,89R berjalan). Short di lantai jenuh jual = jual di dasar rebound.
- [analisa] Wajib searah VWAP24: WLD & PUMP di-short saat harga DI ATAS VWAP (aliran intraday naik) → keduanya minus (-0,89R dan -0,43R). Short hanya bila harga < VWAP24, long hanya bila > VWAP24.
- [analisa] Ambang skor koin untuk scalping harus ≥45, bukan 25: NEAR (skor -40) dan PUMP (-27,5) masuk tanpa momentum kuat → NEAR -0,93R, PUMP -0,43R berjalan.
- [analisa] Time-stop 45 menit terlalu lama untuk scalping: NEAR dipotong -0,93R setelah 45 menit tanpa pernah hijau. Turunkan: hijau keluar ≤20 menit, flat/minus ≤30 menit.

## 2026-11-13T19:34:09Z — v1
- [analisa] Ambang skor koin untuk scalping harus ≥45, bukan 25: NEAR (skor -40) dan PUMP (-27,5) masuk tanpa momentum kuat → NEAR -0,93R, PUMP -0,43R berjalan.
- [analisa] Time-stop 45 menit terlalu lama untuk scalping: NEAR dipotong -0,93R setelah 45 menit tanpa pernah hijau. Turunkan: hijau keluar ≤20 menit, flat/minus ≤30 menit.
- [adaptasi] min_skor dinaikkan 25 → 45 untuk scalping (bukti: NEAR -40 & PUMP -27,5 = entry tanpa momentum)
- [adaptasi] min_skor diturunkan 45 → 30 (perintah operator: lebih sering entry; tetap di atas ambang noise)
- [hindari] ATR ATR 2-4%: 3 trade, menang 0 (0.0%), avg -0.93R → hindari / perkecil
- [hindari] ARAH short: 4 trade, menang 1 (25.0%), avg -0.69R → hindari / perkecil

## 2026-11-13T19:41:44Z — v1
- [analisa] Time-stop 45 menit terlalu lama untuk scalping: NEAR dipotong -0,93R setelah 45 menit tanpa pernah hijau. Turunkan: hijau keluar ≤20 menit, flat/minus ≤30 menit.
- [adaptasi] min_skor dinaikkan 25 → 45 untuk scalping (bukti: NEAR -40 & PUMP -27,5 = entry tanpa momentum)
- [adaptasi] min_skor diturunkan 45 → 30 (perintah operator: lebih sering entry; tetap di atas ambang noise)
- [hindari] ATR ATR 2-4%: 4 trade, menang 0 (0.0%), avg -0.97R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] ARAH short: 5 trade, menang 1 (20.0%), avg -0.77R → hindari / perkecil

## 2026-11-13T19:42:11Z — v1
- [adaptasi] min_skor dinaikkan 25 → 45 untuk scalping (bukti: NEAR -40 & PUMP -27,5 = entry tanpa momentum)
- [adaptasi] min_skor diturunkan 45 → 30 (perintah operator: lebih sering entry; tetap di atas ambang noise)
- [hindari] ATR ATR 2-4%: 4 trade, menang 0 (0.0%), avg -0.97R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] ARAH short: 5 trade, menang 1 (20.0%), avg -0.77R → hindari / perkecil
- [hindari] Melonggarkan guard terbukti merusak: setelah RSI 28/Stoch 15/VWAP opsional + trigger tanpa filter 1H, WR jatuh ke 20% (5 trade) dan equity -19% dalam ~10 menit. Aturan: 1H SuperTrend SEAARAH wajib, margin diturunkan ke $50.

## 2026-11-13T20:04:41Z — v1
- [hindari] Melonggarkan guard terbukti merusak: setelah RSI 28/Stoch 15/VWAP opsional + trigger tanpa filter 1H, WR jatuh ke 20% (5 trade) dan equity -19% dalam ~10 menit. Aturan: 1H SuperTrend SEAARAH wajib, margin diturunkan ke $50.
- [hindari] RSI RSI 30-45: 3 trade, menang 1 (33.3%), avg -0.67R → hindari / perkecil
- [hindari] ATR ATR 2-4%: 5 trade, menang 1 (20.0%), avg -0.77R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 3 trade, menang 1 (33.3%), avg -0.57R → hindari / perkecil
- [hindari] ARAH short: 6 trade, menang 2 (33.3%), avg -0.64R → hindari / perkecil

## 2026-11-13T20:04:41Z — v1
- [hindari] RSI RSI 30-45: 3 trade, menang 1 (33.3%), avg -0.67R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 3 trade, menang 1 (33.3%), avg -0.57R → hindari / perkecil
- [perkuat] SKOR skor >70: 4 trade, menang 3 (75.0%), avg -0.25R → perkuat / boleh size penuh
- [hindari] ATR ATR 2-4%: 6 trade, menang 2 (33.3%), avg -0.64R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] ARAH short: 7 trade, menang 3 (42.9%), avg -0.54R → hindari / perkecil

## 2026-11-13T20:04:41Z — v1
- [hindari] RSI RSI 30-45: 3 trade, menang 1 (33.3%), avg -0.67R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 3 trade, menang 1 (33.3%), avg -0.57R → hindari / perkecil
- [hindari] ARAH short: 7 trade, menang 3 (42.9%), avg -0.54R → hindari / perkecil
- [perkuat] SKOR skor >70: 5 trade, menang 4 (80.0%), avg -0.19R → perkuat / boleh size penuh
- [hindari] ATR ATR 2-4%: 7 trade, menang 3 (42.9%), avg -0.54R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil

## 2026-11-13T20:07:13Z — v1
- [hindari] RSI RSI 30-45: 3 trade, menang 1 (33.3%), avg -0.67R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 3 trade, menang 1 (33.3%), avg -0.57R → hindari / perkecil
- [perkuat] SKOR skor >70: 5 trade, menang 4 (80.0%), avg -0.19R → perkuat / boleh size penuh
- [hindari] ATR ATR 2-4%: 8 trade, menang 3 (37.5%), avg -0.47R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] ARAH short: 9 trade, menang 4 (44.4%), avg -0.42R → hindari / perkecil

## 2026-11-13T20:14:34Z — v2
- [hindari] RSI RSI 30-45: 7 trade, menang 3 (42.9%), avg -0.35R → hindari / perkecil
- [hindari] ATR ATR 2-4%: 9 trade, menang 3 (33.3%), avg -0.48R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 7 trade, menang 3 (42.9%), avg -0.3R → hindari / perkecil
- [hindari] ARAH short: 10 trade, menang 4 (40.0%), avg -0.43R → hindari / perkecil
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 40.0%

## 2026-11-14T07:11:37Z — v2
- [hindari] ATR ATR 2-4%: 9 trade, menang 3 (33.3%), avg -0.48R → hindari / perkecil
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 7 trade, menang 3 (42.9%), avg -0.3R → hindari / perkecil
- [hindari] ARAH short: 10 trade, menang 4 (40.0%), avg -0.43R → hindari / perkecil
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 40.0%
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).

## 2026-11-14T07:11:37Z — v2
- [hindari] JAM jam 12-17 UTC: 3 trade, menang 1 (33.3%), avg -0.71R → hindari / perkecil
- [hindari] JAM jam 18-23 UTC: 7 trade, menang 3 (42.9%), avg -0.3R → hindari / perkecil
- [hindari] ARAH short: 10 trade, menang 4 (40.0%), avg -0.43R → hindari / perkecil
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 40.0%
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.

## 2026-11-14T07:11:37Z — v2
- [hindari] JAM jam 18-23 UTC: 7 trade, menang 3 (42.9%), avg -0.3R → hindari / perkecil
- [hindari] ARAH short: 10 trade, menang 4 (40.0%), avg -0.43R → hindari / perkecil
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 40.0%
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.

## 2026-11-14T07:11:37Z — v2
- [hindari] ARAH short: 10 trade, menang 4 (40.0%), avg -0.43R → hindari / perkecil
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 40.0%
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.
- [analisa] SL hanya 5 kejadian tapi -$76,14 (avg -$15,23/kejadian). Keuntungan datang dari TP-CEPAT (+$117,81 dari 19) dan TRAIL (+$81,13 dari 47).

## 2026-11-14T10:02:55Z — v2
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 40.0%
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.
- [analisa] SL hanya 5 kejadian tapi -$76,14 (avg -$15,23/kejadian). Keuntungan datang dari TP-CEPAT (+$117,81 dari 19) dan TRAIL (+$81,13 dari 47).
- [analisa] Durasi menentukan hasil: trade selesai <10 menit WR 84-100% (+$153), sedangkan 15-25 menit WR 50% (-$35). Time-stop paksa dipotong ke 10 menit, profit-stop 8 menit.

## 2026-11-14T10:02:55Z — v2
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.
- [analisa] SL hanya 5 kejadian tapi -$76,14 (avg -$15,23/kejadian). Keuntungan datang dari TP-CEPAT (+$117,81 dari 19) dan TRAIL (+$81,13 dari 47).
- [analisa] Durasi menentukan hasil: trade selesai <10 menit WR 84-100% (+$153), sedangkan 15-25 menit WR 50% (-$35). Time-stop paksa dipotong ke 10 menit, profit-stop 8 menit.
- [analisa] Jam UTC lemah diblokir: 05 (-$36,93/16), 23 (-$19,22/8), 09 (-$12,03/14), 01 (-$4,04/10). Jam kuat: 03 (+$39,28), 20 (+$36,51), 00 (+$26,68).

## 2026-11-14T19:59:34Z — v1
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.
- [analisa] SL hanya 5 kejadian tapi -$76,14 (avg -$15,23/kejadian). Keuntungan datang dari TP-CEPAT (+$117,81 dari 19) dan TRAIL (+$81,13 dari 47).
- [analisa] Durasi menentukan hasil: trade selesai <10 menit WR 84-100% (+$153), sedangkan 15-25 menit WR 50% (-$35). Time-stop paksa dipotong ke 10 menit, profit-stop 8 menit.
- [analisa] Jam UTC lemah diblokir: 05 (-$36,93/16), 23 (-$19,22/8), 09 (-$12,03/14), 01 (-$4,04/10). Jam kuat: 03 (+$39,28), 20 (+$36,51), 00 (+$26,68).

## 2026-11-14T19:59:34Z — v1
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.
- [analisa] SL hanya 5 kejadian tapi -$76,14 (avg -$15,23/kejadian). Keuntungan datang dari TP-CEPAT (+$117,81 dari 19) dan TRAIL (+$81,13 dari 47).
- [analisa] Durasi menentukan hasil: trade selesai <10 menit WR 84-100% (+$153), sedangkan 15-25 menit WR 50% (-$35). Time-stop paksa dipotong ke 10 menit, profit-stop 8 menit.
- [analisa] Jam UTC lemah diblokir: 05 (-$36,93/16), 23 (-$19,22/8), 09 (-$12,03/14), 01 (-$4,04/10). Jam kuat: 03 (+$39,28), 20 (+$36,51), 00 (+$26,68).

## 2026-11-14T19:59:34Z — v1
- [analisa] TIME-STOP paksa adalah sumber kerugian utama: 47 dari 118 trade (40%), WR 29,8%, total -$79,05. Posisi yang tidak pernah hijau harus dipotong lebih cepat (30 → 18 menit).
- [analisa] Entry dengan RSI15 30-45 merugi (-$10,44 dari 54 trade) sedangkan RSI15 45-60 untung (+$35,88 dari 58). Untuk SHORT wajib RSI15 ≥45; LONG wajib RSI15 ≤55.
- [analisa] Lawan bias BTC: WR 62,5% tapi PnL negatif (-$6,52 dari 8 trade) karena TP kecil & SL besar. Dinonaktifkan sampai ada bukti lebih baik.
- [analisa] SL hanya 5 kejadian tapi -$76,14 (avg -$15,23/kejadian). Keuntungan datang dari TP-CEPAT (+$117,81 dari 19) dan TRAIL (+$81,13 dari 47).
- [analisa] Durasi menentukan hasil: trade selesai <10 menit WR 84-100% (+$153), sedangkan 15-25 menit WR 50% (-$35). Time-stop paksa dipotong ke 10 menit, profit-stop 8 menit.
- [analisa] Jam UTC lemah diblokir: 05 (-$36,93/16), 23 (-$19,22/8), 09 (-$12,03/14), 01 (-$4,04/10). Jam kuat: 03 (+$39,28), 20 (+$36,51), 00 (+$26,68).

## 2026-11-14T19:59:34Z — v1
- [perkuat] SKOR skor >70: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] ATR ATR >4%: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] JAM jam 12-17 UTC: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] ARAH short: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v1
- [perkuat] SKOR skor >70: 5 trade, menang 5 (100.0%), avg 0.49R → perkuat / boleh size penuh
- [perkuat] ATR ATR >4%: 5 trade, menang 5 (100.0%), avg 0.49R → perkuat / boleh size penuh
- [perkuat] JAM jam 12-17 UTC: 5 trade, menang 5 (100.0%), avg 0.49R → perkuat / boleh size penuh
- [perkuat] ARAH short: 5 trade, menang 5 (100.0%), avg 0.49R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 5 trade, menang 5 (100.0%), avg 0.49R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v1
- [perkuat] JAM jam 12-17 UTC: 6 trade, menang 6 (100.0%), avg 0.47R → perkuat / boleh size penuh
- [perkuat] ARAH short: 6 trade, menang 6 (100.0%), avg 0.47R → perkuat / boleh size penuh
- [perkuat] KOIN PONS: 4 trade, menang 4 (100.0%), avg 0.42R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 4 trade, menang 4 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 4 trade, menang 4 (100.0%), avg 0.42R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 6 trade, menang 6 (100.0%), avg 0.47R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v1
- [perkuat] JAM jam 12-17 UTC: 7 trade, menang 7 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] ARAH short: 7 trade, menang 7 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] KOIN PONS: 4 trade, menang 4 (100.0%), avg 0.42R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 5 trade, menang 5 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 7 trade, menang 7 (100.0%), avg 0.48R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v1
- [perkuat] JAM jam 12-17 UTC: 8 trade, menang 8 (100.0%), avg 0.53R → perkuat / boleh size penuh
- [perkuat] ARAH short: 8 trade, menang 8 (100.0%), avg 0.53R → perkuat / boleh size penuh
- [perkuat] KOIN PONS: 4 trade, menang 4 (100.0%), avg 0.42R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 6 trade, menang 6 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 8 trade, menang 8 (100.0%), avg 0.53R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v1
- [perkuat] ARAH short: 9 trade, menang 9 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] KOIN PONS: 4 trade, menang 4 (100.0%), avg 0.42R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 4 trade, menang 4 (100.0%), avg 0.53R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 6 trade, menang 6 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 9 trade, menang 9 (100.0%), avg 0.52R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] KOIN PONS: 4 trade, menang 4 (100.0%), avg 0.42R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 5 trade, menang 5 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 6 trade, menang 6 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 10 trade, menang 10 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v2 — 10 trade dianalisis · WR total 100.0%

## 2026-11-14T19:59:34Z — v2
- [perkuat] ARAH short: 11 trade, menang 10 (90.9%), avg 0.37R → perkuat / boleh size penuh
- [perkuat] KOIN PONS: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 6 trade, menang 5 (83.3%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 5 trade, menang 5 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 7 trade, menang 6 (85.7%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 11 trade, menang 10 (90.9%), avg 0.37R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] KOIN PONS: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 7 trade, menang 6 (85.7%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 4 trade, menang 4 (100.0%), avg 0.54R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 5 trade, menang 5 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 12 trade, menang 11 (91.7%), avg 0.38R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] KOIN H: 4 trade, menang 4 (100.0%), avg 0.53R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 5 trade, menang 5 (100.0%), avg 0.54R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 5 trade, menang 5 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 9 trade, menang 8 (88.9%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 13 trade, menang 12 (92.3%), avg 0.39R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] KOIN H: 4 trade, menang 4 (100.0%), avg 0.53R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 6 trade, menang 5 (83.3%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 5 trade, menang 5 (100.0%), avg 0.52R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 10 trade, menang 8 (80.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 14 trade, menang 12 (85.7%), avg 0.28R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 4 trade, menang 3 (75.0%), avg 0.07R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 6 trade, menang 5 (83.3%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 6 trade, menang 6 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 10 trade, menang 8 (80.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 15 trade, menang 13 (86.7%), avg 0.29R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 6 trade, menang 5 (83.3%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 10 trade, menang 8 (80.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 16 trade, menang 14 (87.5%), avg 0.3R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 9 trade, menang 8 (88.9%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 7 trade, menang 6 (85.7%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 11 trade, menang 9 (81.8%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 17 trade, menang 15 (88.2%), avg 0.31R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 10 trade, menang 9 (90.0%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 8 trade, menang 7 (87.5%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 12 trade, menang 10 (83.3%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 18 trade, menang 16 (88.9%), avg 0.32R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v2
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 11 trade, menang 10 (90.9%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 9 trade, menang 8 (88.9%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 13 trade, menang 11 (84.6%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 19 trade, menang 17 (89.5%), avg 0.32R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 10 trade, menang 9 (90.0%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 14 trade, menang 12 (85.7%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 20 trade, menang 18 (90.0%), avg 0.32R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v3 — 20 trade dianalisis · WR total 90.0%

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 13 trade, menang 12 (92.3%), avg 0.34R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 11 trade, menang 10 (90.9%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 15 trade, menang 13 (86.7%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 21 trade, menang 19 (90.5%), avg 0.33R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 14 trade, menang 13 (92.9%), avg 0.36R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 12 trade, menang 11 (91.7%), avg 0.35R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 16 trade, menang 14 (87.5%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 22 trade, menang 20 (90.9%), avg 0.34R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 14 trade, menang 13 (92.9%), avg 0.36R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 13 trade, menang 12 (92.3%), avg 0.36R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 17 trade, menang 15 (88.2%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 23 trade, menang 21 (91.3%), avg 0.35R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan >2 ATR: 4 trade, menang 4 (100.0%), avg 0.46R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 14 trade, menang 13 (92.9%), avg 0.37R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 18 trade, menang 16 (88.9%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 24 trade, menang 22 (91.7%), avg 0.35R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 14 trade, menang 13 (92.9%), avg 0.37R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 4 trade, menang 3 (75.0%), avg 0.04R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 19 trade, menang 17 (89.5%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 25 trade, menang 23 (92.0%), avg 0.36R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 14 trade, menang 13 (92.9%), avg 0.37R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 20 trade, menang 18 (90.0%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 26 trade, menang 24 (92.3%), avg 0.36R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 15 trade, menang 13 (86.7%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 21 trade, menang 18 (85.7%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 27 trade, menang 24 (88.9%), avg 0.31R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] DORONGAN dorongan 0,5-1,0 ATR: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 16 trade, menang 14 (87.5%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 21 trade, menang 18 (85.7%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 27 trade, menang 24 (88.9%), avg 0.31R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v3
- [perkuat] RSI15 RSI15 30-45: 17 trade, menang 15 (88.2%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 21 trade, menang 18 (85.7%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 27 trade, menang 24 (88.9%), avg 0.31R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 45-60: 7 trade, menang 7 (100.0%), avg 0.5R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 22 trade, menang 18 (81.8%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 28 trade, menang 24 (85.7%), avg 0.26R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v4 — 30 trade dianalisis · WR total 86.7%

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 18 trade, menang 15 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 5 trade, menang 4 (80.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 22 trade, menang 18 (81.8%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 28 trade, menang 24 (85.7%), avg 0.26R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 18 trade, menang 15 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 6 trade, menang 5 (83.3%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 23 trade, menang 19 (82.6%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 29 trade, menang 25 (86.2%), avg 0.26R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 18 trade, menang 15 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 7 trade, menang 6 (85.7%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 24 trade, menang 20 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 30 trade, menang 26 (86.7%), avg 0.27R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 18 trade, menang 15 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 8 trade, menang 7 (87.5%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 25 trade, menang 21 (84.0%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 31 trade, menang 27 (87.1%), avg 0.28R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 18 trade, menang 15 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 9 trade, menang 8 (88.9%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 26 trade, menang 22 (84.6%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 32 trade, menang 28 (87.5%), avg 0.28R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 18 trade, menang 15 (83.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 10 trade, menang 9 (90.0%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 27 trade, menang 23 (85.2%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 33 trade, menang 29 (87.9%), avg 0.28R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 30-45: 19 trade, menang 15 (78.9%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 45-60: 8 trade, menang 7 (87.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 10 trade, menang 9 (90.0%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 28 trade, menang 23 (82.1%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 34 trade, menang 29 (85.3%), avg 0.24R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 45-60: 9 trade, menang 8 (88.9%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 10 trade, menang 9 (90.0%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 28 trade, menang 23 (82.1%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 34 trade, menang 29 (85.3%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 4 trade, menang 3 (75.0%), avg 0.09R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v4
- [perkuat] RSI15 RSI15 <30: 10 trade, menang 9 (90.0%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 28 trade, menang 23 (82.1%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 34 trade, menang 29 (85.3%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] STOCH15 Stoch15 >75: 29 trade, menang 23 (79.3%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 35 trade, menang 29 (82.9%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v5 — 40 trade dianalisis · WR total 82.5%

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 12 trade, menang 10 (83.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 30 trade, menang 24 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 36 trade, menang 30 (83.3%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 13 trade, menang 11 (84.6%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 31 trade, menang 25 (80.6%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 37 trade, menang 31 (83.8%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 13 trade, menang 11 (84.6%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 32 trade, menang 25 (78.1%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 38 trade, menang 31 (81.6%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 14 trade, menang 12 (85.7%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 33 trade, menang 26 (78.8%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 39 trade, menang 32 (82.1%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 15 trade, menang 13 (86.7%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 34 trade, menang 27 (79.4%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 40 trade, menang 33 (82.5%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 15 trade, menang 13 (86.7%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 35 trade, menang 28 (80.0%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 41 trade, menang 34 (82.9%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 15 trade, menang 13 (86.7%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 36 trade, menang 29 (80.6%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 42 trade, menang 35 (83.3%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 16 trade, menang 14 (87.5%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 37 trade, menang 30 (81.1%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 43 trade, menang 36 (83.7%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v5
- [perkuat] RSI15 RSI15 <30: 17 trade, menang 15 (88.2%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 38 trade, menang 31 (81.6%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 44 trade, menang 37 (84.1%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] STOCH15 Stoch15 >75: 39 trade, menang 32 (82.1%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 45 trade, menang 38 (84.4%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v6 — 50 trade dianalisis · WR total 84.0%

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 19 trade, menang 17 (89.5%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 40 trade, menang 33 (82.5%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 4 trade, menang 4 (100.0%), avg 0.48R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 46 trade, menang 39 (84.8%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 5 trade, menang 4 (80.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 19 trade, menang 17 (89.5%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 40 trade, menang 33 (82.5%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 46 trade, menang 39 (84.8%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 19 trade, menang 17 (89.5%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 41 trade, menang 33 (80.5%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 47 trade, menang 39 (83.0%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 20 trade, menang 18 (90.0%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 42 trade, menang 34 (81.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 48 trade, menang 40 (83.3%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 21 trade, menang 19 (90.5%), avg 0.3R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 43 trade, menang 35 (81.4%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 49 trade, menang 41 (83.7%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 22 trade, menang 20 (90.9%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 44 trade, menang 36 (81.8%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 50 trade, menang 42 (84.0%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 23 trade, menang 21 (91.3%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 45 trade, menang 37 (82.2%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 51 trade, menang 43 (84.3%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 23 trade, menang 21 (91.3%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 46 trade, menang 38 (82.6%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 52 trade, menang 44 (84.6%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v6
- [perkuat] RSI15 RSI15 <30: 23 trade, menang 21 (91.3%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 47 trade, menang 39 (83.0%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 53 trade, menang 45 (84.9%), avg 0.25R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] STOCH15 Stoch15 >75: 48 trade, menang 40 (83.3%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 54 trade, menang 46 (85.2%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v7 — 60 trade dianalisis · WR total 85.0%

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 25 trade, menang 23 (92.0%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 49 trade, menang 41 (83.7%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 55 trade, menang 47 (85.5%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 25 trade, menang 23 (92.0%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 50 trade, menang 42 (84.0%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 56 trade, menang 48 (85.7%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 25 trade, menang 23 (92.0%), avg 0.32R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 51 trade, menang 43 (84.3%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 57 trade, menang 49 (86.0%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 26 trade, menang 23 (88.5%), avg 0.31R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 52 trade, menang 43 (82.7%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 58 trade, menang 49 (84.5%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 27 trade, menang 23 (85.2%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 53 trade, menang 43 (81.1%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 59 trade, menang 49 (83.1%), avg 0.26R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 28 trade, menang 23 (82.1%), avg 0.24R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 54 trade, menang 43 (79.6%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 60 trade, menang 49 (81.7%), avg 0.23R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 29 trade, menang 23 (79.3%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 55 trade, menang 43 (78.2%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 61 trade, menang 49 (80.3%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 30 trade, menang 23 (76.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 56 trade, menang 43 (76.8%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 62 trade, menang 49 (79.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v7
- [perkuat] RSI15 RSI15 <30: 30 trade, menang 23 (76.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 57 trade, menang 43 (75.4%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 63 trade, menang 49 (77.8%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] STOCH15 Stoch15 >75: 58 trade, menang 44 (75.9%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 64 trade, menang 50 (78.1%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v8 — 70 trade dianalisis · WR total 78.6%

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 30 trade, menang 23 (76.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 59 trade, menang 45 (76.3%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 65 trade, menang 51 (78.5%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 60 trade, menang 45 (75.0%), avg 0.13R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 66 trade, menang 51 (77.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 61 trade, menang 45 (73.8%), avg 0.11R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 67 trade, menang 51 (76.1%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 62 trade, menang 46 (74.2%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 5 trade, menang 5 (100.0%), avg 0.39R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 68 trade, menang 52 (76.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 62 trade, menang 46 (74.2%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 6 trade, menang 6 (100.0%), avg 0.4R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 69 trade, menang 53 (76.8%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] STOCH15 Stoch15 >75: 63 trade, menang 46 (73.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 6 trade, menang 6 (100.0%), avg 0.4R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 70 trade, menang 53 (75.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [blokir] STRK diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 63 trade, menang 46 (73.0%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 7 trade, menang 7 (100.0%), avg 0.38R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 71 trade, menang 54 (76.1%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T19:59:34Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 64 trade, menang 47 (73.4%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 7 trade, menang 7 (100.0%), avg 0.38R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 72 trade, menang 55 (76.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T20:13:54Z — v8
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 65 trade, menang 48 (73.8%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 7 trade, menang 7 (100.0%), avg 0.38R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 73 trade, menang 56 (76.7%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T20:15:25Z — v9
- [perkuat] STOCH15 Stoch15 >75: 66 trade, menang 49 (74.2%), avg 0.13R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 7 trade, menang 7 (100.0%), avg 0.38R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 74 trade, menang 57 (77.0%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v9 — 80 trade dianalisis · WR total 77.5%

## 2026-11-14T20:33:11Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 67 trade, menang 50 (74.6%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 7 trade, menang 7 (100.0%), avg 0.38R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 75 trade, menang 58 (77.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T20:45:37Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 68 trade, menang 51 (75.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 7 trade, menang 7 (100.0%), avg 0.38R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 76 trade, menang 59 (77.6%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T21:54:43Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 68 trade, menang 51 (75.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 77 trade, menang 59 (76.6%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T22:34:50Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 69 trade, menang 52 (75.4%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 78 trade, menang 60 (76.9%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T22:35:05Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 70 trade, menang 53 (75.7%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 79 trade, menang 61 (77.2%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T22:39:08Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 71 trade, menang 54 (76.1%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 80 trade, menang 62 (77.5%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T22:41:40Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 72 trade, menang 55 (76.4%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 81 trade, menang 63 (77.8%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T22:49:32Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 73 trade, menang 56 (76.7%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 82 trade, menang 64 (78.0%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T22:54:37Z — v9
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 74 trade, menang 57 (77.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 8 trade, menang 7 (87.5%), avg 0.33R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 83 trade, menang 65 (78.3%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-14T23:06:32Z — v10
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 84 trade, menang 65 (77.4%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [blokir] AAVE diblokir sementara — 2 trade tanpa kemenangan
- [upgrade] versi ilmu naik ke v10 — 90 trade dianalisis · WR total 77.8%

## 2026-11-14T23:39:46Z — v10
- [perkuat] STOCH15 Stoch15 >75: 75 trade, menang 57 (76.0%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 85 trade, menang 65 (76.5%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [blokir] SAND diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-15T00:11:58Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 76 trade, menang 57 (75.0%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 86 trade, menang 65 (75.6%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T00:25:09Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 77 trade, menang 58 (75.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 87 trade, menang 66 (75.9%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T00:28:27Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 78 trade, menang 59 (75.6%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 88 trade, menang 67 (76.1%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T00:37:19Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 79 trade, menang 60 (75.9%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 89 trade, menang 68 (76.4%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T00:59:53Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 80 trade, menang 61 (76.2%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 90 trade, menang 69 (76.7%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T01:02:55Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 81 trade, menang 62 (76.5%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 91 trade, menang 70 (76.9%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T01:04:42Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 82 trade, menang 63 (76.8%), avg 0.2R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 92 trade, menang 71 (77.2%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T01:04:42Z — v10
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 83 trade, menang 64 (77.1%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 93 trade, menang 72 (77.4%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T02:05:52Z — v11
- [perkuat] STOCH15 Stoch15 >75: 84 trade, menang 64 (76.2%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 9 trade, menang 7 (77.8%), avg 0.29R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 94 trade, menang 72 (76.6%), avg 0.21R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v11 — 100 trade dianalisis · WR total 77.0%

## 2026-11-15T02:06:08Z — v11
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 84 trade, menang 64 (76.2%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 50-75: 10 trade, menang 7 (70.0%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 95 trade, menang 72 (75.8%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T02:09:41Z — v11
- [perkuat] RSI15 RSI15 45-60: 29 trade, menang 23 (79.3%), avg 0.27R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 84 trade, menang 64 (76.2%), avg 0.19R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 96 trade, menang 72 (75.0%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T02:14:46Z — v11
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 85 trade, menang 64 (75.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 97 trade, menang 72 (74.2%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 6 trade, menang 5 (83.3%), avg 0.13R → perkuat / boleh size penuh
- [blokir] ASTER diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-15T02:32:17Z — v11
- [perkuat] RSI15 RSI15 45-60: 30 trade, menang 23 (76.7%), avg 0.22R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 85 trade, menang 64 (75.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 97 trade, menang 72 (74.2%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] BIAS lawan bias BTC: 7 trade, menang 5 (71.4%), avg -0.04R → perkuat / boleh size penuh

## 2026-11-15T02:33:18Z — v11
- [perkuat] RSI15 RSI15 45-60: 31 trade, menang 23 (74.2%), avg 0.18R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 >75: 85 trade, menang 64 (75.3%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 97 trade, menang 72 (74.2%), avg 0.17R → perkuat / boleh size penuh
- [adaptasi] lawan bias WR 62.5% (≥60%) → ambang lawan-bias turun ke 55

## 2026-11-15T02:38:22Z — v11
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 3 trade, menang 0 (0.0%), avg -1.08R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 98 trade, menang 72 (73.5%), avg 0.16R → perkuat / boleh size penuh
- [adaptasi] lawan bias WR 62.5% (≥60%) → ambang lawan-bias turun ke 50

## 2026-11-15T02:55:21Z — v11
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 3 trade, menang 0 (0.0%), avg -1.08R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 98 trade, menang 72 (73.5%), avg 0.16R → perkuat / boleh size penuh
- [adaptasi] lawan bias WR 66.7% (≥60%) → ambang lawan-bias turun ke 50

## 2026-11-15T02:56:22Z — v11
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 3 trade, menang 0 (0.0%), avg -1.08R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 98 trade, menang 72 (73.5%), avg 0.16R → perkuat / boleh size penuh
- [adaptasi] lawan bias WR 60.0% (≥60%) → ambang lawan-bias turun ke 50

## 2026-11-15T03:02:43Z — v11
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 3 trade, menang 0 (0.0%), avg -1.08R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 98 trade, menang 72 (73.5%), avg 0.16R → perkuat / boleh size penuh
- [blokir] SOPH diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-15T03:03:28Z — v12
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 3 trade, menang 0 (0.0%), avg -1.08R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 98 trade, menang 72 (73.5%), avg 0.16R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v12 — 110 trade dianalisis · WR total 71.8%

## 2026-11-15T03:03:59Z — v12
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 3 trade, menang 0 (0.0%), avg -1.08R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 98 trade, menang 72 (73.5%), avg 0.16R → perkuat / boleh size penuh
- [adaptasi] lawan bias WR 61.5% (≥60%) → ambang lawan-bias turun ke 50

## 2026-11-15T03:15:08Z — v12
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 99 trade, menang 72 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [adaptasi] lawan bias WR 61.5% (≥60%) → ambang lawan-bias turun ke 50

## 2026-11-15T03:19:42Z — v12
- [perkuat] RSI15 RSI15 45-60: 37 trade, menang 26 (70.3%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 99 trade, menang 72 (72.7%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-15T03:47:35Z — v12
- [perkuat] RSI15 RSI15 45-60: 37 trade, menang 26 (70.3%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 99 trade, menang 72 (72.7%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-15T03:58:30Z — v12
- [perkuat] RSI15 RSI15 30-45: 42 trade, menang 31 (73.8%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 99 trade, menang 72 (72.7%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-15T04:19:52Z — v12
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 99 trade, menang 72 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [analisa] Mode TREN (ADX>=40 + MFI ekstrem) merugi: 24 trade, WR 50%, -$13,06 → DIMATIKAN. FADE murni lebih baik.

## 2026-11-15T04:19:52Z — v12
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 99 trade, menang 72 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [analisa] Mode TREN (ADX>=40 + MFI ekstrem) merugi: 24 trade, WR 50%, -$13,06 → DIMATIKAN. FADE murni lebih baik.
- [analisa] Semua kerugian berasal dari SL: 25 kejadian, -$137,06 (rata -$5,48). Trade selesai <10 menit: 36 trade, WR 55%, -$40 → entry cepat kena noise, wajib cooldown 30 menit setelah SL + tolak ATR>6%.

## 2026-11-15T04:23:25Z — v12
- [perkuat] RSI15 RSI15 30-45: 42 trade, menang 31 (73.8%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 100 trade, menang 73 (73.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-15T04:30:31Z — v12
- [perkuat] RSI15 RSI15 30-45: 43 trade, menang 32 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 100 trade, menang 73 (73.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-15T04:34:35Z — v12
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 100 trade, menang 73 (73.0%), avg 0.15R → perkuat / boleh size penuh

## 2026-11-15T04:43:27Z — v12
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 86 trade, menang 64 (74.4%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 5 trade, menang 4 (80.0%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 101 trade, menang 73 (72.3%), avg 0.14R → perkuat / boleh size penuh

## 2026-11-15T04:49:17Z — v13
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 87 trade, menang 64 (73.6%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 5 trade, menang 4 (80.0%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 102 trade, menang 73 (71.6%), avg 0.14R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v13 — 120 trade dianalisis · WR total 68.3%

## 2026-11-15T06:25:07Z — v13
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 87 trade, menang 64 (73.6%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 5 trade, menang 4 (80.0%), avg 0.28R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 103 trade, menang 74 (71.8%), avg 0.14R → perkuat / boleh size penuh

## 2026-11-15T06:45:08Z — v13
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 87 trade, menang 64 (73.6%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 104 trade, menang 74 (71.2%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T06:53:30Z — v13
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 87 trade, menang 64 (73.6%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 105 trade, menang 74 (70.5%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T07:10:14Z — v13
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 4 trade, menang 0 (0.0%), avg -0.9R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 87 trade, menang 64 (73.6%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 106 trade, menang 75 (70.8%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T07:36:05Z — v13
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 88 trade, menang 64 (72.7%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 107 trade, menang 75 (70.1%), avg 0.13R → perkuat / boleh size penuh
- [blokir] WIF diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-15T07:36:05Z — v13
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 89 trade, menang 64 (71.9%), avg 0.15R → perkuat / boleh size penuh
- [blokir] GRAM diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-15T08:01:10Z — v13
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 89 trade, menang 64 (71.9%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T08:14:21Z — v13
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 89 trade, menang 64 (71.9%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 110 trade, menang 77 (70.0%), avg 0.13R → perkuat / boleh size penuh

## 2026-11-15T08:21:11Z — v13
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 89 trade, menang 64 (71.9%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh
- [perkuat] BIAS searah bias BTC: 111 trade, menang 78 (70.3%), avg 0.14R → perkuat / boleh size penuh

## 2026-11-15T08:21:27Z — v14
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 90 trade, menang 64 (71.1%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v14 — 130 trade dianalisis · WR total 66.9%

## 2026-11-15T08:56:40Z — v14
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 >75: 91 trade, menang 64 (70.3%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T09:01:14Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 43 trade, menang 31 (72.1%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T09:03:16Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 43 trade, menang 31 (72.1%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T10:53:47Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 43 trade, menang 31 (72.1%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T12:16:53Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 43 trade, menang 31 (72.1%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 5 trade, menang 0 (0.0%), avg -0.73R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T12:36:53Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T13:01:58Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T13:02:29Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T13:27:10Z — v14
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T13:28:26Z — v15
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 44 trade, menang 32 (72.7%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v15 — 140 trade dianalisis · WR total 62.9%

## 2026-11-15T14:03:55Z — v15
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 45 trade, menang 33 (73.3%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:03:55Z — v15
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 45 trade, menang 33 (73.3%), avg 0.16R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:08:44Z — v15
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:19:23Z — v15
- [perkuat] DORONGAN dorongan 1,0-2,0 ATR: 44 trade, menang 31 (70.5%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 6 trade, menang 0 (0.0%), avg -0.67R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:26:28Z — v15
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:39:54Z — v15
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:41:10Z — v15
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:42:56Z — v15
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T14:45:13Z — v15
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T15:00:25Z — v16
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v16 — 150 trade dianalisis · WR total 62.7%

## 2026-11-15T15:01:41Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T15:40:12Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T15:40:12Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T15:55:24Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T15:55:24Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T16:10:37Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T16:10:37Z — v16
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 7 trade, menang 0 (0.0%), avg -0.58R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh

## 2026-11-15T16:13:54Z — v16
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 46 trade, menang 34 (73.9%), avg 0.17R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 8 trade, menang 0 (0.0%), avg -0.65R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 7 trade, menang 5 (71.4%), avg 0.12R → perkuat / boleh size penuh
- [blokir] PI diblokir sementara — 2 trade tanpa kemenangan

## 2026-11-15T16:29:52Z — v16
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 8 trade, menang 0 (0.0%), avg -0.65R → hindari / perkecil

## 2026-11-15T16:30:38Z — v17
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 8 trade, menang 0 (0.0%), avg -0.65R → hindari / perkecil
- [upgrade] versi ilmu naik ke v17 — 160 trade dianalisis · WR total 61.3%

## 2026-11-15T16:53:27Z — v17
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 8 trade, menang 0 (0.0%), avg -0.65R → hindari / perkecil

## 2026-11-15T16:54:58Z — v17
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 40 trade, menang 28 (70.0%), avg 0.06R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 8 trade, menang 0 (0.0%), avg -0.65R → hindari / perkecil

## 2026-11-15T16:55:59Z — v17
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] DORONGAN dorongan >2 ATR: 41 trade, menang 29 (70.7%), avg 0.07R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil

## 2026-11-15T17:12:12Z — v17
- [perkuat] KOIN VVV: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil

## 2026-11-15T17:20:03Z — v17
- [perkuat] KOIN VVV: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil

## 2026-11-15T17:27:24Z — v17
- [perkuat] KOIN VVV: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil

## 2026-11-15T17:35:16Z — v17
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 10 trade, menang 7 (70.0%), avg 0.0R → perkuat / boleh size penuh

## 2026-11-15T17:52:29Z — v17
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 47 trade, menang 34 (72.3%), avg 0.15R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## 2026-11-15T18:00:21Z — v17
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 48 trade, menang 34 (70.8%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## 2026-11-15T18:10:41Z — v17
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 48 trade, menang 34 (70.8%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh
- [aturan] SINYAL EMA (pelajaran operator): EMA melengkung/melengking TURUN = arah turun sudah pasti → SHORT tanpa syarat posisi candle. EMA melengkung NAIK + candle masih di BAWAH EMA = sinyal LONG (pullback). Kemiringan diukur (EMA20 kini - EMA20 3 bar lalu)/ATR supaya sebanding antar koin.

## 2026-11-15T18:24:52Z — v17
- [perkuat] RSI15 RSI15 30-45: 48 trade, menang 34 (70.8%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh
- [aturan] SINYAL EMA (pelajaran operator): EMA melengkung/melengking TURUN = arah turun sudah pasti → SHORT tanpa syarat posisi candle. EMA melengkung NAIK + candle masih di BAWAH EMA = sinyal LONG (pullback). Kemiringan diukur (EMA20 kini - EMA20 3 bar lalu)/ATR supaya sebanding antar koin.
- [aturan] ENTRY DI PUNCAK (pelajaran operator): SHORT hanya bila harga <=0,30% dari puncak 3 candle 15M (high15); LONG hanya bila <=0,30% dari dasar (low15). SL short = high15 x 1,001 (tepat di atas puncak) sehingga bila salah arah rugi kecil. Entry di tengah candle dilarang.

## 2026-11-15T18:30:44Z — v18
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 48 trade, menang 34 (70.8%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 9 trade, menang 1 (11.1%), avg -0.55R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh
- [upgrade] versi ilmu naik ke v18 — 170 trade dianalisis · WR total 61.8%

## 2026-11-15T18:30:44Z — v18
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 48 trade, menang 34 (70.8%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 10 trade, menang 1 (10.0%), avg -0.5R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## 2026-11-15T18:51:47Z — v18
- [perkuat] KOIN ZRO: 4 trade, menang 4 (100.0%), avg 0.72R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 48 trade, menang 34 (70.8%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 10 trade, menang 1 (10.0%), avg -0.5R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## 2026-11-15T18:59:39Z — v18
- [perkuat] KOIN ZRO: 5 trade, menang 5 (100.0%), avg 0.62R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 49 trade, menang 35 (71.4%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 10 trade, menang 1 (10.0%), avg -0.5R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## 2026-11-15T19:16:53Z — v18
- [perkuat] KOIN ZRO: 5 trade, menang 5 (100.0%), avg 0.62R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 49 trade, menang 35 (71.4%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 10 trade, menang 1 (10.0%), avg -0.5R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## 2026-11-15T19:24:51Z — v18
- [perkuat] KOIN ZRO: 5 trade, menang 5 (100.0%), avg 0.62R → perkuat / boleh size penuh
- [hindari] KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- [perkuat] RSI15 RSI15 30-45: 49 trade, menang 35 (71.4%), avg 0.14R → perkuat / boleh size penuh
- [perkuat] RSI15 RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- [hindari] RSI15 RSI15 >60: 10 trade, menang 1 (10.0%), avg -0.5R → hindari / perkecil
- [perkuat] STOCH15 Stoch15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh
