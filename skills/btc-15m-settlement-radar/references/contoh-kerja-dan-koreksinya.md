## Contoh kerja — DAN KOREKSINYA

Window 14:00-15:00 UTC, K = 96.412,50, `sigma_m` = 0,00042, `sigma_h` = 0,00042·√60 = 0,0032533, sesi US cash (×1,00).

Tabel asli kiriman user memakai `mu` yang BERBEDA tiap slot (mu implisit: T+15 +0,000202 · T+30 +0,000402 · T+45 +0,000197 · T+55 -0,000004). Dengan `mu` konsisten +0,0004:

| Slot | Spot | tau | sigma_h·√tau | z (konsisten) | P_UP | z (tabel asli) | P_UP (tabel asli) |
|---|---|---|---|---|---|---|---|
| T+15 | 96.502,00 | 0,75 | 0,0028174 | **0,436** | **66,9%** | 0,383 | 64,9% |
| T+30 | 96.489,20 | 0,50 | 0,0023004 | 0,433 | 66,7% | 0,433 | 66,7% |
| T+45 | 96.492,00 | 0,25 | 0,0016267 | **0,568** | **71,5%** | 0,537 | 70,5% |
| T+55 | 96.441,00 | 0,083 | 0,0009373 | **0,351** | **63,7%** | 0,315 | 62,3% |

Konsekuensinya: klaim "T+15 → T+30 P_UP naik 1,8 poin walau spot turun $12,80" **gugur** — dengan `mu` konsisten hasilnya −0,1 poin. Yang tetap benar: T+55 NO-EDGE (gap $28,50 versus gerak 1-menit khas $40,51), dan `sigma_h·√tau` memang menyusut lebih cepat dari jarak. Verifikasi ulang: `python3 scripts/hitung.py`.

