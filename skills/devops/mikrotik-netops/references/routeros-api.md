# RouterOS API — protokol, galat, dan pemetaan path

## 1. Protokol (yang perlu diingat saja)

Setiap perintah adalah "kalimat": daftar kata, tiap kata didahului panjangnya,
kalimat ditutup satu byte `0x00`. Panjang dikodekan:

| Nilai | Encoding |
|---|---|
| < 0x80 | 1 byte |
| < 0x4000 | 2 byte, `n | 0x8000` |
| < 0x200000 | 3 byte, `n | 0xC00000` |
| < 0x10000000 | 4 byte, `n | 0xE0000000` |
| lebih | `0xF0` + 4 byte |

Balasan: `!re` (satu baris data), `!done` (selesai), `!trap` (galat),
`!fatal` (koneksi ditutup). Atribut ditulis `=nama=nilai`; `.proplist=` membatasi
kolom yang dikirim router (hemat waktu di tunnel).

Login ROS 6.43+: satu kalimat `/login` dengan `=name=` dan `=password=` langsung
diterima (plain). Router lama butuh tantangan MD5 — tidak perlu untuk ROS 6.49.

## 2. Katalog galat yang benar-benar muncul di lapangan

| Pesan | Arti sesungguhnya | Tindakan |
|---|---|---|
| `no such command prefix` | (a) path salah untuk versi ROS ini, atau (b) socket dipakai ulang sehingga sisa `!re` dibaca sebagai perintah | uji path dengan perintah yang pasti ada; kalau path benar → ganti ke koneksi baru |
| `no such item` | `.id` / `numbers` tidak ada (mis. setelah reboot, id berubah) | ambil ulang `/print` lalu pakai id baru |
| `unknown parameter` | opsi tidak ada di versi ini (mis. `/certificate/sign` untuk user API grup MIKHMON) | turunkan permintaan; jangan retry |
| `input does not match any value of ...` | nilai enum salah (mis. `disabled=ya` alih-alih `yes`) | pakai `yes`/`no` |
| `timeout` saat `/log/print` | log besar tanpa filter | `?topics~script` + `.proplist=time,topics,message` |
| `not enough permissions` | grup user kurang policy | jangan paksa; minta user ber-policy penuh |

Catatan keamanan: grup `MIKHMON` di lapangan punya `read,write,test,sensitive,api`
— user `api` di grup itu **bisa** `/system/script/add`, `/system/scheduler/add`,
dan `/tool/fetch` (sudah diuji), tetapi **tidak** bisa `/certificate/sign`.
Kalau user API dipakai untuk panel baca-saja, policy `write` sebaiknya dicabut
setelah pekerjaan selesai.

## 3. Pemetaan path ROS6 ↔ ROS7

| Menu | ROS6 (dipakai di sini) | ROS7 |
|---|---|---|
| Server PPPoE | `/interface/pppoe-server/server/print` | `/ppp/server/...` (path `/interface/pppoe-server` dihapus) |
| Server hotspot | `/ip/hotspot/print` | `/ip/hotspot/server/print` |
| Profil hotspot | `/ip/hotspot/profile/print` | sama |
| User hotspot | `/ip/hotspot/user/print` | sama |
| Aktivitas hotspot | `/ip/hotspot/active/print` | sama |
| AAA PPP | `/ppp/aaa/print` | `/ppp/aaa/...` |
| Sertifikat | `/certificate/print` | sama, plus `scep` |

Cara cepat memastikan: kirim path dugaan; `!trap no such command prefix` = path
salah, `!done` + `0 baris` = path benar tapi kosong. Dua jawaban ini berbeda dan
jangan dicampur.

## 4. Transkrip insiden service port (2026-11-30)

Konteks: mencoba mengubah port API lewat `/ip/service/set` dengan
`=numbers=<nama>` (bukan `.id`).

Akibat: perintah diterapkan ke **semua** service. `www/80`, `www-ssl/443`, dan
`api-ssl/8443` menyala di router produksi selama ±4 menit; port 443 publik
bahkan sudah dipakai perangkat lain, jadi permukaan serangan bertambah tanpa
sengaja. Pemulihan dilakukan dengan `.id` per service.

Bukti keadaan sekarang (`/ip/service/print`, 8 baris):

| name | port | disabled |
|---|---|---|
| telnet | 23 | true |
| ftp | 21 | true |
| www | 80 | true |
| ssh | 22 | true |
| www-ssl | 443 | true |
| api | 8728 | false |
| winbox | 8291 | false |
| api-ssl | 8729 | true |

Aturan yang lahir dari insiden ini: **`.id` selalu, nama tidak pernah**, dan
setelah `set` wajib `/print` ulang untuk memastikan hanya satu baris berubah.
Sertifikat uji yang terlanjur dipasang untuk api-ssl sudah dihapus.

## 5. CLI helper

`scripts/ros.py` menyediakan: `--uji`, `--perintah`, `--proplist`, `--json`,
`--setelan`. Sandi dibaca dari `/root/mikrotik/data/setelan.json` (0600) dan
tidak pernah dicetak. Kalau dipipa ke `head`, `BrokenPipeError` ditangani
sehingga bukan dianggap galat.
