# SKILL: regime-filter
Tujuan: bot hanya trading saat kondisi cocok. Ini penyumbang profit terbesar kedua
setelah manajemen biaya.

## 1. KLASIFIKASI REJIM (hitung tiap 4 jam)
Gunakan pada BTC dan simbol target:
- **Tren naik**: EMA50 > EMA200 pada 4H + slope EMA50 positif + ADX(14) > 22 + harga di atas VWAP mingguan
- **Tren turun**: kebalikannya
- **Range**: ADX < 20 dan lebar BB < persentil 30 (30 hari)
- **Ekspansi volatilitas**: BB width > persentil 85 atau ATR > persentil 90
- **Chop/kacau**: ADX 20–22 dan ATR naik-turun tanpa arah

## 2. PEMETAAN STRATEGI KE REJIM
| Rejim | Strategi aktif | Matikan |
|---|---|---|
| Tren naik/turun | breakout retest, pullback EMA, FVG | range fade |
| Range | range fade, VWAP reversion, funding fade | breakout |
| Ekspansi | momentum continuation, ATR trailing | mean reversion |
| Chop | semua size 50% atau flat | — |

## 3. FILTER LIKUIDITAS SIMBOL
Syarat lolos sebelum masuk watchlist:
- volume 24 jam > 50 juta USD (BTC/ETH dikecualikan dari syarat ini tentu saja, justru jadi basis)
- spread < 0,05%
- kedalaman buku pada 0,1% dari mid > 20 × size order kita
- tidak ada jadwal token unlock/listing/delisting dalam 24 jam
- funding belum ekstrem > persentil 97

## 4. FILTER WAKTU
- Jam ramai: sesi London dan New York (14:00–23:00 WIB) → prioritas.
- Jam sepi: Asia dini hari → size 70%.
- Blackout: 15 menit sebelum dan sesudah CPI, FOMC, NFP, rilis ETF besar.
- Akhir pekan: size 50%, hindari posisi besar melawan tren.

## 5. KUALITAS SETUP (skor 0–10, minimum 7 untuk eksekusi)
+2 lokasi di level struktural HTF
+2 ada sweep likuiditas / failed breakout
+1 ada CHoCH konfirmasi LTF
+1 ada FVG/OB sebagai zona masuk
+1 volume mendukung
+1 rejim searah
+1 RR ≥ 2 setelah biaya
+1 tidak ada event dalam 24 jam
-3 bila melawan tren BTC
-2 bila entry > 0,5 ATR dari zona ideal
-2 bila funding melawan arah posisi kita

## 6. ATURAN PENOLAKAN OTOMATIS
- Tidak lulus skor 7 → SKIP tanpa penyesalan.
- Simbol masuk watchlist tapi setup tidak ada 24 jam → keluarkan, ganti.
- BTC CHoCH melawan bias → semua posisi alt diperiksa ulang.
