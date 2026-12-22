# 1. Prosedur

## 1. Prosedur

1. **Baca dulu, satu koneksi per perintah.** Pakai `scripts/ros.py`; ia membuka
   socket baru tiap perintah. Kalau satu socket dipakai untuk dua perintah,
   sisa jawaban `!re` yang belum habis terbaca membuat router membalas
   `no such command prefix` pada perintah berikutnya — padahal perintahnya benar.
2. **Petakan jalur ROS6 sebelum menembak.** Menu yang sama punya path berbeda
   antar versi; salah path = `!trap no such command prefix`, bukan error auth:
   - server PPPoE: `/interface/pppoe-server/server/print` (ROS6) — **bukan** `/ppp/server/print`
   - server hotspot: `/ip/hotspot/print` (ROS6) — **bukan** `/ip/hotspot/server/print`
   - accounting PPP: `/ppp/aaa/print` (ROS6) — ROS7: `/ppp/aaa`
   Uji dengan dua perintah: yang benar mengembalikan `N baris`, yang salah `!trap`.
3. **Hitung tiga lapis PPPoE**: secret (`/ppp/secret/print`), sesi
   (`/ppp/active/print`), profil (`/ppp/profile/print`). Selisihnya yang
   bercerita: `aktif > secret` = sesi hantu (secret dihapus, sesi belum putus);
   `secret > aktif` = pelanggan mati atau password salah.
4. **Audit rate-limit.** Jalankan `scripts/pppoe_audit.py`. Yang dicari: profil
   **tanpa** `rate-limit` yang benar-benar dipakai secret (bukan profil bawaan
   `default`/`vpn-mikhmon`), secret menunjuk profil hilang, `remote-address`
   kembar, IP sesi kembar, `queue-type` yang tidak terdaftar.
5. **Pahami pasangan rate-limit** (`rx/tx [burst-rx/tx [threshold-rx/tx
   [time-rx/tx [priority [limit-at-rx/tx [min-rx/tx]]]]]]`). Satu token tanpa
   `/` berarti dua arah sama. Contoh nyata di router ini: `15m/40m` (unduh 15M,
   unggah 40M) dan `10M/10M 20M/25M 7500K/7500K 11/14 8 1250K/1250K` (limit +
   burst + ambang + waktu + prioritas 8 + CIR 1250K).
6. **Queue type tidak menyimpan kecepatan.** `queue type` hanya menyimpan
   algoritma (`kind=sfq`, `pcq-rate`, `pcq-limit`); kecepatan pelanggan ada di
   `rate-limit` profil. Mengubah queue type tidak akan memperlambat siapa pun —
   kesalahan klasik yang menghabiskan satu malam.
7. **Hitung flap, bukan "offline".** Pelanggan "offline" hari ini bisa jadi
   pelanggan yang putus-nyambung 15× sehari. `scripts/flap_report.py` membaca
   state panel (`ppp-flap.json`) atau mengukur langsung. Aturan: hilang <10 dtk
   bukan flap (poller panel 5 dtk, satu sampel meleset itu normal); hitungan
   direset bila uptime router turun >5 menit (reboot, bukan gangguan pelanggan).
8. **Hotspot: server → profil → user/voucher.** Server mengikat interface +
   profil; profil menentukan `login-by` (`cookie,http-chap` di router ini);
   voucher = `/ip/hotspot/user/print` (5.329). Yang "online" hanya yang muncul
   di `/ip/hotspot/active/print` (367). Voucher tanpa batas waktu pakai
   `limit-uptime` kosong — periksa sebelum menyalahkan pelanggan.
9. **NAT: masquerade tanpa out-interface adalah foot-gun.** Router ini punya
   tepat satu rule `srcnat masquerade` aktif tanpa `out-interface` — artinya
   semua trafik keluar di-NAT, termasuk trafik antar-VLAN yang seharusnya
   routing murni. Lima rule masquerade lain (dengan `out-interface`) semuanya
   **disabled**; jangan "merapikan" dengan mengaktifkannya tanpa menghitung
   ulang rute balik.
10. **Ubah service port: `.id`, jangan nama.** `/ip/service/set` dengan
    `=numbers=www` diterapkan ke **semua** service (bug/fitur RouterOS) —
    pernah menyalakan `www/80`, `www-ssl/443`, dan `api-ssl/8443` di router
    produksi ±4 menit. Urutan aman: `/ip/service/print` → ambil `=.id=*X` →
    `/ip/service/set =.id=*X =disabled=yes` → verifikasi `/ip/service/print`
    → uji koneksi panel → kalau panel mati, balikkan dengan `.id` yang sama.
11. **VLAN yang "tidak mau konek": periksa jalur tag sebelum menyalahkan client.**
    Interface VLAN di atas bridge hanya hidup kalau tabel VLAN bridge memuat id
    itu di salah satu port. `running=false` + `disabled=false` = **tidak ada
    jalur tag**, bukan kerusakan interface. Rantai baca berurutan (semua
    read-only, satu koneksi per perintah):

    ```
    1 /interface/print              → name=<vlan>, running?, disabled?, parent
    2 /interface/bridge/port/print  → port bridge induk + pvid (hanya yang pvid-nya cocok
                                      yang bisa membawa VLAN itu untagged)
    3 /interface/bridge/vlan/print  → ADA entri vlan-ids=<id>? tagged/untagged ke port mana?
                                      kosong = akar masalah, interface VLAN pasti down
    4 /ip/address/print             → ada IP di interface VLAN itu? (tidak ada = tak ada gateway
                                      untuk client, DHCP akan menyewa alamat yang tak bisa dipakai)
    5 /ip/dhcp-server/print         → server terikat interface VLAN itu? disabled?
    6 /ip/hotspot/print             → field interface: kalau tampil `*18` (id internal, bukan nama),
                                      binding-nya basi/ambigu — set ulang ke nama interface
    ```

    Perbaikan sesuai temuan (jangan dijalankan di produksi tanpa izin eksplisit):

    | Temuan | Perbaikan |
    |---|---|
    | tidak ada entri `/interface/bridge/vlan` untuk id itu | `/interface/bridge/vlan/add bridge=<induk> vlan-ids=<id> tagged=<port uplink>` |
    | VLAN seharusnya untagged di satu port | `/interface/bridge/port/set [find interface=<port>] pvid=<id>` |
    | tidak ada IP di interface VLAN | `/ip/address/add address=<gw>/<prefix> interface=<vlan>` |
    | hotspot menunjuk `*N` | `/ip/hotspot/set [find name=<server>] interface=<nama-vlan>` |

    Sesudah perubahan: `running` interface VLAN harus `true`, lalu
    `/ip/dhcp-server/lease/print` harus memunculkan lease client.

    **Kalau `running` tetap `false` padahal parent `running=true` dan
    `disabled=false`: baca `l2mtu` interface VLAN itu.** `l2mtu` kosong/`None`
    sementara VLAN lain di parent yang sama menunjukkan `l2mtu=1576` = interface
    VLAN itu tidak pernah mendapat acuan L2 MTU, dan selama itu `running` tidak
    akan pernah `true` — `disable`/`enable` berulang tidak menyembuhkannya.
    Penyebab lazim: dibuat saat parent (bridge) belum punya acuan L2 MTU, atau
    namanya angka murni (`name=200`) yang dibaca RouterOS sebagai referensi id,
    bukan nama. Obat, urut dari paling ringan:
    1. pindahkan parent ke **port fisik** yang membawa tag itu, bukan bridge —
       contoh `/interface vlan set <nomor> interface="! sfp1G ..."` (di ROS6
       `interface=` menerima nama port apa adanya);
    2. hapus + buat ulang dengan nama berhuruf (`vlan200hs`), `vlan-id=200`,
       parent port fisik, `mtu=1500`;
    3. baru pasang IP, DHCP dan hotspot ke nama baru itu.
    Cek tiap langkah: `running` harus `true` **dan** `l2mtu` terisi (≈1576).

    **DHCP bisa "bound" tapi client tetap tidak konek: cocokkan network dengan
    pool dan IP interface.** Tiga nilai ini harus satu segmen — IP interface
    (`192.168.80.1/21`), `pool-vlan200` (`192.168.80.2-192.168.87.254`), dan
    `/ip dhcp-server network` (harus `192.168.80.0/21 gateway=192.168.80.1`).
    Kalau network masih `192.168.200.0/22 gateway=192.168.200.1`, client dapat
    lease `bound` berisi alamat nyata tapi gateway yang tidak ada di interface
    mana pun ⇒ tidak bisa keluar. Perbaiki dengan
    `/ip dhcp-server network remove [/ip dhcp-server network find where address~"192.168.200"]`
    lalu `/ip dhcp-server network add address=<segmen>/<prefix> gateway=<ip-iface> dns-server=<ip-iface>`.

    **Sintaks: ROS 6 tidak menerima gaya ROS 7.** `:local v [/... find where ...]`
    diikuti `set $v ...` adalah ROS 7; di ROS 6 hasilnya error. Untuk ROS 6:
    `/interface vlan print` (melihat nomor baris) lalu `/interface vlan set <nomor>
    interface="<nama port>"`. Alternatif tahan-tempel: `name~"pola"`
    (pencocokan sebagian) dan `find where vlan-id=<id>` tanpa kutip nama.
    Nama interface ISP sering memuat `!` dan spasi (mis. `"! KE CCR ether3 "`
    dengan spasi di ujung) — perintah `set [find name="..."]` mudah pecah saat
    disalin; lebih andal lewat Winbox (Interfaces → VLAN → pilih port → Apply)
    atau lewat nomor baris.

12. **"Hotspot sudah dilonggarkan tapi speed test tetap kecil" — tiga lapis limit, dan pisahkan throughput dari latensi.**
    Limit pelanggan hidup di tiga tempat yang **tidak saling menghapus**: `rate-limit` di
    `/ip/hotspot/user/profile` (per paket voucher), `rate-limit` di `/ip/hotspot/profile` (per server),
    dan `queue simple` per-IP (`/queue/simple/print where target~"<ip>/32"`). Melonggarkan profil
    hotspot tidak menyentuh queue per-IP — itulah sebabnya "sudah dilonggarkan" bisa tetap 6 Mbps.
    Urutan diagnosa:
    ```
    1 /ip/hotspot/active/print                 → IP client yang sedang diuji
    2 /queue/simple/print where target~"<ip>"  → ada max-limit per-IP? itu penahannya
    3 /ip/hotspot/user/profile/print           → paket voucher yang dipakai: rate-limit berapa
    4 wifi: 2,4 GHz atau 5 GHz? RSSI?          → 17–19 Mbps simetris = pola 2,4 GHz / sinyal sedang
    5 dari router sendiri: /ping 8.8.8.8 count=20 ; /tool/bandwidth-test
    ```
    Angka yang lebih tinggi dari limit queue berarti client **tidak** kena queue itu — jangan
    menghapus queue secara membabi buta. Pisahkan dua penyakit: throughput (limit/WiFi) dan
    **latensi** (ping lokal 6 ms tetapi regional 200+ ms dan jauh 600+ ms = jalur keluar/DNS,
    bukan rate-limit). Kalau ping dari router sendiri juga 200+ ms, masalahnya uplink/ISP.

