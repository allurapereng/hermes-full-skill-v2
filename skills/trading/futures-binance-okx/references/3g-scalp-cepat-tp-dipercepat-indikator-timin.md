# 3g. SCALP CEPAT (TP dipercepat) + indikator timing masuk/keluar

## 3g. SCALP CEPAT (TP dipercepat) + indikator timing masuk/keluar
Operator sering minta "ambil profit $5–10 lalu keluar, cari koin lain" tanpa mengubah SL. Terjemahkan ke angka dulu;
jangan menurunkan SL (itu merusak f dan membuat SL acak kena wick).

```
TP_harga = RR × sl_harga            # RR 0,4 × 1,25% = 0,5%
target_$ = notional × TP_harga − (notional × fee × 2)   # 2.000 × 0,5% − 2 = $8 net
f_R      = leverage × (fee_in + fee_out) / sl_pct_margin # 20 × 0,001 / 0,25 = 0,08R
W_BE     = (1 + f_R) / (1 + RR)     # 1,08 / 1,4 = 77,1%
```
**Wajib dilaporkan sebelum operator membaca hasil:** RR < 1 menaikkan win rate minimum secara brutal (2R → 36%,
0,4R → 77%). Tampilkan `winrate minimum` di header panel, dan tawarkan alternatif partial (60% di 0,4R + 40% trailing
ke 1,5R → W_BE ≈ 56%) kalau operator tidak siap dengan angka 77%.

Keluar cepat bukan hanya TP kecil — tanpa tiga ini posisi menggantung dan margin habis:
- **TRAIL**: aktif setelah `+0,25R`; keluar bila harga mundur `0,12R` dari puncak (`max_r` disimpan per posisi).
- **TIME-STOP PROFIT**: umur ≥ 30 menit dan masih hijau → tutup di pasar.
- **TIME-STOP PAKSA**: umur ≥ 45 menit → tutup apa pun, bebaskan margin untuk koin berikutnya.
- Urutan cek: **SL → TP → TRAIL → time-stop**. Menaruh time-stop sebelum SL membuat posisi merah ditutup sebagai
  "time-stop" dan statistik sebab jadi bohong.
- Saat aturan TP berubah, **normalkan TP posisi lama** (tandai `tp_ver=2`, hitung ulang dari `entry`); tanpa itu
  posisi lama tetap menunggu TP 2,5% sementara panel mengklaim 0,5%.

Indikator timing dipakai di kolom **Kapan MASUK** / **Kapan KELUAR**: Supertrend (ATR 10×3), StochRSI (14,3,3),
Bollinger %B + squeeze (20, 2σ), VWAP 24 jam (6 candle 4H), MACD hist. Parameter, sinyal masuk/keluar, dan contoh
keluaran: `references/scalp-dan-indikator-timing.md` §4–5.

Pitfall timing yang sudah menggigit:
- **Supertrend dari `mid = (high+low)/2` bukan Supertrend** — hasilnya arah mengikuti posisi harga terhadap mid, sehingga
  BTC yang jelas turun bisa terbaca `arah=+1`. Pakai band final ATR + aturan flip (`close > finalUpper` → up,
  `close < finalLower` → down) lalu verifikasi satu kasus yang sudah diketahui arahnya.
- **Tabel rekomendasi wajib memuat DUA target**: TP swing (2R) dan TP scalp (0,4R). Satu kolom TP saja membuat operator
  mengira bot akan menunggu 2R padahal engine menutup di 0,4R.
- **StochRSI butuh ≈ n+k+d candle** (14+3+3); pada 120 candle 1H masih cukup, tapi jangan dipakai di TF dengan histori
  lebih pendek — hasilnya `None` dan kolom sinyal kosong tanpa error.

Resep lengkap (rumus, parameter, contoh sinyal, cara uji): `references/scalp-dan-indikator-timing.md`.

