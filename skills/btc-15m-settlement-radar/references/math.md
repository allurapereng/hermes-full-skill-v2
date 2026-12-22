## Math

Semua logaritma NATURAL. `log()` di banyak kalkulator basis 10 — pakai `ln(x) = log(x)/log(e)` atau langsung `math.log` (Python) / `Math.log` (JS). Kalau salah basis, seluruh z keluar ~2,3x terlalu kecil dan bug-nya senyap.

```
S = spot komposit saat dibaca
K = strike terkunci
d = ln(S / K)
n = sisa menit
tau = max(n / 60, 0.02)              # TAU_FLOOR mencegah menit terakhir meledak
sigma_m = stdev log-return 1m dari 60 bar terakhir
sigma_m = max(sigma_m, 0.00020)      # VOL_FLOOR 2,0 bps/menit, penjaga tape mati
sigma_h = sigma_m * sqrt(60)         # vol terealisasi per jam
```

**Drift** — kecil, dibatasi, tidak boleh menenggelamkan jarak:
```
c = 0.5 * (r15 / sigma_h)
  + 0.3 * (funding_annualized / 0.20)
  + 0.2 * (oi_change_1h / 0.03)
mu = MU_CAP * tanh(c)                # MU_CAP = 0.5 * sigma_h
```
`r15` = return 15 menit terakhir. Funding dalam desimal tahunan (0,20 = ekstrem). OI change sebagai fraksi OI sebelumnya. Kalau funding atau OI hilang, buang suku itu dan **renormalisasi bobot ke 1,0**.

**PENTING (dari verifikasi aritmetika):** `mu` dihitung SEKALI per window dan dipakai untuk SEMUA slot. Jangan biarkan nilai drift berbeda antar slot dalam window yang sama — bukti numeriknya di `references/verifikasi-aritmetika.md`.

**Pelebaran sesi** — kalikan `sigma_h` dengan: US cash 1,00 · London 1,10 · Asia overnight 1,25 · weekend 1,30 · +0,30 tambahan bila ada cetakan makro di dalam window.

**Z dan probabilitas:**
```
z = (d + mu * tau) / (sigma_h * sqrt(tau))
P_UP = Phi(z) = 0.5 * (1 + tanh(0.7988*z*(1 + 0.04417*z*z)))   # galat maks ~1e-4
P_DN = 1 - P_UP
fair_up_cents = round(P_UP * 100)
fair_dn_cents = 100 - fair_up_cents
```
Tunjukkan aritmetikanya dalam satu baris supaya user bisa mengaudit.

**Sizing** (hanya kalau diminta). Kelly biner: `f* = (q - p) / (1 - p)`, `q` = probabilitasmu, `p` = harga yang dibayar. Laporkan **setengah-Kelly** sebagai fraksi bankroll dan sebut bahwa edge hanya sebaik kualitas fill-nya.

