# Pola EMA60 SHORT — patokan operator

Gate tunggal untuk semua entry SHORT. Candle penolakan (wick atas) **hanya sah** bila EMA60 sedang
melengkung turun. Pola ini menggantikan "skor tinggi" sebagai alasan entry.

## Lima syarat keras (`sah`)
| # | Syarat | Ambang |
|---|--------|--------|
| 1 | slope EMA60 turun | `slope = (e60[-1]−e60[-4])/ATR ≤ −0,05` |
| 2 | kurva melengkung turun | `accel = slope − slope_prev ≤ 0` |
| 3 | candle bearish | `close < open` |
| 4 | wick atas | `(high − max(open,close)) / body ≥ 1,5` |
| 5 | posisi & close | `close < EMA60` **dan** `(close − low)/(high − low) ≤ 0,40` |

Skor 0–100 di atas lima syarat: slope +30/+15, close di bawah EMA60 +20, bearish +15,
wick ≥2× +20 (≥1,5× +12), close ≤40% +10, wick menyentuh EMA60 (≤0,60% jarak) +5.
Ambang entry pemantau: **skor ≥80 dan `sah` True**.

## Verifikasi sebelum entry (wajib, 3×)
Ambil ulang `klines(inst, '15m', 120)` tiga kali dan cetak OHLC + `wick`, `close_pos`, `slope`, `accel`,
`sah`. Data harus identik; kalau candle sudah bergeser menjadi bullish (`close > open`) maka `sah` jadi
False dan kandidat **dibatalkan**, bukan dipaksa dengan syarat yang dilonggarkan.

Contoh bukti yang diterima operator (koin likuid, $97 jt/24 jam):
```
O 0,015085 H 0,015157 L 0,015065 C 0,015065  → close_pos 0,00
wick 0,000072 / body 0,000020 = 3,6×
EMA60 0,0153646 (candle 1,95% di bawah) · slope −0,35 ATR
```

## Skrip
- `cari_pola.py` — sapu ticker OKX SWAP (vol ≥ $5 jt) 225 koin, cetak peringkat pola, tulis
  `pola_short.json`. Jalankan setelah mengubah syarat; jangan percaya hasil lama.
- `pemantau_pola.py` — PM2 `pola-watch`, siklus 60 dtk: entry SHORT otomatis (margin $15, lev 20,
  `SL = high + 0,05×ATR`, `TP = 8% margin`) saat ada pola `sah` skor ≥80 dan posisi < 3; daftar
  simbol yang sudah ditembak disimpan di `pola_state.json`; saklar berhenti `POLA-STOP`.

## Kesalahan yang sudah terbukti mahal
- **Slope negatif saja**: EMA masih turun tapi `accel` positif = kurva menekuk naik. Dua posisi
  (TRUTH, RIVER) lolos dengan slope −0,33/−0,11 tetapi accel +0,10/+0,19 → ditutup hampir impas,
  dan operator menyebutnya "kesalahan fatal".
- **Short di candle bullish**: XLM/ARB/FIL di-short saat close 0,73–0,94 range (pantulan) → tiga SL,
  total −$5,50.
- **Short setelah dump** (close di low candle) tanpa menunggu retrace ke EMA: risiko bounce, RR buruk.
  Lebih baik menunggu harga kembali ke sekitar EMA60/wick sebelum entry.
- **Longgar syarat demi mengisi posisi**: dengan lima syarat, pasar sering tidak memberi kandidat.
  Itu jawaban yang benar; menambal dengan ambang lebih rendah mengembalikan kerugian yang sudah dibayar.
