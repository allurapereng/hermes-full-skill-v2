# 01 — Mesin skor: rubrik detail & contoh

## Rumus
```
KOMPOSIT = Σ (skor_i × bobot_i) / 2
skor_i ∈ {−2, −1, 0, +1, +2}     Σ bobot = 100     KOMPOSIT ∈ [−100, +100]
```

## Rubrik per lapis (patokan objektif)

### 1) Makro global — bobot 25
| Kondisi | Skor |
|---|---|
| DXY turun + yield riil turun + NASDAQ naik + ekspektasi pelonggaran | **+2** |
| 3 dari 4 searah bullish | +1.5 → dibulatkan **+1** |
| Campuran / data saling bertentangan | **0** |
| 3 dari 4 searah bearish | **−1** |
| DXY naik tajam + yield naik + NASDAQ turun + ekspektasi hawkish | **−2** |

### 2) Struktur harga — bobot 25
| Kondisi | Skor |
|---|---|
| 1W & 1D uptrend (HH/HL), BOS bullish terakhir, harga > EMA200 D | **+2** |
| Uptrend 4H di dalam range 1D, belum BOS 1D | **+1** |
| Range jelas, tidak ada BOS/CHoCH berarti | **0** |
| Downtrend 4H di dalam range 1D | **−1** |
| 1W & 1D downtrend (LH/LL), CHoCH bearish, harga < EMA200 D | **−2** |

### 3) Derivatif — bobot 20
| Kondisi | Skor |
|---|---|
| Funding netral/negatif ringan + OI naik bersama harga + basis sehat | **+2** |
| Funding negatif (short crowded) di area support struktural | **+1** |
| Datar / data tidak konklusif | **0** |
| Funding positif tinggi + OI naik saat harga stagnan | **−1** |
| Funding ekstrem + OI turun + harga breakdown (long flush) | **−2** |

### 4) On-chain & ETF — bobot 15
| Kondisi | Skor |
|---|---|
| ETF inflow kuat beruntun (≥3 hari) + exchange netflow keluar + stablecoin supply naik | **+2** |
| Inflow moderat / salah satu positif | **+1** |
| Datar | **0** |
| Outflow / stablecoin menyusut | **−1** |
| Outflow beruntun + exchange inflow besar | **−2** |

### 5) Sentimen & positioning — bobot 10 (kontrarian di ekstrem)
| Kondisi | Skor |
|---|---|
| Fear ekstrem **tetapi** support struktural bertahan | **+2** |
| Fear netral-rendah | **+1** |
| Netral | **0** |
| Greed tinggi | **−1** |
| Greed ekstrem + funding ekstrem + euforia sosial | **−2** |

### 6) Timing & event — bobot 5
| Kondisi | Skor |
|---|---|
| Tidak ada event besar < 48 jam, sesi likuiditas mendukung arah | **+2** |
| Event baru lewat, kondisi normal | **+1** |
| Netral | **0** |
| Event besar < 24 jam (CPI/FOMC/ETF decision) | **−1** |
| Event besar < 6 jam atau risiko ekor (hack/regulasi mendadak) | **−2** |

## Contoh perhitungan
| Lapis | Skor | Bobot | Kontribusi |
|---|---|---|---|
| Makro | +2 | 25 | +50 |
| Struktur | +1 | 25 | +25 |
| Derivatif | −1 | 20 | −20 |
| On-chain/ETF | 0 | 15 | 0 |
| Sentimen | +1 | 10 | +10 |
| Timing | −1 | 5 | −5 |
| **Jumlah** | | 100 | **+60** |

`KOMPOSIT = 60 / 2 = +30` → label **Bullish**, keyakinan: makro & struktur searah, derivatif & timing tidak → **2–3/4 inti** → **55–65%**.

## Aturan pengamanan skor
- Satu lapis hanya boleh diskor setelah ada **bukti minimal satu angka** (level, %, rasio, tanggal).
- Jangan memberi ±2 pada lapis yang datanya tidak lengkap; beri 0 dan tulis "data kurang".
- Skor harus konsisten antar hari: simpan di `laporan/` agar bisa diaudit.
