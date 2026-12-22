# Multi-timeframe (acuan entry) — skor terpisah dari mesin 6 lapis

## Multi-timeframe (acuan entry) — skor terpisah dari mesin 6 lapis

Mesin 6 lapis menjawab "arah BTC"; multi-TF menjawab "entry di mana, pada TF apa". Jangan campur keduanya:
komposit 6 lapis butuh data makro/on-chain, sedangkan tiap TF dinilai mandiri dari harga saja.

| Komponen | Bobot | Isi |
|---|---|---|
| Struktur | 35 | HH/HL vs LH/LL + BOS/CHoCH pada TF itu |
| EMA | 25 | posisi harga vs EMA20/50/200 (selaras = ±2) |
| Momentum | 20 | RSI14, MACD hist, volume relatif 20 bar |
| Posisi range | 10 | posisi dalam range 120 bar (discount/premium) |
| Funding | 10 | funding ekstrem = risiko squeeze, bukan arah |

`komposit_TF = Σ(skor_komponen × bobot)/2` → label memakai peta komposit yang sama. Zona entry = Fibo 0,382–0,618
dari range TF; target = swing range + ekstensi 0,27.

**Konfluensi (dipakai sebagai instruksi, bukan hiasan):** ketiga TF searah → `selaras`, entry searah dan tahan
lebih lama; 1D & 4H searah tapi 1H lawan → `pullback`, entry setelah 1H CHoCH balik arah; 4H & 1H lawan 1D →
`konflik TF besar`, size kecil dan target pendek. Selalu tulis **bias dari 1D, pemicu entry dari 1H**.

Kontrak untuk mesin lain (bot futures/auto-uji): sisi entry dihitung `comp = 0,6 × komposit 4H + 0,4 × komposit 1D`,
`|comp| < 10` berarti **tanpa entry**. Pakai angka dari berkas JSON yang sama (`trade_tf.json`) — jangan menghitung
ulang bias di engine, karena dua perhitungan menghasilkan dua arah berbeda di layar yang sama.

Pitfall multi-TF yang sudah menggigit:
- **SL wajib di luar zona entry, bukan hanya di sisi harga sekarang.** Zona entry punya lebar; SL short harus
  > tepi ATAS zona (`max(swing_high, zona_atas + 0,3·ATR)`), SL long < tepi BAWAH. Tanpa penjaga ini, SL short
  bisa muncul DI BAWAH harga dan RR jadi omong kosong.
- **BOS melawan tren bukan pembalikan — itu bounce/pullback.** Kalau harga menembus swing high tapi masih di bawah
  EMA20, beri skor struktur **0** dengan label `BOS naik (di bawah EMA20 — bounce)`. Sebelum aturan ini, satu bounce
  kecil membuat skor 1H melompat dari −37,5 ke +15 (CENDERUNG NAIK) padahal 4H/1D masih SANGAT BEARISH.
- BOS searah tren = konfirmasi (skor tetap ±2); BOS melawan tren tapi sudah melewati EMA20 = range (±1), bukan ±2.
- **Jangan bulatkan harga dengan desimal tetap di mesin multi-TF.** `round(px, 1)` benar untuk BTC (64930,9) tapi
  menghancurkan koin di bawah $1: ASTER 0,535 menjadi 0,6 sehingga zona entry/target/invalidasi tidak berguna
  (dua angka sama, RR tak bisa dihitung). Pakai presisi adaptif: `float(f"{x:.6g}")` (6 angka penting) untuk semua
  harga — swing, EMA, ATR, zona, target — dan biarkan indikator persen/rasio tetap `round(..., 1-2)`.
- **Ambil 400 candle per TF, bukan 200.** Dengan 200 candle EMA200 di 1H/4H tidak terhitung, komponen EMA jatuh ke
  cabang cadangan (EMA20/50 saja), dan skor 1H tidak sebanding dengan 4H/1D — konfluensi jadi palsu karena tiap TF
  dinilai dengan aturan berbeda.
- **Funding sama untuk semua TF.** Jangan biarkan komponen funding (bobot 10) dihitung tiga kali lalu dianggap tiga
  bukti independen: itu satu kondisi pasar. Sebut sekali sebagai konteks, dan jangan menaikkan keyakinan hanya karena
  "ketiga TF setuju" bila kesepakatannya berasal dari komponen yang sama.

