# Pola candle (deskriptif, bukan ramalan)

Satu panggilan saja: `gmgn-cli market kline --chain <c> --address <a> --resolution <res> --raw`
(`sol bsc base eth`). Tidak ada skrip, tidak ada panggilan kedua. Ini **tidak** menjawab
"aman tidak", "siapa holder", "ada narasi tidak".

Contoh: `--chain bsc --address 0xfa8f5e2e1729585bd4aee39f98bcba3a51287777 --resolution 15m --raw`

1. **Normalisasi.** Respons `{"list":[{time,open,high,low,close,volume,amount,source}]}`; semua
   harga/volume **string** → `float()` dulu. Urutkan naik menurut `time` (ms). Buang baris tanpa
   `close/high/low` atau ≤0 (`volume` hilang = 0). `source`/`amount` tak dipakai. **<8 candle
   layak → berhenti** ("candle tidak cukup").
2. **Enam angka, tunjukkan semua.** `trend_up` = mean 9 close terakhir vs mean 21 (tiga nilai:
   atas=`up`, bawah=`down`, **sama=`flat`**) · `slope` = (mean C[-5:] − mean C[-24:-19]) /
   mean C[-24:-19] bila N≥24, jika tidak (C[-1]−C[0])/C[0] · `volatility` = mean 14 bar terakhir
   dari (high−low)/close · `drawdown` = (max high − C[-1]) / max high · `vol_ratio` =
   V[-1] / mean(V[-21:-1]) · `up_from_low` = (C[-1] − min low) / min low.
   Denominator 0 → `n/a`, lewati aturan yang memakainya, sebutkan yang dilewati.
3. **Klasifikasi (menang pertama).** `slope>0.25 & drawdown<0.12` → vertical run-up ·
   `slope>0.08 & drawdown<0.25` → uptrend channel · `drawdown>0.55 & slope<−0.10` → breakdown ·
   `drawdown>0.55 & slope>0.02` → bounce off the lows · `drawdown>0.35 & |slope|<0.08` →
   distribution at highs · `slope<−0.20` → slow bleed · `|slope|<0.05 & volatility<0.05 &
   up_from_low<0.20` → basing at lows · `|slope|<0.08 & volatility>0.08` → wide chop · sisanya →
   bullish/bearish/sideways consolidation menurut `trend_up`.
4. **Skor dari 50**, clamp 0–100: `up` +12 / `down` −12 / `flat` 0 · slope >0.15 +15 /
   0.02–0.15 +6 / <−0.15 −15 / −0.15…−0.02 −6 / ≤0.02 0 · `vol_ratio>3` + candle hijau +8 /
   candle merah −10 · `vol_ratio<0.3` −5 · drawdown >0.60 −15 / 0.30–0.60 −6 / <0.05 +8 ·
   divergensi (N>40, high baru tapi volume 20 bar <70% volume 40 bar sebelumnya) −10.
   Konteks tanpa delta: volatility >0.15 (size down) / <0.02, ≥5 candle hijau (overbought),
   ≥5 merah.
5. **Keluaran**: judul `Price action · <chain> · <address>`, pola + skor, enam angka, bukti
   per item (▲/▼/·), bagian "Not measured". Harga <0.001 dicetak notasi ilmiah dan **disalin dari
   nilai hasil hitung**, jangan diketik ulang dari JSON. Respons kline tak memuat simbol — sebut
   token lewat chain+address, jangan panggil perintah lain hanya untuk nama.

Pola menggambarkan yang sudah terjadi, bukan ramalan.
