# SKILL: risk-guardrails
Tujuan: membatasi kerugian dengan angka mati, bukan pertimbangan.

## 1. BATAS KERAS (tidak bisa dilanggar kecuali override manual tercatat)
- Risiko per trade: 0,5% equity (fase awal 90 hari), naik ke 1,0% setelah 300 trade
- Total risiko terbuka: ≤ 3% equity
- Maksimum posisi bersamaan: 3
- Maksimum posisi dengan korelasi > 0,8: 2
- Loss harian: -2% → berhenti sampai besok
- Loss mingguan: -5% → size 50% minggu berikut
- Drawdown dari puncak: -10% → size 50%; -15% → stop, reviu penuh
- Margin terpakai: ≤ 20% equity
- Leverage efektif: ≤ 5x untuk swing, ≤ 10x untuk intraday, ≤ 20x scalping

## 2. CIRCUIT BREAKER
| Pemicu | Aksi |
|---|---|
| 2 loss beruntun | evaluasi gate; size tetap, jangan tambah |
| 3 loss beruntun | size 50% sampai 1 win |
| Slippage > 2 × asumsi | pause 1 jam, perlebar SL |
| Fee drift > 20% dari asumsi | hitung ulang parameter, turunkan frekuensi |
| Expectancy 7 hari < 0 | matikan strategi itu |
| Spread simbol > 2 × normal | jangan entry simbol itu |
| Latensi API > 2s | mode konservatif: hanya SL/TP, tidak ada entry baru |
| Kebocoran state (posisi lokal ≠ bursa) | FLATTEN total, rekonsiliasi |
| Equity turun -2% harian | matikan bot sampai jam berikutnya |

## 3. PERLINDUNGAN LIKUIDASI
- $P_{liq}$ wajib ≥ 0,8 × ATR(1D) dari entry (bukan 0,3 ATR).
- Periksa MMR tier; bila notional masuk tier atas, leverage efektif turun.
- Isolated margin selalu. Cross hanya bila sengaja memakai strategi delta-neutral.
- Bila harga sudah 60% menuju $P_{liq}$ dan trade masih valid → pertimbangkan add margin sekali.

## 4. PERLINDUNGAN BOT MATI
- Setiap entry langsung pasang SL di bursa — tanpa pengecualian.
- `countdownCancelAll` Binance 60–300 detik saat idle.
- Ledger lokal persist (SQLite) dengan WAL; tidak ada state di memori saja.
- Heartbeat: bila tidak ada update 90 detik → alarm.

## 5. OVERRIDE MANUAL
Override diperbolehkan untuk: menaikkan size pasca statistik kuat, menahan posisi
yang tembus SL karena gap, menutup lebih awal karena event makro.
Setiap override dicatat dengan alasan + hasilnya, agar bisa dinilai nanti.

## 6. AUDIT
- Harian: cek semua posisi punya SL, cek korelasi, cek margin, cek fee drift.
- Mingguan: hitung ulang expectancy, PF, DD, dan batas ukuran.
- Bulanan: uji Monte Carlo ulang → sesuaikan $r_{risk}$ agar probabilitas DD
  melebihi 15% tetap < 5%.
