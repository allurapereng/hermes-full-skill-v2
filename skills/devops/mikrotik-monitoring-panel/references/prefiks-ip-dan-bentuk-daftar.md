# Hitungan prefiks & bentuk daftar alamat (permintaan operator)

Dipakai saat operator bertanya "/16 ada berapa IP", meminta daftar subnet, atau merencanakan alokasi alamat
(pool pelanggan, VLAN, blok isolir).

## Rumus & hitungkan dengan alat

- Jumlah alamat = `2^(32 - prefiks)`; host terpakai = jumlah − 2 (network & broadcast).
- Setelah dipecah: jumlah subnet = `2^(prefiks_baru - prefiks_lama)`. **Total alamat tidak bertambah** — hanya
  terbagi, dan itu yang perlu dikatakan supaya operator tidak mengira dapat alamat baru.

| prefiks | netmask | alamat | terpakai | isi /24 |
|---|---|---|---|---|
| /8 | 255.0.0.0 | 16.777.216 | 16.777.214 | 65.536 |
| /16 | 255.255.0.0 | 65.536 | 65.534 | 256 |
| /20 | 255.255.240.0 | 4.096 | 4.094 | 16 |
| /22 | 255.255.252.0 | 1.024 | 1.022 | 4 |
| /24 | 255.255.255.0 | 256 | 254 | 1 |
| /30 | 255.255.255.252 | 4 | 2 | — |

```python
import ipaddress
net = ipaddress.ip_network("192.168.68.0/22")
net.num_addresses, net.netmask, net[0], net[-1]
list(net.subnets(new_prefix=24))     # daftar subnet turunan
```

Selalu hitung lewat tool — jangan mengira-ngira; operator memeriksa angkanya.

## Bentuk daftar yang dipakai operator

- **Satu item per baris, memanjang ke bawah** — bukan susunan berkolom. Bila daftarnya panjang, ikuti
  permintaan terakhir soal nomor urut (pernah minta bernomor, lalu minta nomornya dihilangkan).
- **Batas satu pesan Telegram ±4096 karakter.** 256 baris dengan CIDR (±3,7 ribu karakter) masih muat; format
  berkolom atau berpenjelasan panjang akan terpotong. Bila tidak muat, potong PENJELASANNYA dulu, lalu ringkas
  pemisah (`1:10.10.0.0` tanpa spasi); alternatif terakhir: kirim versi lengkap sebagai berkas `.txt` lewat
  MEDIA sekaligus menampilkan daftarnya di chat.
- Awali daftar dengan baris ringkas: jumlah baris, isi per baris, total, rentang awal-akhir.
- Kalau blok yang ditanya bukan milik operator (blok publik), beri daftarnya — itu informasi publik dan berguna
  untuk perencanaan/firewall — dengan SATU catatan singkat bahwa blok itu bukan miliknya dan bukan untuk
  disapu pakai scanner, lalu tawarkan versi untuk blok miliknya sendiri (pool pelanggan dsb).
