# Resep level berbasis ATR (SL/TP yang tidak berada di dalam noise)

Tujuan: mengganti level persentase tetap (SL 0,8% harga) yang berulang kali kena wick, dengan level yang
skalanya mengikuti volatilitas koin itu sendiri.

## Rumus yang dipakai
```
ATR = atr(candles 15m, 14)
zona entry (LONG)  = [harga - 0,45*ATR, harga - 0,10*ATR]     (SHORT: cermin ke atas)
SL                 = harga - 1,30*ATR      (LONG)  /  harga + 1,30*ATR  (SHORT)
TP1                = harga + 1,10*ATR      (LONG)  /  harga - 1,10*ATR  (SHORT)
TP2                = harga + 2,20*ATR      (LONG)  /  harga - 2,20*ATR  (SHORT)
RR1 = 1,10/1,30 = 0,85      RR2 = 2,20/1,30 = 1,69
```
Alasan angkanya: SL 1,3×ATR menempatkan stop **di luar** rentang gerak satu candle normal. Uji lapangan: SL 0,35%
pada BTC saat ATR 15M 0,28–0,40% kena wick tanpa arah salah, sedangkan 1,3×ATR bertahan.

## Aturan yang mengikat
1. **SL wajib ≥ 1,2×ATR.** Kalau margin tidak muat (SL terlalu lebar dalam $), kecilkan qty atau ganti koin ber-ATR lebih kecil —
   **jangan** mempersempit SL. Jangan pernah mengembalikan SL ke persentase tetap.
2. **RR1 < 1 tidak boleh disodorkan sebagai rencana utuh.** Dengan RR1 0,85 operator butuh WR ≈ 54% hanya untuk impas di TP1.
   Wajib sertakan rencana keluar bertahap: **50% di TP1, sisa 50% di TP2** → RR efektif (0,5×0,85 + 0,5×1,69) = **1,27**,
   impas turun ke ≈ 44%. Kalau operator minta RR1 ≥ 1, ubah TP1 menjadi 1,3×ATR (RR1 = 1,00).
3. **ATR% harus masuk akal untuk margin.** Rentang kerja 0,25%–1,0%; di atas 1,0% SL 1,3×ATR melebihi 16% margin sehingga
   ukuran posisi harus diturunkan. Koin ATR < 0,25% terlalu lambat untuk target cepat.
4. **Bulatkan ke tick bursa, lalu laporkan persentase SEBENARNYA.** `trunc(level, tickSize)` bisa menggeser level cukup jauh
   pada koin murah/tick kasar (mis. tick 1e-05 pada harga 0,0097). Jangan menulis "SL 0,80%" kalau hasil trunc = 0,88%.
5. **Verifikasi data 3× sebelum dikirim sebagai sinyal.** Ambil candle 3 kali berturut-turut; kalau `close_pos`/wick berubah
   hingga lolos/gagal syarat, pola itu belum matang — jangan entry, tunggu candle tutup.
6. **Zona entry, bukan market di harga berjalan.** Entry di zona `−0,10…−0,45 ATR` dari harga membuat SL lebih tipis dalam $
   dan menghindari mengejar harga (penyebab kerugian "long di puncak / short setelah dump").

## Contoh hitungan nyata (dipakai di panel sinyal)
```
BTC   harga 62.815,6 · ATR 0,46% → SL 63.193,1 · TP1 62.496,2 (RR 0,85) · TP2 62.176,8 (RR 1,69)
MMT   harga 0,2485   · ATR 4,88% → SL 0,23275  · TP1 0,26183 (RR 0,85) · TP2 0,27516 (RR 1,69)
```
ATR% besar (MMT 4,88%) berarti SL dalam $ jauh lebih lebar — kurangi qty, jangan perkecil ATR-nya.

## Kesalahan yang resep ini perbaiki
- SL 0,8% tetap pada koin ber-ATR 1,26% (KGEN) → kena wick, bukan salah arah.
- SL 0,35% pada BTC saat ATR 0,28–0,40% dengan leverage 106× → satu candle normal menghabiskan 39% saldo.
- Menyetel TP 0,4% (8% margin) sehingga RR 0,5 dan menuntut WR 66,7% — angka yang tidak pernah dicapai mesin.
