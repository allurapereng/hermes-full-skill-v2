# Hitungan prefiks & bentuk daftar alamat untuk operator jaringan

## Rumus

- Jumlah alamat = `2^(32 - prefiks)`; host yang bisa dipakai = jumlah - 2 (network & broadcast).
- Jumlah subnet setelah pemecahan = `2^(prefiks_baru - prefiks_lama)`.
- Total alamat TIDAK bertambah saat dipecah — hanya terbagi.

| prefiks | netmask | alamat | bisa dipakai | isi /24 |
|---|---|---|---|---|
| /8 | 255.0.0.0 | 16.777.216 | 16.777.214 | 65.536 |
| /16 | 255.255.0.0 | 65.536 | 65.534 | 256 |
| /20 | 255.255.240.0 | 4.096 | 4.094 | 16 |
| /22 | 255.255.252.0 | 1.024 | 1.022 | 4 |
| /24 | 255.255.255.0 | 256 | 254 | 1 |
| /30 | 255.255.255.252 | 4 | 2 | — |

Selalu hitung dengan alat, jangan mengira-ngira:

```python
import ipaddress
net = ipaddress.ip_network("10.10.0.0/16")
net.num_addresses, net.netmask, net[0], net[-1]
list(net.subnets(new_prefix=24))          # daftar subnet turunan
```

## Bentuk daftar yang diminta operator

- **Satu item per baris, memanjang ke bawah** — bukan susunan berkolom. Kalau daftarnya panjang,
  tawarkan versi bernomor (`1: 10.10.0.0/24`) atau tanpa nomor, dan ikuti permintaan terakhir.
- **Batas satu pesan Telegram ±4096 karakter.** Daftar 256 baris dengan CIDR (~3,7 ribu karakter)
  masih muat; format berkolom atau dengan penjelasan panjang akan terpotong. Kalau tidak muat, pilih:
  buang penjelasan (bukan isinya), ringkas pemisah (`1:10.10.0.0` tanpa spasi), atau kirim versi lengkap
  sebagai berkas `.txt` lewat MEDIA sekaligus menampilkan daftarnya di chat.
- Sertakan baris ringkas di atas daftar: jumlah baris, isi per baris, total, rentang awal-akhir.
- Kalau blok yang ditanya bukan milik operator, beri daftarnya (informasi publik, berguna untuk
  perencanaan/firewall) dengan satu catatan singkat bahwa blok itu bukan miliknya dan bukan untuk
  disapu pakai scanner — lalu tawarkan versi untuk blok miliknya sendiri.
