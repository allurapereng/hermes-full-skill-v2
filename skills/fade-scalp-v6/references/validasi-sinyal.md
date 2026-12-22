# Validasi akurasi sinyal (sebelum sinyal dipercaya)

Tujuan: mengubah "analisa" dari opini menjadi angka yang bisa diuji ulang. Jalankan setiap kali sinyal diubah,
dan setiap kali operator mempertanyakan konsistensi.

## Resep backtest
1. Ambil candle historis dari bursa sumber (OKX `history-candles`, 100 per halaman, gabung beberapa halaman,
   urutkan naik berdasarkan timestamp). 300–400 candle sudah cukup untuk gambaran kasar.
2. Untuk setiap bar ke-i (mulai setelah 120 bar agar indikator matang), hitung skor sinyal **hanya dari data
   sampai bar i** (tidak boleh melihat masa depan).
3. Abaikan sinyal lemah (`|skor| < 20`). Entry di `close[i]`, arah = tanda skor.
4. Simulasikan TP `+0,5%` dan SL `−0,8%` (rasio margin 8%:16% pada 20×) maksimum 24 bar ke depan.
   Bar yang menyentuh SL lebih dulu = kalah; TP lebih dulu = menang; tidak keduanya = netral.
5. Hitung `winrate = TP / n` dan `wr_tp_sl = TP / (TP+SL)`.

## Titik impas yang wajib disebut
`WR_impas = SL% / (TP% + SL%)` → untuk TP 0,5% vs SL 0,8% = **61,5%**.
Winrate di bawah angka ini = sinyal rugi walau terlihat "sering benar".

## Hasil pengukuran acuan (sinyal BENTUK: EMA20/50 + RSI + MACD + Supertrend + VWAP24 + Bollinger %B)
| Instrumen | TF | Sinyal | TP | SL | Winrate | Putusan |
|---|---|---|---|---|---|---|
| BTC | 15M | 218 | 111 | 107 | 50,9% | di bawah impas → jangan jadi dasar arah |
| BTC | 1H | 204 | 132 | 55 | 64,7% | layak sebagai dasar arah |
| ASTER | 15M | 219 | 129 | 90 | 58,9% | di bawah impas |
| ASTER | 1H | 215 | 132 | 83 | 61,4% | tepat di impas, butuh filter tambahan |

Kesimpulan operasional: **arah dari 1H/4H, pemicu dari 15M**. Ini bukan preferensi gaya, ini konsekuensi angka.

## Perbandingan varian filter (cara menaikkan winrate dengan bukti)

Aturan main pengujian: SL/TP, horizon, dan daftar koin **harus sama** di semua varian; yang berubah hanya syarat masuk.
Tanpa itu perbandingan tidak sah. Uji beberapa varian sekaligus lalu pilih WR tertinggi dengan `n` yang masih layak.

| Varian | Syarat tambahan | n | TP | SL | Winrate |
|---|---|---|---|---|---|
| V0 | (dasar: EMA13/35 + harga vs EMA13 + slope) | 3513 | 1844 | 1669 | 52,5% |
| V1 | + arah 1H searah | 2254 | 1245 | 1009 | 55,2% |
| V2 | + ADX ≥ 22 | 1841 | 1030 | 811 | 55,9% |
| V3 | + harga di sisi VWAP yang benar | 3173 | 1663 | 1510 | 52,4% |
| V4 | + 1H **dan** ADX ≥ 22 **dan** VWAP | 1342 | 803 | 539 | **59,8%** |
| V5 | V4 + tolak %B ekstrem (long >0,9 / short <0,1) | 945 | 565 | 380 | 59,8% |

Bacaan yang wajib diingat:
- **Filter tunggal hampir tidak menolong** (V3 bahkan lebih buruk dari V0). Yang menaikkan WR adalah **kombinasi**
  1H searah + ADX ≥ 22 + sisi VWAP: 52,5% → 59,8%.
- **V5 tidak menambah WR**, hanya memotong jumlah sinyal 30%. Jangan menambah filter yang tidak membayar dirinya.
- Definisi tiap syarat, supaya bisa direproduksi: `h1` = EMA20 vs EMA50 pada close 1H (proxy: resample 4×15M),
  `adx` = ADX(14) pada TF entry, `vwap` = VWAP 96 candle 15M dan harga harus di sisi arah trade,
  `bb` = Bollinger %B(20) untuk menolak entry di ujung band.
- **EV per trade** = `WR × TP − (1−WR) × SL` dalam satuan ATR. Pada V4: `0,598×1,1 − 0,402×1,3 = +0,106 ATR`
  (positif tapi tipis). Sampaikan angka ini, bukan hanya "winrate naik".

Pitfall saat memasang filter ke engine:
- Fungsi analisa yang mengembalikan `None` untuk koin tersaring **wajib** dibuang sebelum `sort`, kalau tidak
  `None` masuk daftar dan siklus mati dengan `'NoneType' object is not subscriptable`. Gejalanya menipu: proses PM2
  tetap `online`, tetapi berkas JSON berhenti diperbarui dan semua orang mengira sinyalnya yang macet.
- Filter yang terlalu ketat membuat daftar kosong. Perluas kolam kandidat (mis. 28 → 45 koin) **sebelum** melonggarkan
  syaratnya — melonggarkan syarat mengembalikan winrate ke bawah impas.

## Cara melaporkan ke operator
- Tulis `n sinyal · TP · SL · winrate` dan `impas 61,5%` berdampingan, lalu nyatakan lulus/gagal.
- Sebut konsekuensi uangnya: 100 trade pada WR 64,7% dengan TP 0,5%/SL 0,8% ≈ **+4,5% margin** — tipis, bisa habis
  oleh 3 kekalahan beruntun. Karena itu sinyal dipakai sebagai filter arah, bukan jaminan per trade.
- Tampilkan angka yang sama di panel (`track_record`) agar operator bisa menilai sendiri tanpa bertanya.
- Jangan menyembunyikan TF yang lemah. Menyebut "15M 50,9%" justru yang membuat kesimpulan dipercaya.
