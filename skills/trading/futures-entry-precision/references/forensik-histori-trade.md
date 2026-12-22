# Forensik histori trade — menemukan sumber kerugian dari data, bukan dari perasaan

Dipakai sebelum mengubah parameter apa pun. Semua angka di bawah berasal dari pembukuan paper satu sesi
(52 transaksi tutup, margin $30, leverage 20×, fee taker 0,05%/sisi) dan sengaja ditampilkan sebagai contoh
cara membaca keluaran.

## 1. Dua angka pertama yang wajib dihitung

```python
import json, collections
d = json.load(open('<state>.json')); h = d['histori']
print('transaksi', len(h),
      '· menang', sum(1 for x in h if x['pnl'] > 0),
      '· kalah',  sum(1 for x in h if x['pnl'] <= 0))
print('gross', round(sum(x.get('gross', 0) for x in h), 2),
      '· fee', round(sum(x.get('fee', 0) for x in h), 2),
      '· net', round(sum(x['pnl'] for x in h), 2))
```

Baca hasilnya seperti ini:

| pola | arti | tindakan |
|---|---|---|
| `fee` ≥ 60% dari `gross` | strategi bekerja untuk bursa, bukan untuk kita | perbaiki **struktur exit** (satu TP), bukan menambah filter arah |
| `net` ≈ 0 tapi WR > 50% | menang kecil-kecil, kalah besar, atau fee berlipat | lihat sebaran sebab di §2 |
| `net` negatif dengan WR ≈ impas | TP terlalu dekat | jauhkan TP, jangan rapatkan SL |

Contoh nyata: `gross +24,83 · fee −23,70 · net +1,10` dengan WR 51,9% → masalahnya struktur keluar, bukan arah.

## 2. Kelompokkan per sebab keluar

```python
def kel(h, kunci):
    g = collections.defaultdict(lambda: {'n': 0, 'w': 0, 'p': 0.0})
    for x in h:
        k = kunci(x); g[k]['n'] += 1; g[k]['w'] += 1 if x['pnl'] > 0 else 0; g[k]['p'] += x['pnl']
    return sorted(g.items(), key=lambda kv: kv[1]['p'])

for k, v in kel(h, lambda x: x['sebab']):
    print(f"{k:8s} n={v['n']:3d} WR {v['w']/v['n']*100:5.1f}% PnL {v['p']:+7.2f}")
```

Keluaran contoh dan bacaannya:

```
SL   n=11  WR   0%  −59,53     ← biaya sah; yang dikurangi adalah FREKUENSINYA
BE   n=13  WR   0%   −4,50     ← 13 kali hanya membayar fee → hapus mekanisme BE
TP1  n=21  WR  95%  +38,51
TP2  n= 7  WR 100%  +26,62
```

Aturan: kelompok dengan **WR 0% tapi n besar dan PnL kecil** (di sini `BE`) adalah pemborosan struktural — itu
sinyal paling murah untuk diperbaiki dan paling sering terlewat karena tidak terlihat seperti kerugian.

## 3. Kelompokkan per arah, jam, kelas skor, koin

```python
kel(h, lambda x: x['arah'])                    # long vs short — apakah salah satu sisi menyumbang minus?
kel(h, lambda x: x['tutup'][11:13])            # jam tutup UTC → jam dengan WR 0% diblokir
kel(h, lambda x: '≥60' if (x.get('keyakinan') or 0) >= 60 else ('45-59' if (x.get('keyakinan') or 0) >= 45 else '<45'))
kel(h, lambda x: x['koin'])                    # koin dengan WR ≤40% & n≥2 masuk blocklist
```

Bacaan contoh sesi ini:

- `arah`: long −0,10 / short +1,20 → **bukan** sumbu masalah (jangan sok memperbaiki arah).
- `jam`: 08 UTC −15,94 (WR 0%) · 04 UTC −9,48 (WR 0%) → **blokir jam-jam itu**, bukan sekadar kurangi skor.
- `keyakinan`: `<45` → −9,94 dengan 6 transaksi → **naikkan ambang minimum ke 45**.
- `koin`: PEPE 6 trade WR 33% −7,78 · NOT 8 trade WR 37,5% −1,80 → blocklist sementara.

## 4. Aturan yang keluar dari forensik ini

1. Satu perubahan = satu sebab. Jangan mengubah ambang, jam, dan struktur TP dalam satu tarikan tanpa bisa dipisahkan efeknya.
2. Entry yang **dipaksa** oleh agen sendiri (karena operator minta posisi terbuka) hampir selalu muncul di kelompok
   kelas skor terendah — catat itu sebagai kesalahan proses, bukan kesalahan pasar.
3. Reset pembukuan setelah perbaikan (arsipkan berkas state lama, mulai dari modal awal) supaya efek perbaikan terbaca
   dari sampel bersih; sebutkan bahwa PnL/WR lama **diarsipkan**, bukan dihapus.
4. Tulis hasil forensik ke satu berkas (`findings`/`pelajaran`) dengan angka aslinya — angka itulah yang nanti dipakai
   untuk membuktikan perbaikan berhasil, bukan deskripsi umum seperti "lebih selektif".
