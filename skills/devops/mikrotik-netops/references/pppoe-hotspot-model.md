# Model data PPPoE & Hotspot, dan arti tiga angka pelanggan

## 1. Tiga angka yang selalu tertukar

| Angka | Sumber | Arti |
|---|---|---|
| 5.329 | `/ip/hotspot/user/print` | voucher/user hotspot yang **pernah dibuat** (aktif maupun kedaluwarsa) |
| 367 | `/ip/hotspot/active/print` | sesi hotspot **online sekarang** |
| 341 | `/ppp/active/print` | sesi PPPoE **online sekarang** (hari ini juga 341 secret) |

Kalau laporan mencampur ketiganya, pemilik akan mengira ada 5.000 pelanggan
hilang. Sebut jenisnya setiap kali menyebut angka.

## 2. PPPoE: secret ≠ sesi ≠ pelanggan

- `/ppp/secret` = akun (nama, password, profil, `remote-address`, `disabled`).
- `/ppp/active` = sesi berjalan (nama, alamat, caller-id MAC, uptime).
- `/ppp/profile` = paket (rate-limit, queue-type, dns-server, only-one).

Selisih yang bermakna:

| Kondisi | Arti | Tindakan |
|---|---|---|
| aktif > secret | sesi hantu (secret dihapus, sesi belum diputus) | `remove` sesi atau restart interface |
| secret > aktif | pelanggan mati / password salah / modem offline | cek flap dulu sebelum kirim teknisi |
| secret disabled tapi ada di daftar tagihan | akun dimatikan tapi masih ditagih | lapor admin, jangan hapus sendiri |
| dua secret `remote-address` sama | satu konek, satu gagal (IP statis bentrok) | beri IP berbeda atau biarkan dinamis |
| dua sesi `address` sama | bentrok DHCP/pool | periksa pool `192.168.68.2-71.254` (pool-vlan100) |

## 3. Rate-limit: pasangan, bukan angka tunggal

Format: `rx/tx [burst-rx/tx [threshold-rx/tx [time-rx/tx [priority [limit-at-rx/tx [min-rx/tx]]]]]]`

Contoh nyata dari router ini:

| Profil | rate-limit | Baca |
|---|---|---|
| VLAN100 PAKET 13MB | `15m/40m` | unduh 15 Mbps, unggah 40 Mbps |
| 100MB | `100m/200m` | unduh 100, unggah 200 |
| BLOKRI ASLI | `2k/2k` | 2 kbps dua arah (blokir halus) |
| buat test | `10M/10M 20M/25M 7500K/7500K 11/14 8 1250K/1250K` | limit 10M, burst 20M, ambang 7,5M, waktu 11/14 dtk, prioritas 8, CIR 1,25M |

Aturan praktis:
- Satu token tanpa `/` = dua arah sama (`10M` = `10M/10M`).
- `m` = Mbps, `k`/`K` = kbps, `M` = Mbps (RouterOS tidak peka huruf besar).
- Burst hanya bekerja bila `burst-threshold` < `burst-limit`; kalau terbalik,
  burst tidak pernah aktif dan pelanggan merasa lambat.
- CIR (`limit-at`) menjamin minimum saat jaringan padat; tanpa CIR, pelanggan
  berbagi sisa bandwidth.

Tipe queue **tidak** menyimpan kecepatan. `queue type` hanya menyimpan
algoritma dan parameter (`kind=sfq`, `pcq-rate`, `pcq-limit 50`). Router ini
punya 14 queue type; mengubahnya tidak mengubah kecepatan siapa pun.

## 4. Hotspot: server → profil → user

- Server (`/ip/hotspot/print`, 9 baris, 8 aktif) mengikat interface + profil.
  Nama server di sini: `server7olt` (interface `! KE CCR ether3`), `servervlan300`,
  `server200`, `servervlan400/500/600`, `vlan30`, `kebun arum`, `servercrs` (disabled).
- Profil (`/ip/hotspot/profile`, 10 baris) menentukan `login-by`; contoh
  `default` = `cookie,http-chap`.
- User/voucher (`/ip/hotspot/user`, 5.329) menyimpan `profile`, `limit-uptime`,
  `limit-bytes`. Voucher tanpa `limit-uptime` = tanpa batas waktu.
- "Online" hanya dari `/ip/hotspot/active`; voucher yang ada di daftar user
  belum tentu dipakai.

## 5. Flap: aturan 10 detik dan reset uptime

Definisi yang dipakai panel dan `flap_report.py`:

1. User **hilang** dari `/ppp/active` → mulai dihitung "hilang sejak t".
2. Kalau masih hilang setelah **≥10 detik** → satu kejadian putus (flap).
3. Kalau muncul lagi sebelum 10 detik → diabaikan (jitter polling, bukan gangguan).
4. Kalau `uptime` router **turun >5 menit** → semua hitungan direset (router reboot,
   bukan pelanggan putus).
5. Transisi pertama saat panel/router baru hidup adalah **baseline**, bukan flap —
   karena itu hitungan mentah dikurangi 1 per user.

Bukti hari ini: 343 user dilacak, 145 flap dalam 3 hari (1,92/jam), 286 user tanpa
flap sama sekali, terburuk `pakel-pos-pilis` 15×. Pengukuran langsung 25 detik:
341 sesi, 0 flap — jadi masalahnya bukan jaringan sekarang, tapi pelanggan tertentu.

## 6. NAT di router ini

53 baris `/ip/firewall/nat`; hanya **satu** `srcnat masquerade` yang aktif dan
**tanpa `out-interface`**. Lima rule `masquerade` lain (dengan `out-interface`
spesifik seperti `vlan100-pppoe`, `vlan 300 hotspot`) semuanya disabled.

Efek: semua trafik keluar di-NAT, termasuk trafik antar-VLAN, sehingga log
sumber di server tujuan hilang dan rute balik bergantung pada satu rule.
Jangan mengaktifkan rule lain "supaya rapi" tanpa menghitung ulang rute balik:
dua masquerade aktif untuk alur yang sama = paket asimetris.
