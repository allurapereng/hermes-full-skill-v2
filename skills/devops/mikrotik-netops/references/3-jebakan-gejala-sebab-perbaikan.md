# 3. Jebakan (gejala → sebab → perbaikan)

## 3. Jebakan (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| `!trap no such command prefix` pada perintah ke-2 | satu socket dipakai dua perintah, sisa `!re` belum habis | koneksi baru per perintah (`Ros` sebagai context manager) |
| `/ppp/server/print` gagal padahal menu ada di WinBox | ROS6 memakai `/interface/pppoe-server/server` | pakai path ROS6; ROS7 baru `/ppp/server` |
| `/ip/hotspot/server/print` gagal | ROS6 memakai `/ip/hotspot/print` | turunkan satu level path |
| `/log/print` menggantung lalu timeout | log besar, tanpa filter | `?topics~script` + `.proplist=time,topics,message` |
| `www` dan `www-ssl` tiba-tiba hidup | `set =numbers=<nama>` mengenai semua service | selalu `.id=*X`; verifikasi sesudahnya |
| Panel mati setelah ubah service | port yang dipakai panel ikut berubah | rollback dengan `.id` yang sama, bukan nama |
| `!trap` "unknown parameter" saat sign certificate | user `api` grup MIKHMON tanpa policy penuh | jangan pakai user API untuk sign cert; minta user ber-policy penuh |
| `/tool/fetch` dengan `mode=https` gagal (TLS) | TLS router tidak cocok dengan server modern | pakai `mode=http`; header harus literal, bukan variabel |
| `/ipv6/...` → `no such command prefix` | paket RouterOS ini tanpa IPv6 | catat, jangan ulangi |
| `fetch` balas kosong | `as-value` tidak mengisi array | `output=file` + baca berkas |
| Pelanggan "offline" tapi PPPoE aktif | yang dibaca voucher hotspot, bukan sesi PPP | sebut jenis angka |
| Script/scheduler bisa dibuat user `api` | grup MIKHMON punya `read,write,test,sensitive,api` | batasi policy; hapus script uji setelah dipakai |
| Interface VLAN `running=false` padahal `disabled=false`, parent `running=true` | (a) tidak ada entri `/interface/bridge/vlan` untuk id itu / tidak ada port ber-pvid id itu, atau (b) `l2mtu` interface VLAN kosong | (a) tambahkan entri tagged/untagged; (b) pindahkan parent ke port fisik atau buat ulang interface dengan nama berhuruf; verifikasi `running=true` **dan** `l2mtu` terisi |
| Lease DHCP `bound` tapi client tak bisa keluar | `/ip dhcp-server network` tidak satu segmen dengan pool/IP interface (mis. network 192.168.200.0/22 vs pool 192.168.80.x) | samakan network+gateway+dns dengan IP interface |
| Perintah `:local v [/... find where ...]` + `set $v` ditolak | itu sintaks ROS 7, router memakai ROS 6 | pakai nomor baris dari `print`, atau `find where <field>=<nilai>` / `name~"pola"` |
| Hotspot interface tampil `*18` / `*N` | binding tersimpan sebagai id internal, bukan nama interface | set ulang dengan nama interface |
| Speed test kecil walau profil hotspot sudah dilonggarkan | limit tinggal di `queue simple` per-IP, bukan di profil hotspot | cari IP client di `/ip/hotspot/active`, lalu `queue simple print where target~"<ip>"` |
| Speed test ~17–19 Mbps simetris di HP | WiFi 2,4 GHz atau RSSI lemah, bukan router | uji 5 GHz / kabel sebelum menyentuh konfigurasi |
| Bos ku menyebut "limit 1500 MB" tapi kecepatan kecil | akhiran `m` di `rate-limit` = **megabit per detik**, bukan megabita (`1500m/1500m` = 1,5 Gbps, praktis tanpa limit); kuota byte hidup di `limit-bytes-total`/`limit-bytes-in/out` | baca ulang `/ip/hotspot/user/profile/print` dan `user/print`: kalau `limit-bytes-total` kosong dan `rate-limit` bersatuan `m`, limit itu bukan penyebabnya — cari queue per-IP atau WiFi |
| Ping lokal 6 ms tapi regional 200+ ms, jauh 600+ ms | jalur keluar/ISP atau DNS, bukan rate-limit | ukur `ping` dari router sendiri + `bandwidth-test` |

