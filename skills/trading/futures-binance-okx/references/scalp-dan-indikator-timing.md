# SCALP CEPAT + INDIKATOR TIMING (masuk/keluar)

Dipakai saat operator minta "ambil profit $5–10 lalu keluar, cari koin lain" tanpa mengubah SL.

## 1. Rumus inti

```
sl_harga  = sl_pct_margin / leverage              # 25% / 20x = 1,25%
TP_harga  = RR × sl_harga                         # RR 0,4 → 0,5%
notional  = margin × leverage                     # 100 × 20 = 2.000
fee_trade = notional × fee_taker × 2              # 2.000 × 0,0005 × 2 = $2
target_$  = notional × TP_harga − fee_trade        # 2.000 × 0,005 − 2 = $8 net
f_R       = leverage × (fee_in + fee_out) / sl_pct_margin   # 20 × 0,001 / 0,25 = 0,08R
W_BE      = (1 + f_R) / (1 + RR)
```

## 2. Tabel kompromi RR ↔ win rate minimum (f = 0,08R)

| RR (TP/SL) | TP harga | target net (margin 100, lev 20) | W_BE |
|---|---|---|---|
| 0,4 | 0,50% | ~$8 | **77,1%** |
| 0,5 | 0,63% | ~$10,5 | 72,0% |
| 1,0 | 1,25% | ~$23 | 54,0% |
| 2,0 | 2,50% | ~$48 | 36,0% |
| 3,0 | 3,75% | ~$73 | 27,0% |

Kalau operator meminta profit cepat, sampaikan angka 77% itu **sebelum** hasil uji dibaca; kalau tidak, dia akan
menyimpulkan strateginya buruk padahal matematikanya memang menuntut win rate tinggi.

## 3. Mekanisme keluar cepat (selain TP)

| Mekanisme | Parameter awal | Kenapa |
|---|---|---|
| TRAIL | aktif di +0,25R, keluar bila mundur 0,12R dari `max_r` | mengunci profit kecil tanpa menunggu TP |
| TIME-STOP PROFIT | umur ≥ 30 menit & upnl > 0 | modal berputar, tidak menunggu berjam-jam |
| TIME-STOP PAKSA | umur ≥ 45 menit | membebaskan margin untuk kandidat berikutnya |

Urutan evaluasi wajib: **SL → TP → TRAIL → TIME-STOP PROFIT → TIME-STOP PAKSA**. Kalau time-stop diletakkan di atas SL,
posisi merah akan tercatat "time-stop" dan analisis sebab jadi tidak bisa dipercaya.

Perubahan aturan TP harus menormalkan posisi lama:
```python
for pos in s["open"]:
    if pos.get("tp_ver") != 2:
        e = pos["entry"]
        pos["tp"] = e * (1 + TP_PCT) if pos["side"] == "long" else e * (1 - TP_PCT)
        pos["tp_ver"] = 2
```

## 4. Indikator timing (kolom Kapan MASUK / Kapan KELUAR)

### Supertrend (ATR 10, mult 3)
```python
tr tiap bar → ATR rolling (mean sederhana/EMA)
finalUpper = hl2 + 3×ATR ; finalLower = hl2 − 3×ATR
flip: close > finalUpper → arah +1 ; close < finalLower → arah −1
```
Sinyal: searah posisi = masuk; flip = keluar. **Jangan** memakai `mid=(high+low)/2` sebagai pengganti band — itu
bukan Supertrend dan bisa memberi arah berlawanan pada tren yang jelas.

### StochRSI (14,3,3)
RSI rolling 14 → normalisasi ke 0–100 dalam window 14 → haluskan %K(3) dan %D(3).
- Long masuk: `k_prev ≤ d_prev` dan `k > d` dengan `k < 45`
- Short masuk: `k_prev ≥ d_prev` dan `k < d` dengan `k > 55`
- Keluar: `k > 85` (long) / `k < 15` (short), atau cross balik dari area jenuh.

### Bollinger (20, 2σ)
`pctb = (price − lower)/(upper − lower)` · `width = (upper − lower)/mid × 100`.
- Masuk: `width < 1,2%` (squeeze → ekspansi)
- Keluar: `pctb > 0,95` (long) / `< 0,05` (short)

### VWAP 24 jam
`Σ(typical × volume)/Σ(volume)` atas 6 candle 4H. Harga di atas VWAP = sisi long, di bawah = sisi short; tembus balik = keluar.

## 5. Contoh keluaran nyata (satu koin)

```
SHORT BTC | ST −1 | Stoch k 49,8 | BB%B 0,095 | VWAP bawah
MASUK : harga < VWAP24 · Supertrend searah
KELUAR: SL/TP tersentuh
```
Arti: momentum searah, belum ada sinyal jenuh → biarkan berjalan sampai TP scalp (0,4R) atau trail.

## 6. Verifikasi
1. Hitung ulang `target_$` dari angka panel; harus sama dengan `metrics.target_usd`.
2. Pastikan `sl_pct`, `tp_pct`, dan `wbe_pct` muncul di header uji (bukan hanya di config).
3. Uji satu trade: biarkan kena TRAIL, cek `sebab` di histori memuat `TRAIL (puncak xR)` dan `r` ≈ puncak − gap.
4. Cek dua kolom target di tabel rekomendasi (swing 2R vs scalp 0,4R) — kalau hanya satu, engine dan UI tidak sinkron.

## 7. Guard masuk dari kekalahan nyata + lantai TP

Guard ini lahir dari trade yang benar-benar rugi (short di RSI rendah, short melawan VWAP, skor koin rendah).
Terapkan di **engine dan screener sekaligus**; kalau hanya di engine, tabel rekomendasi akan menampilkan koin
"layak" yang tidak pernah dieksekusi.

| Guard | Aturan | Bukti yang memunculkannya |
|---|---|---|
| RSI short | tolak bila RSI < 35 | short di RSI 24–38: satu SL penuh (−1,08R), satu −0,89R berjalan |
| StochRSI short | tolak bila k < 25 | sama: menjual tepat di lantai jenuh jual |
| RSI long | tolak bila RSI > 65 | long di puncak jenuh beli = kebalikannya |
| StochRSI long | tolak bila k > 75 | — |
| VWAP24 | short hanya bila harga < VWAP, long hanya bila > VWAP | dua short saat harga di atas VWAP: −0,89R dan −0,43R |
| Skor koin | minimum 45 untuk scalping | skor −40 dan −27,5 masuk: −0,93R dan −0,43R |
| Time-stop | hijau ≤20 mnt, paksa ≤30 mnt | 45 mnt memotong posisi di −0,93R tanpa pernah hijau |

Konsekuensi yang harus diterima dan ditampilkan: **0 kandidat** di sebagian besar waktu. Itu benar; menurunkan guard
agar "ada sinyal" adalah cara tercepat mengubah uji menjadi merah.

### Lantai TP (TP cepat tidak boleh < 5% MARGIN)
```python
rr_eff = max(cfg["rr"], cfg["tp_min_margin_pct"] / cfg["sl_pct_margin"])  # max(rr, 0,05/0,25 = 0,2)
TP_PCT = (cfg["sl_pct_margin"] / cfg["leverage"]) * rr_eff
```
- Uji lantai dengan menurunkan `rr` ke 0,15 → `rr_eff` harus naik ke 0,2, bukan tetap 0,15.
- Tampilkan TP sebagai **% margin + $ net** (`TP 10% margin ≈ $8 net`), bukan hanya `0,5% harga`; operator membaca
  "%" sebagai persen margin dan akan mengira 0,5% itu terlalu kecil.
- `tp_min_margin_pct` disimpan di config dan ikut ditampilkan di header panel supaya aturan ini tidak hilang
  saat parameter lain diubah dari web.
