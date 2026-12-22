## Entry di PUNCAK / DASAR (pelajaran operator — WAJIB)
1. **SHORT hanya boleh di puncak**: harga harus **0 ≤ jarak ≤ 0,25%** di bawah *swing high* 15M. Jarak negatif (harga sudah menembus puncak) = breakout, dilarang. LONG kebalikannya terhadap *swing low* (0 ≤ jarak ≤ 0,25%).
2. **Puncak = fractal swing high 5-candle** (high[i] > high[i±1] dan ≥ high[i±2]), dicari mundur maks 30 candle, fallback `max(high[-5:])`. Bukan sekadar high 3 candle — itu terlalu sering berada di tengah gerakan.
3. **SL diletakkan di puncak**, bukan 1,3% dari entry: `SL_short = high_candle + 0,05–0,10 × ATR`, `SL_long = low_candle − 0,05–0,10 × ATR` (bulatkan ke `tickSize`). Efeknya risiko turun jadi ±0,1–0,4% harga ($0,35–1,20 pada notional $300) sementara TP 8% margin tetap → RR membaik (terukur 1:3,5 pada satu kasus).
4. **Jalur PUNCAK bukan pengganti pola**: posisi di titik pembalikan boleh melewati trigger FADE (ambang turun ke **55**, tier `puncak`), tetapi **`pola_short.sah` tetap wajib untuk semua SHORT**. Puncak tanpa pola = tidak entry.
5. Implementasi: `futures_scan.py` mengisi `zona = {high15, low15, dist_high_pct, dist_low_pct}`; `auto_uji.kandidat()` memfilter `0 ≤ dist ≤ 0,25`, menurunkan ambang bila `_puncak`, dan `buka()` memakai `zona` untuk SL.
6. Konsekuensi yang harus dijelaskan ke operator: filter ini membuat bot **sering kosong** (hanya belasan koin dari ~96 yang berada di puncak) — kosong karena menunggu puncak itu benar, bukan bot rusak.

