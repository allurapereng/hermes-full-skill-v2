# Entry FADE (mean-reversion) vs chasing — rumus dan jebakannya

Dipakai saat operator minta "masuk lebih cepat": SHORT ketika harga sedang naik tinggi, LONG ketika harga sedang
rendah. Bukan menunggu konfirmasi pembalikan (itu masuk setelah pergerakan terjadi = chasing, dan selalu terlambat
satu langkah).

## 1. Rumus pemicu (15M)

```
stretch_short = RSI15 >= 60  OR  Stoch15 >= 75  OR  BB%B >= 0,90  OR  move8 >= +stretch_min_atr
stretch_long  = RSI15 <= 40  OR  Stoch15 <= 25  OR  BB%B <= 0,10  OR  move8 <= -stretch_min_atr

move8 = (close_now - close[-9]) / ATR(15m)     # dorongan 8 candle dalam satuan ATR
```

- `stretch_min_atr` **dibaca dari berkas ilmu** (default 1,2; naik 0,2 tiap kali bucket dorongan < 0,5 ATR terbukti
  kalah, maksimum 2,0). Ini yang membuat rumus berubah karena hasil trade.
- Arah (long/short) tetap dari bias BTC 4H+1D dan skor koin — FADE menentukan *kapan*, bukan *ke mana*.
- Filter kualitas: SuperTrend 1H searah. Tanpa filter ini, uji lapangan menghasilkan WR 20% dan equity −19,3%.

## 2. Angka acuan (margin $60, lev 20×, SL 25% margin)

| Item | Nilai |
|---|---|
| SL harga | 1,25% |
| TP (RR 0,5) | 0,625% harga = 12,5% margin |
| Notional | $1.200 |
| Net per TP | ± $6,3 (fee $1,2) |
| f_R | 0,08R |
| W_BE | 72% |
| Risiko 5 posisi | $75 = 15% equity |

## 3. Jebakan

1. **Fade di tren yang sangat kuat = melawan kereta.** Stretch 15M hanya valid bila tren besar (4H/1D) masih searah;
   kalau 4H sudah berbalik, FADE berubah jadi counter-trend penuh dan SL cepat kena.
2. **Dorongan < 0,5 ATR bukan rally**, hanya noise. Bucket ini harus otomatis menaikkan `stretch_min_atr`.
3. **TP kecil + SL lebar = W_BE tinggi.** RR 0,5 → 72%, RR 0,4 → 77%. Sampaikan angka ini sebelum operator membaca
   hasil; jangan menutupi dengan "win rate bagus" dari beberapa trade awal.
4. **Jangan memakai cross turun dari puncak sebagai pemicu short.** Itu definisi "sudah berjalan". Pemicu harus
   kondisi stretch (jenuh/ekstrem), bukan konfirmasi pembalikan.
5. **Normalisasi TP posisi lama** saat RR berubah (tandai versi), kalau tidak panel menampilkan target baru sementara
   posisi masih menunggu target lama.

## 4. Verifikasi bahwa FADE benar-benar dipakai

- Kolom "Kapan MASUK" di tabel rekomendasi harus menampilkan status stretch per koin (`SHORT saat rally · RSI15 … ·
  Stoch … · +x ATR`), hijau bila siap, abu-abu bila belum.
- Setelah entry, posisi baru seharusnya langsung bergerak searah (mis. short → uPnL positif kecil). Kalau semua posisi
  langsung merah, berarti entry masih chasing atau arah bias salah — periksa `move_atr` saat entry.
