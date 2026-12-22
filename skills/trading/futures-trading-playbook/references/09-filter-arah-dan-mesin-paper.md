# Filter arah & mekanisme mesin paper

Dipakai saat membangun/memperbaiki bot futures otomatis (paper dulu). Fokus: memastikan arah entry tidak melawan
pasar, dan mekanisme exit/breaker tidak menciptakan kerugian yang tidak perlu.

## 1. Skor entry berarah (0–100)

TF acuan entry (mis. 15M) paling berat, sisanya pendukung. Ambang 65; kandidat cadangan 58 hanya dipakai bila
sudah idle >2 menit dan **size 60%**.

| Komponen | Poin |
|---|---|
| Komposit TF entry searah (15M: short bila <0, long bila >0) | 30 |
| SuperTrend TF menengah (1H) searah | 20 |
| Struktur/SuperTrend TF besar (4H) searah | 15 |
| Dorongan bertanda ≥1,5 ATR (≥1,0 dapat 8) | 15 |
| Momentum Stoch TF entry berbalik searah | 10 |
| BB%B ekstrem (≥0,90 short / ≤0,10 long) | 5 |
| Volume 24j ≥ $20 jt | 3 |
| Searah bias BTC | 3 |
| Grade A | 2 |

Hard filter (ditolak sebelum skor dihitung — bukan pengurangan poin):

```python
mv = trig.get("move_atr") or 0            # perpindahan 8 candle, satuan ATR TF entry (BERTANDA)
if side == "short" and mv < 0.5:  reject  # short hanya saat harga naik
if side == "long"  and mv > -0.5: reject  # long hanya saat harga turun
if side == "short" and comp_tf_entry > 5:  reject
if side == "long"  and comp_tf_entry < -5: reject
```

Alasan: Stoch/RSI bisa ekstrem saat harga justru sedang dump; tanpa syarat bertanda, bot short setelah dump dan
kena bounce (SL beruntun). Ini kesalahan entry paling mahal yang pernah terukur.

## 2. Exit berlapis

```
SL   : struktural (swing ± 0,5 ATR), batas 0,8–2,0%, fallback 1,3%
TP1  : 1,0R → tutup 50% (fraksi=0.5), lalu SL pindah ke entry (BE)
TP2  : 1,8R (sisa)
Trail: arm 1,2R / gap 0,4R — hanya setelah TP1
Stop : profit 25 mnt bila r_now < 0,25R · paksa 45 mnt
```

Jangan pasang TP2 jauh (2,5R) bersamaan dengan trail rapat: TP2 tak pernah kena, sisa keluar di ~0,5R, dan
posisi menang hanya ~0,95R sementara SL 1,1R → butuh WR >55% hanya untuk impas.

## 3. Sizing

```python
risk_usd = eq * 0.008                      # 0,8% equity
notional = risk_usd / (sl_pct/100)
margin   = clamp(notional/leverage, margin_min, margin_max)
if risk_usd > eq*0.018: margin = eq*0.018/(sl_pct/100)/leverage
```

Leverage 10–20×; margin per trade sesuai permintaan operator. Risiko total = margin×lev×SL% harus tetap < 2% equity
per posisi.

## 4. Circuit breaker idempoten

```python
last = trades[-3:]
if (len(last) == 3 and all(t["pnl_net"] < 0 for t in last)
        and s.get("breaker_at_n") != len(trades)
        and time.time() > s.get("pause_until", 0)):
    s["pause_until"] = time.time() + 10*60
    s["breaker_at_n"] = len(trades)      # kunci: satu rangkaian = satu jeda
```

Tanpa `breaker_at_n`, breaker menyala tiap siklus dan bot berhenti permanen tanpa error di log — gejala yang
sering salah didiagnosis sebagai "tidak ada sinyal".

## 5. Metrik yang jujur

- `wins/losses` = catatan trade (TP1 dan sisa terhitung terpisah).
- `posisi_menang/posisi_kalah` = group by `(symbol, buka)`, jumlahkan `pnl_net`. **Ini yang dipakai menilai strategi.**
- `r` tiap catatan = `pnl_net / risk_usd` posisi.
- Laporkan juga `avg_win`, `avg_loss`, `profit_factor`, `fee_total` — fee sering 15–20% dari gross dan diam-diam
  membalik sistem yang tampak untung.

## 6. Urutan diagnosa saat "rugi terus"

1. Kelompokkan 20–30 trade terakhir per sebab keluar dan per durasi tahan.
2. Cek apakah SL terjadi pada dorongan yang **berlawanan** arah entry (gejala short setelah dump / long setelah pump).
3. Bandingkan avg win vs avg loss; kalau avg win lebih kecil, perbaiki trail/TP sebelum menyentuh filter entry.
4. Baru perketat/melunakkan skor entry. Satu perubahan, ukur 15–25 trade, jangan menumpuk tiga perubahan sekaligus.
