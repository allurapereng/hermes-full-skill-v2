# Ichimoku + TTM Squeeze + TF 5M

Dipakai untuk menambah akurasi arah setelah StochRSI terbukti menyesatkan (sinyal short saat harga sudah dump).

## Ichimoku (bias cloud, hitung di 1H)
```
tenkan = (max(high,9) + min(low,9)) / 2
kijun  = (max(high,26) + min(low,26)) / 2
span_a = (tenkan + kijun) / 2
span_b = (max(high,52) + min(low,52)) / 2
top, bot = max(span_a, span_b), min(span_a, span_b)
posisi = 'atas' bila close > top · 'bawah' bila close < bot · 'dalam' bila di antara
arah   = +1 bila posisi 'atas' DAN tenkan > kijun
         -1 bila posisi 'bawah' DAN tenkan < kijun
          0 selain itu (termasuk harga di dalam cloud)
```
Skor entry: **+15** bila `arah` searah dengan sisi kandidat. Harga di dalam cloud = tidak ada poin (netral, bukan alasan entry).

## TTM Squeeze (kompresi Bollinger vs Keltner, hitung di 4H)
```
bb = Bollinger(20, 2.0) · atr = ATR(14)
on = bb.up < mid + 1.5*atr  AND  bb.lo > mid - 1.5*atr     # pasar terkompresi
momentum = sign(close - (max(close,20) + min(close,20))/2)
```
Skor entry: **+10** bila `on == False` (kompresi sudah rilis) dan `momentum` searah sisi. Saat `on == True`, jangan menambah poin — pasar sedang menyempit, breakout belum tentu searah.

## TF 5M pada analisa BTC
- `multi_tf.py` membangun `(5m, 5M) (15m, 15M) (1H, 1H) (4H, 4H) (1D, 1D)` dan menyimpan `confluence.pemicu_5m`.
- Panel `#tfcard` punya tab 5M; konfluensi memakai 5M sebagai pemicu tercepat, 1H sebagai pemicu, 1D sebagai bias.
- Nilai taktisnya: saat 4H/1D masih bearish tetapi 5M dan 1H sudah berbalik naik, itu tanda pullback berakhir — momen long scalp, bukan sinyal short.

## Jebakan pemasangan
- `multi_tf.py` tidak mewarisi fungsi dari `futures_scan.py`: `bollinger` harus didefinisikan sendiri, kalau tidak setiap TF gagal dengan `name 'bollinger' is not defined` dan JSON hanya berisi `{"tf":..., "error":...}`.
- Setelah mengubah `multi_tf.py`, restart PM2 `trade-live` — dialah yang membangun `trade_tf.json` tiap siklus; menjalankan skrip manual saja akan tertimpa.
- `trade_tf.json` yang sehat memuat 5 kunci TF dan tiap TF punya `indicators`; periksa dengan `json.load(...)['timeframes']['5M']['indicators']` sebelum menyatakan beres.
