# 01 — Mekanika futures & semua rumus

## Expectancy (fondasi "anti kalah")
```
E = (W × R_win) − (L × R_loss)      L = 1 − W
```
Contoh: W 40%, RR 1:3 → (0,4×3) − (0,6×1) = **+0,6R per trade**.

## Break-even win rate
```
W_BE = 1 / (1 + RR)
```
| RR | W_BE |
|---|---|
| 1:1 | 50% |
| 1:2 | 33,4% |
| 1:3 | 25% |
| 1:5 | 16,7% |

Kesimpulan: fokus ke **kualitas setup + cut loss disiplin**, bukan menebak benar.

## Position size
```
Size = (Modal × %Risiko) / |P_entry − P_SL|
```
Contoh: modal $1.000, risiko 1% ($10), entry 100, SL 98 → size = 10/2 = **5 unit**.

## Liquidation price (long, approx)
```
P_liq ≈ P_entry × (1 − 1/lev + MMR)
```
MMR = maintenance margin rate (biasanya 0,4–0,5% di kripto, cek exchange). SL harus jauh di atas P_liq — buffer minimal 2–3× jarak SL.

## Target dalam R
```
TargetR = |P_target − P_entry| / |P_entry − P_SL|
```

## Kelly (opsional, agresif)
```
f* = (b·p − q) / b        b = RR, p = win rate, q = 1 − p
```
Gunakan **setengah Kelly**; mayoritas trader sebaiknya tetap 1% risiko tetap.

## Leverage praktis
- Leverage ≠ risiko. Risiko = % modal × jarak SL.
- Aturan: `SL% × leverage ≤ 20–30%` dari margin posisi.
- Swing crypto: **3–5×**. Scalping: 10–20×. Pemula: ≤ 5×, isolated.

## Funding & OI
- Funding dibayar periodik (8 jam umum; 4/1 jam di beberapa exchange).
- Funding positif ekstrem + harga sideways = long crowded → risiko long squeeze.
- OI naik + harga naik = uang baru masuk (tren sehat). OI naik + harga turun = short baru masuk.
- OI turun saat harga naik = short covering (tren rapuh).

## Mark vs Last
Likuidasi dihitung dari **mark price**. Wick panjang bisa menyentuh SL walau last price tidak. Selalu pakai SL, jangan mengandalkan "harga akan balik".
