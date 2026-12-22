# Audit ledger: mencari sebab kalah sebelum mengubah strategi

Jangan menebak kenapa bot rugi, dan jangan langsung mengganti strategi. Baca ledger trade yang sudah ditutup,
kelompokkan, lalu ubah HANYA parameter yang dituduh oleh angka.

## Bentuk data yang biasanya sudah ada

`paper_state.json` / ledger JSONL dengan field per trade:
`koin`, `arah`, `lev`, `margin`, `entry`, `exit`, **`sebab`**, `gross`, `fee`, `pnl`, `pct`, `keyakinan`, `tutup`.

`sebab` (alasan exit) adalah kunci utama. Kalau field ini tidak ada, tambahkan dulu di engine — tanpa itu
audit hanya bisa bilang menang/kalah, tidak bisa bilang KENAPA.

## Prosedur (satu skrip, lima tabel)

```python
import json, collections
h = json.load(open('paper_state.json')).get('histori') or []
P = lambda x: float(x.get('pnl') or 0)

for nama, kunci in (("SEBAB", "sebab"), ("ARAH", "arah"), ("KOIN", "koin")):
    agg = collections.defaultdict(lambda: [0, 0.0, 0])
    for x in h:
        k = str(x.get(kunci)); agg[k][0] += 1; agg[k][1] += P(x); agg[k][2] += P(x) > 0
    print(nama, sorted(((k, n, round(s, 2), w) for k, (n, s, w) in agg.items()), key=lambda r: r[2]))

gross = sum(float(x.get('gross') or 0) for x in h)
fee   = sum(float(x.get('fee') or 0) for x in h)
print("gross", round(gross,2), "fee", round(fee,2), "fee/gross %", round(100*fee/max(0.01, abs(gross))))
```

Yang dibaca dari tabel:

| Temuan | Artinya | Ubah apa |
|---|---|---|
| satu `sebab` mendominasi kerugian dengan win-rate ~0 | stop terlalu mepet / entry di titik salah | lebarkan SL (mis. 1,0 → 1,4 × ATR) **atau** perbaiki titik entry — bukan dua-duanya |
| `TP` hampir tidak pernah kena | target terlalu jauh dari volatilitas | dekatkan TP (mis. 3,0 → 1,8 × ATR) sampai RR tetap >1 |
| `time-stop` justru satu-satunya yang profit | pasar memberi gerak lambat; target statis tidak tercapai | jangan pendekkan time-stop; pindahkan sebagian target ke trailing |
| `fee ÷ gross` tinggi (>60 %) | frekuensi terlalu tinggi untuk ukuran target | kurangi jumlah posisi bersamaan dan/atau jumlah entry per jam; fee adalah biaya pasti, target tidak |
| band `keyakinan` tertinggi justru rugi | skor keyakinan tidak prediktif | jangan pakai skor sebagai gerbang; pakai syarat pasar (ATR, lokasi range, tren TF) |
| beberapa koin menyumbang hampir semua kerugian | karakter koin (volatil/illikuid) tidak cocok dengan parameter | blokir koin itu untuk sementara, atau naikkan syarat ATR-nya |

Aturan: **satu perubahan parameter per siklus**, lalu ukur ulang setelah ≥20 trade baru. Mengubah SL dan TP
sekaligus membuat kau tidak bisa menahu mana yang memperbaiki.

## Reset yang bisa dipertanggungjawabkan

Sebelum mengubah parameter: arsipkan state, jangan hapus.

```bash
ST=$(date +%Y%m%d-%H%M%S); mkdir -p arsip-reset-$ST && cp paper_state.json arsip-reset-$ST/
# tulis state baru: modal sama, saldo = modal, posisi/histori kosong, catatan sebab reset
# tulis RESET-SEJAK.json {ms: <now>} supaya statistik uang asli hanya menghitung transaksi setelah stempel
```

Ledger lama tetap ada di arsip → perbandingan "sebelum vs sesudah" masih bisa dihitung, dan operator tidak
kehilangan bukti. Jangan pernah mereset tanpa arsip.

## Jebakan

- **Nama field ditebak, bukan dibaca.** Ledger bisa memakai `koin/arah/sebab/pnl/tutup`, bukan `symbol/side/reason`.
  Cetak `list(h[0].keys())` lebih dulu; audit yang membaca kunci salah menghasilkan tabel kosong dan kesimpulan
  "tidak ada masalah" yang keliru.
- **Menyimpulkan dari WR saja.** WR 37 % bisa tetap profit kalau rata-rata menang jauh lebih besar; sebaliknya
  WR 70 % bisa rugi karena fee. Selalu tampilkan `net`, `fee/gross`, dan distribusi `sebab` bersamaan.
- **Mengubah strategi padahal masalahnya di eksekusi.** Kalau `SL` kena 26 dari 51 trade, kecurigaan pertama adalah
  jarak stop dan titik entry, bukan logika sinyalnya.
