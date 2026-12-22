# Burst limit & rate-limit RouterOS

Dipakai saat menghitung `burst-limit` / `burst-threshold` / `burst-time` / `limit-at`
untuk Queue Simple, Queue Tree, profil PPPoE, atau profil hotspot.

## Rumus

```
burst-threshold = max-limit × threshold%        (klasik 75%)
limit-at        = max-limit × limit-at%         (klasik 12.5% = 1/8)
burst-limit     = max-limit × multiplier        (atau diisi langsung)
burst-time      = durasi bonus × burst-limit ÷ burst-threshold
bonus nyata     = burst-threshold × burst-time ÷ burst-limit
```

`burst-time` WAJIB dibulatkan ke detik bulat (RouterOS hanya menerima integer),
lalu bonus nyata dihitung ulang dari angka bulat itu. Tanpa pembulatan ulang,
halaman menjanjikan durasi yang tidak pernah dipakai router.

## Urutan field `rate-limit` profil PPPoE / hotspot

```
rx[/tx]  [rx-burst[/tx-burst] [rx-thr[/tx-thr] [rx-time[/tx-time] [priority] [rx-min[/tx-min]]]]]
```

- `rx` = **upload** (dari sudut klien), `tx` = **download**. Terbalik dari kebiasaan
  orang menulis "down/up" — salah urutan membuat paket 10/2 jadi 2/10 tanpa error.
- `priority` angka tunggal (1 tertinggi … 8 terendah), bukan pasangan.
- `rate-min` = `limit-at`.

Contoh terverifikasi (5M down / 3M up, burst 8/6, bonus 15 dtk):

```
3M/5M 6M/8M 2250K/3750K 40/32 8 375K/625K
```

Perhatikan `burst-time` juga berpasangan `up/down` = `40/32`, bukan satu angka.

**Selaraskan bentuk string dengan objek sejenis yang SUDAH jalan di router itu, bukan dengan dokumen.**
Objek lama di CCR menulis burst-time sebagai detik telanjang (`… 7500K/7500K 11/14 8 1250K/1250K`) dan router
menerimanya. Sebelum menyebut sebuah `rate-limit` "cacat" — apalagi menghapusnya — ambil dulu satu objek sejenis
yang terbukti jalan sebagai acuan parser versi yang berjalan; rumus/dokumen bisa berbeda dari parser, dan tuduhan
cacat tanpa acuan hanya menghasilkan pembersihan yang salah sasaran.

## Queue Simple vs Queue Tree

```
/queue simple add name=paket-10M target=192.168.10.2/32 \
  max-limit=2M/10M burst-limit=4M/20M burst-threshold=1500K/7500K \
  burst-time=40s/40s limit-at=250K/1250K priority=8/8
```

- Simple queue: semua nilai berpasangan `upload/download`, termasuk `burst-time` (`40s/40s`).
- Queue Tree: satu arah per baris, `burst-time` satu angka, dan WAJIB punya
  packet-mark — tanpa `/ip firewall mangle` queue-nya tidak pernah kena trafik
  (tampak "tidak berfungsi" padahal limit benar).

## Format angka

- RouterOS memakai desimal: `1M` = 1.000.000 bit/dtk, `1K` = 1.000.
- Keluarkan `M` hanya kalau nilainya bulat (`5M`, `20M`); selain itu pakai `K`
  (`3750K`, `625K`). Jangan menulis `3.75M` — parser rate RouterOS mengharapkan
  integer + sufiks.

## Jebakan yang menentukan hasil

1. **Burst hanya memindahkan antrean, bukan menambah bandwidth.** Total burst semua
   pelanggan harus muat di uplink. 340 pelanggan 20 Mbps dengan burst 40 Mbps =
   13,6 Gbps — mustahil. Wajib dipasangkan queue induk (PCQ/queue tree) yang
   membatasi total, dan diukur dulu lewat `/interface/monitor-traffic`.
2. **`burst-limit` harus > `max-limit`** dan **`limit-at` ≤ `burst-threshold`**.
   Melanggar yang pertama = tidak ada bonus sama sekali; melanggar yang kedua =
   router menerima tapi burst tidak pernah efektif. Validasi di UI, jangan biarkan
   operator menempel angka yang diam-diam tidak bekerja.
3. **Multiplier seragam ≠ angka referensi.** Kalkulator publik sering memakai burst
   absolut per arah (mis. 3M→6M dan 5M→8M, rasio 2× dan 1,6×). Kalau operator
   membandingkan dengan alat lama, sediakan mode "burst limit langsung" agar angka
   bisa disamakan; jangan paksa satu multiplier untuk dua arah yang berbeda rasio.
4. **Uji paritas sebelum lapor.** Reproduksi satu kasus yang sudah diketahui
   (5/3, burst 8/6, 15 dtk → `3M/5M 6M/8M 2250K/3750K 40/32 8 375K/625K`) dan
   bandingkan string-nya karakter demi karakter. Selisih sekecil urutan rx/tx
   tidak akan terlihat dari angka di kartu, hanya dari string.

## Batch banyak paket

Untuk daftar paket (`10/2`, `20/5`, `50/10`), hasilkan satu blok `/queue simple`
berisi `add` per baris, dan biarkan `target=<IP-PELANGGAN>` sebagai placeholder —
jangan mengarang IP. Tabel ringkas (max, burst, threshold, burst-time, limit-at,
bonus) memudahkan operator memeriksa sebelum menempel.
