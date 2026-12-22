# Audit keamanan & konfigurasi RouterOS (baca-saja)

Dipakai saat operator minta "cek MikroTik saya, di mana salah setelan" — **tanpa**
mengubah apa pun. Semua pengambilan data memakai `/print`; tidak ada `set/add/remove`.

## Skrip yang sudah terbukti

```
/root/mikrotik/audit.py    ambil ±65 menu → data/audit-<tgl>.json
/root/mikrotik/analisa.py  JSON → temuan bertingkat → data/AUDIT-<tgl>.md
```

Jalankan `audit.py` (satu koneksi per menu), lalu `analisa.py`. Laporan MD memuat
bukti + langkah Winbox + CLI untuk tiap temuan, dengan label jelas
**"BELUM diterapkan"**.

## Cara mengambil data (jangan diubah)

- **Satu koneksi API per menu.** Protokol API adalah stream: satu `!trap`
  (mis. menu tidak ada) membuat sisa kalimat tertinggal, dan perintah berikutnya
  membaca jawaban yang salah. Gejala yang pernah terjadi: `fw_filter` berisi data
  DHCP client, `routes` berisi ARP, `users` berisi user hotspot.
- Menu yang mudah salah nama di ROS 6: `/system ntp client servers` dan
  `/tool mac-server winbox` tidak ada sebagai submenu print; `/interface pppoe-client`
  tidak ada pada perangkat yang hanya jadi server. Tangkap galat per menu, jangan
  biarkan menggagalkan seluruh audit.
- Simpan menu besar sebagai `{jumlah, cuplikan[:3]}` agar file tidak membengkak;
  simpan penuh hanya menu yang dipakai untuk menilai (filter, nat, dns, users, services).
- **Saat menyusun laporan, menu ber-`{jumlah, cuplikan}` wajib dibaca lewat helper**
  (`isi(k)` = `cuplikan` bila dict, isinya bila list). Iterasi langsung atas dict
  menghasilkan nama kunci (string), bukan baris data — skrip analisa berhenti dengan
  `TypeError` atau mencetak angka palsu untuk `routes`, `files`, `queues_simple`.
  Semua angka di laporan harus dihitung dari JSON (`jumlah(k)`), jangan ditulis tangan.

## Checklist penilaian (ambang + bukti yang dikutip)

| # | Yang diperiksa | Ambang / pemicu temuan | Tingkat |
|---|---|---|---|
| 1 | chain `input` | tidak ada `connection-state=established,related` ATAU tidak ada `action=drop` di akhir | KRITIS |
| 2 | `/ip service` | winbox/api `address` kosong (semua sumber) + user grup `full` tanpa `address` | KRITIS |
| 3 | `/snmp community` | `addresses` `::/0` atau `0.0.0.0/0` (walau SNMP nonaktif) | TINGGI |
| 4 | `/ip cloud` | `ddns-enabled=true` (nama `*.sn.mynetname.net` memudahkan pelacakan) | TINGGI |
| 5 | `/ip neighbor discovery-settings` | `discover-interface-list=all` | TINGGI |
| 6 | `/system script` + `/system scheduler` | skrip >100 atau ada `interval=0s` | TINGGI |
| 7 | `/ip settings` | `rp-filter=no` dan/atau `tcp-syncookies=false` | TINGGI |
| 8 | `/system routerboard` | `current-firmware` ≠ `upgrade-firmware` | TINGGI |
| 9 | `/queue simple` vs `/queue tree` | simple >300 dan tree = 0 (CPU naik, FastTrack tak bisa) | TINGGI |
| 10 | `/ip dns` | `allow-remote-requests=true` tanpa batas sumber | SEDANG |
| 11 | `/ip hotspot profile` | `login-by` memuat `http-pap` (sandi plaintext) | SEDANG |
| 12 | `/system logging` | hanya `action=memory` (tanpa disk/remote) | SEDANG |
| 13 | `/user` grup MIKHMON | policy `write,sensitive` tanpa batas alamat | SEDANG |
| 14 | `/ip firewall raw` | semua aturan `disabled` (tak ada filter bogon/scan) | SEDANG |
| 15 | `/ip firewall nat` | banyak `dst-nat` nonaktif menumpuk | SEDANG |

Yang dicatat sebagai **kekuatan** (jangan diusulkan diubah tanpa alasan): telnet/ftp/www/ssh
nonaktif, NTP sinkron, PPPoE `only-one=yes` + `change-tcp-mss=yes`, ada berkas `.backup`,
NAT minimal (masquerade saja).

## Menulis rekomendasi

- Selalu sertakan **dua jalur**: langkah Winbox (klik) + CLI siap tempel, diberi komentar.
- Tandai jelas bahwa perintah belum dijalankan dan minta persetujuan sebelum menerapkan.
- Untuk perubahan berisiko (rp-filter strict, upgrade firmware, firewall drop), sebut
  dampaknya: rute asimetris multi-upstream bisa terputus, upgrade butuh reboot.

## Batas kejujuran

- Kalau router melaporkan **"behind NAT"** di `/ip cloud`, keterjangkauan layanan dari
  internet **tidak bisa disimpulkan** dari dalam. Yang bisa dipastikan: dari sisi
  pelanggan/hotspot (ratusan perangkat) layanan manajemen terbuka tanpa batas sumber.
- Jangan menyimpulkan "tidak ada celah" dari hasil sesudah desync — ulangi dengan koneksi baru.
- Jangan menyebut angka queue/script sebagai masalah tanpa menyebut sifatnya (mis. 678 skrip
  berpola nama voucher = buatan Mikhmon, bukan otomatis jahat, tapi tetap membebani).

## Scan / brute-force port manajemen ("ada yang scan API saya")

Kerjakan berurutan; tiap langkah mencegah kesalahan yang mahal.

1. **Pastikan siapa sumbernya, jangan menebak dari IP.** Pasang log sementara di chain `input` untuk port manajemen
   (`tcp dst-port=8728,8729,8291 connection-state=new action=log log-prefix=CEK-SUMBER`), tunggu beberapa putaran,
   baca, lalu **hapus rule itu** (beri comment khusus supaya tidak tertinggal). Pola yang terbaca: percobaan login
   gagal berulang dari SATU alamat dengan **jarak waktu teratur** = bot terjadwal (bukan orang mengetik), dan bila nama
   user yang dicoba adalah default pabrikan (admin, motorola, luxul, MICRO, monoprice, milan, kanex, admina) itu
   scanner massal yang menebak, bukan serangan terarah.
2. **Petakan alamat itu ke jalurnya SEBELUM menulis rule apa pun.** Cek `/ip address print` + antarmuka pemiliknya:
   pada router yang uplink-nya IP privat, satu-satunya jalan dari luar ke port manajemen adalah **tunnel yang juga
   dipakai panel** (l2tp/ovpn), sehingga alamat penyerang = alamat jalur panel. Drop alamat itu = panel mati, dan
   operator kehilangan satu-satunya alat pantau. Buat keputusan ini eksplisit di laporan.
3. **Blokir yang tidak memutus panel** (urutan yang terbukti aman):
   - drop **hanya port yang tidak dipakai panel** dari jalur tunnel — mis. Winbox `8291` (`chain=input protocol=tcp
     dst-port=8291 src-address=<jalur> action=drop comment="blokir Winbox dari jalur tunnel"`);
   - pada port API yang DIPAKAI panel (`8728`) pakai **batas koneksi per IP**, bukan drop:
     `connection-limit=20,32` untuk `src-address=<jalur>` — brute force paralel mentok, panel normal lolos.
4. **Buktikan panel masih hidup setelah rule dipasang**: jalankan puluhan koneksi API berurutan (mis. 15 koneksi +
   satu uji paralel) dan pastikan semuanya sukses sebelum melaporkan "sudah diblokir". Status rule terpasang bukan
   bukti apa-apa.
5. **Ganti sandi user manajemen — periksa dulu apakah kamu BOLEH.** User yang grupnya tidak memuat policy `password`
   tidak bisa mengganti sandinya sendiri: RouterOS membalas `not enough permissions (9)`. Jangan mengakali; kalau user
   yang dipegang bot memang tidak berpolicy itu, rotasi sandi adalah **langkah operator**.
   Sediakan wizard di VPS yang operator jalankan sendiri (`getpass` → uji sandi baru ke router → baru tulis ulang
   `data/setelan.json` 0600 + cadangan; kalau sandi salah, JANGAN ubah setelan) plus jalur klik Winbox
   (System → Users → user → Password). Sertakan daftar user yang tak dipakai (login terakhir lama) untuk dinonaktifkan.
6. **Sebut pintu keluarnya**: kalau tunnel warisan (mis. Mikhmon) tidak dipakai lagi, mematikan antarmuka itu
   menghapus seluruh permukaan serangan — tetapi panel harus dipindah ke jalur lain lebih dulu. Sampaikan sebagai
   pilihan, bukan tindakan yang dijalankan sendiri.
