# Memilih SL/TP dengan Expected Value, bukan selera

Diukur pada 12 koin, filter lengkap aktif (EMA13/35 + 1H searah + ADX≥22 + VWAP searah + volume ≥0,70×), 15M,
horizon 36 candle. Kolom EV = rata-rata hasil per trade dalam satuan ATR (menang = +TP, kalah = −SL).

| SL ×ATR | TP ×ATR | n | Winrate | EV (×ATR/trade) |
|---|---|---|---|---|
| **1,3** | **1,9** | 850 | 47,8% | **+0,228** |
| 1,5 | 1,5 | 855 | 57,2% | +0,216 |
| 1,0 | 1,5 | 858 | 46,5% | +0,163 |
| 0,9 | 1,2 | 858 | 47,8% | +0,103 |
| 1,3 | 1,1 (lama) | 858 | 58,4% | +0,101 |
| 1,0 | 1,0 | 858 | 54,3% | +0,086 |
| 0,8 | 1,0 | 858 | 48,5% | +0,073 |
| 0,7 | 0,9 | 858 | 48,1% | +0,070 |

## Cara membaca
- **Winrate tinggi ≠ EV tinggi.** SL 1,3/TP 1,9 hanya menang 47,8% tapi EV-nya 2,3× SL 1,3/TP 1,1 yang menang 58,4%.
  Menjual TP lebih jauh mengalahkan mengejar winrate — selama RR-nya cukup.
- **SL rapat adalah pilihan terburuk.** 0,7–0,8×ATR berada di dalam noise satu candle; WR turun DAN EV terendah.
  Ini bukan teori: SL di dalam ATR adalah penyebab utama rangkaian kekalahan pada akun nyata.
- **TP 2,2×ATR terlalu jauh** untuk horizon 36 candle 15M — jarang tercapai, EV jatuh. 1,9 adalah titik seimbang.
- Titik impas untuk pasangan tertentu: `WR_impas = SL / (SL + TP)`. Untuk 1,3/1,9 ≈ 40,6%; untuk 1,3/1,1 ≈ 54,2%.
  Selalu bandingkan WR terukur dengan angka ini, jangan dengan 50%.

## Prosedur mengulang pengukuran (wajib sebelum mengganti angka)
1. Kumpulkan ≥6 halaman `history-candles` 100 bar per koin (≈600 candle 15M) untuk ≥8 koin, sertakan BTC.
2. Hitung EMA13/35, EMA20/50, ATR14, VWAP 96 bar, ADX14, volume relatif (kini ÷ rata-rata 20) **sekali per koin**,
   lalu evaluasi sinyal dalam loop — jangan memanggil API di dalam loop evaluasi.
3. Untuk tiap kombinasi SL/TP: cek candle i+1…i+36, SL lebih dulu bila tersentuh pada candle yang sama (konservatif).
4. Laporkan `n`, WR, dan EV per trade. Pilih EV tertinggi dengan `n ≥ 500`; kalau n kecil, jangan dipakai.
5. Tulis hasilnya ke panel sebagai “akurasi backtest X% (n sinyal)” agar operator bisa menilai angkanya sendiri.

## Jebakan pengukuran
- Menguji filter baru tanpa membekukan SL/TP dan daftar koin → perbandingan tidak sah.
- Memakai TP1 sebagai satu-satunya exit padahal rencananya 50% di TP1 + sisa di TP2 → EV yang dilaporkan terlalu pesimis.
- Melupakan fee 0,05%×2 sisi. Untuk TP 1,1×ATR dengan ATR 0,9% dan lev 20×, fee setara ~0,06× SL per trade;
  masukkan ke EV kalau selisih antar-kandidat tipis.
