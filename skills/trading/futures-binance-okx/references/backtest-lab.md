# SKILL: backtest-lab
Tujuan: membuktikan edge sebelum uang sungguhan dipertaruhkan.

## 1. PROTOKOL
1. Data: minimum 24 bulan, TF 15m/1H/4H, termasuk periode tren naik, tren turun, dan range.
2. Simulasi biaya: fee maker/taker nyata + slippage model + funding historis nyata.
   Biaya yang tidak dimodelkan = backtest palsu.
3. Eksekusi realistis: order di bar berikutnya, bukan di harga sinyal; asumsikan
   limit tidak terisi bila harga hanya menyentuh tanpa melewati.
4. Walk-forward: latih 6 bulan → uji 2 bulan → geser 2 bulan → ulangi.
5. Out-of-sample wajib dipisah; tidak boleh ada tuning di sana.

## 2. METRIK WAJIB
- PF nyata vs PF minimum (1 + f)
- Win rate, average R, expectancy per trade
- Max drawdown, durasi drawdown, recovery factor
- Sharpe, Sortino, Calmar
- Distribusi R: cek ekor kiri (loss tak terduga)
- Sensitivitas parameter: ubah ±20% → performa harus tetap positif

## 3. UJI KETAHANAN
- **Monte Carlo**: acak urutan trade 10.000 kali → distribusi DD. Size dipilih agar
  P(DD > 15%) < 5%.
- **Stress test**: masukkan slippage 3 ×, fee 2 ×, funding 2 × → masih positif?
- **Regime test**: pisahkan performa per rejim. Bila edge hanya dari 1 rejim → regime-filter wajib.
- **Degradasi**: bandingkan 6 bulan terakhir vs 24 bulan. Bila turun > 40% → edge melemah.

## 4. FORWARD TEST
- Paper trading 2 minggu → lalu live modal mikro (0,2% risiko) 4 minggu.
- Bandingkan live vs backtest: expectancy, slippage nyata, fill rate.
- Bila live < 70% dari backtest → perbaiki eksekusi dulu, jangan tambah size.

## 5. ATURAN KENAIKAN SIZE
Naikkan size hanya bila: 100 trade live terakhir, PF > PF minimum + 0,2, DD < 8%.
Kenaikan bertahap: 0,5% → 0,75% → 1,0%. Turunkan lagi bila DD > 10%.

## 6. DOKUMENTASI
Setiap eksperimen punya catatan: hipotesis, data, parameter, hasil, kesimpulan.
Simpan hasil backtest sebagai artefak yang bisa dibandingkan antar versi.
Tanpa dokumentasi, tuning menjadi ritual, bukan ilmu.
