# Verifikasi aritmetika + sumber data

## 1. Hitung ulang tabel contoh (dijalankan 2026-12-14, Python, `math.log` natural)

Input: K = 96.412,50 · `sigma_m` = 0,00042 · `sigma_h` = 0,00042·√60 = 0,0032533 · `mu` = +0,0004 · `Phi` = pendekatan tanh.

| Slot | Spot | tau | sigma_h·√tau | z (mu konsisten) | P_UP | z ditulis | P_UP ditulis |
|---|---|---|---|---|---|---|---|
| T+15 | 96.502,00 | 0,750 | 0,0028174 | 0,436 | 66,9% | 0,383 | 64,9% |
| T+30 | 96.489,20 | 0,500 | 0,0023004 | 0,433 | 66,7% | 0,433 | 66,7% |
| T+45 | 96.492,00 | 0,250 | 0,0016267 | 0,568 | 71,5% | 0,537 | 70,5% |
| T+55 | 96.441,00 | 0,083 | 0,0009373 | 0,351 | 63,7% | 0,315 | 62,3% |

**mu implisit per baris tabel asli:** T+15 +0,000202 · T+30 +0,000402 · T+45 +0,000197 · T+55 -0,000004.
Artinya tabel asli memakai EMPAT nilai drift berbeda dalam satu window, padahal drift diturunkan dari data yang sama. **Aturan yang dipakai skill ini: `mu` dihitung sekali per window, dipakai semua slot.**

**Klaim yang gugur karena koreksi ini:** "T+15 → T+30 P_UP naik 1,8 poin walau spot turun $12,80". Dengan `mu` konsisten: 66,9% → 66,7% = **-0,1 poin**.

**Klaim yang TETAP benar:**
- T+55 NO-EDGE: gap $28,50 < gerak 1-menit khas `sigma_m·S` = $40,51.
- `sigma_h·√tau` menyusut lebih cepat dari jarak saat waktu berjalan (0,0028174 → 0,0023004 → 0,0016267) — inilah alasan jarak yang sama bisa berarti hal berbeda di slot berbeda.
- galat pendekatan tanh `Phi` ~1e-4 (cukup untuk pembulatan sen).

## 2. Sumber data BTC yang TERUKUR hidup dari VPS ini

| Endpoint | Hasil ukur | Pakai untuk |
|---|---|---|
| `www.okx.com/api/v5/market/ticker?instId=BTC-USDT` | 200, `last` = 46.755,9 | spot venue 1 |
| `www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=1m&limit=60` | 200, 60 bar | sigma 1m (60 bar → 59 return) |
| `www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP` | 200, fundingRate = 0,0000389 | suku funding drift |
| `www.okx.com/api/v5/public/open-interest?instType=SWAP&instId=BTC-USDT-SWAP` | 200, oiCcy = 31.859 BTC | suku OI drift |
| `api.coinbase.com/v2/prices/BTC-USD/spot` | 200, 46.713,485 | spot venue 2 (komposit) |
| `api.coinbase.com/v2/exchange-rates?currency=BTC` | 200 | konversi |
| `api.binance.com` / `fapi.binance.com` | **451** restricted | JANGAN dipakai dari IP ini |

**Definisi komposit yang dipakai:** median dari venue yang tersedia (OKX + Coinbase + lainnya). Butuh >=2 venue untuk tier HIGH; dengan 1 venue saja → sebut eksplisit dan turunkan keyakinan.

**Sigma nyata (bukti VOL_FLOOR jarang mengikat):** dari 59 return 1m OKX pada 2026-12-14 → `sigma_m` = 0,0000618–0,000618 (6,18 bps/menit pada jam itu), yaitu 3x di atas `VOL_FLOOR` 2,0 bps/menit.

## 3. Angka contoh yang WAJIB dicek ulang setiap kali mengubah rumus

`python3 scripts/hitung.py --uji` mencetak tabel di atas dan membandingkannya dengan nilai yang tercatat; kalau ada yang bergeser, rumusnya berubah — perbarui dokumen ini, jangan diamkan.
