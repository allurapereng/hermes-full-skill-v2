# Insiden SATS — kerugian 687% margin dalam satu trade

Sumber: `/root/TRADE/uji/paper_state.json` (paper trading /SINYAL), dicatat 20 Nov 2026.

## Data mentah (histori paper)

```json
{"koin":"SATS","arah":"short","lev":20,"margin":15.0,
 "entry":7.449e-09,"exit":1e-08,"sebab":"TP1",
 "gross":-102.7386,"fee":0.3514,"pnl":-103.09,"pct":-687.27}
```

Kejadian serupa sebelumnya: `entry 7.575e-09`, `exit 1e-08`, `pnl -96.39`, `pct -642.58`.

## Anatomi kegagalan

1. Harga SATS berada di orde `1e-8` USDT; tick bursa = `1e-8`.
2. Satu pergeseran tick = `(1e-8 - 7.5e-9) / 7.5e-9` = sekitar **+33%** harga.
3. SL short diletakkan di atas entry dengan jarak ATR (sekitar 0,3% harga = 2,2e-11) - **jauh lebih kecil dari satu tick**.
4. Akibatnya SL tidak pernah bisa tersentuh pada level yang benar; posisi berjalan sampai logika TP dievaluasi pada harga tick berikutnya, dan tercatat sebagai kerugian raksasa.
5. Dampak: saldo paper $200 menjadi $1,27. Satu trade menghapus hampir seluruh modal.

## Perbaikan yang dipasang

| gerbang | aturan |
|---|---|
| harga minimum | tolak `px < 1e-6` |
| urutan sisi | LONG `sl<entry<tp1<tp2`, SHORT `sl>entry>tp1>tp2` |
| jarak SL | `|sl-entry|/entry <= 3%` |
| jaring pengaman | uPnL <= -140% margin -> tutup paksa di harga pasar |

Kode: `/root/TRADE/uji/paper_sinyal.py` (fungsi `buka()` dan `cek_exit()`), `/root/TRADE/uji/sinyal_5.py` (filter koin mikro).

## Pelajaran yang dipaku

- Leverage tinggi + instrumen presisi rendah = kombinasi yang bisa menghapus modal dalam satu langkah, tanpa satu pun aturan strategi dilanggar.
- SL yang **lebih kecil dari ATR** atau **lebih kecil dari satu tick** bukan pelindung, melainkan undangan.
- Setiap kali ada kerugian yang lebih besar dari nilai SL, itu **bug sistem**, bukan keberuntungan pasar - hentikan mesin, cari akarnya.
