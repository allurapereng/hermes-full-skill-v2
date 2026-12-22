# Checklist lag: 12 pemeriksaan berurutan

CCR1009 (tile) ROS 6.49.23 · 741 simple queue · 341 PPPoE · 393 hotspot · uplink
1 Gbps terpakai 500–800 Mbps · DNS open resolver · CPU 45–65%. Semua perintah
**baca-saja**; perubahan = siap-tempel + rollback. Nama antarmuka dulu — salah = bacaan 0: `/interface print where name~"sfp"` ; `/interface print where type=bridge`

## 1. CPU per core & siapa pemakannya
```
/system resource cpu print
/tool profile
```
- **Ambang:** satu core ≥70% bertahan ≥30 dtk (spike 1–2 dtk bukan bukti); `irq` ≥40% di satu core; total 45–65% merata = normal untuk 741 queue.
- **Arti:** CPU tile tidak rata: core tertinggi menentukan antrean, jadi "CPU 50%" bisa berarti core 90%. `/tool profile` (10 dtk) menunjuk fitur: `firewall`, `networking`, `queuing`, `dns`.
- **Tindakan:** `firewall`/`queuing` dominan → lanjut #3 dan #4; jangan tambah aturan/queue. `/tool profile` butuh policy `test`; group `MIKHMON` gagal di sini — izin, bukan bukti fitur sepi.

## 2. Open resolver 53 & DNS storm
```
/ip dns print
:put [/ip dns cache print count-only]
/ip firewall filter print where dst-port=53
:put [/ip firewall connection print count-only where dst-port=53]
```
- **Ambang:** `allow-remote-requests=yes` + tak ada rule `chain=input` pembatas 53 + IP publik = resolver terbuka. `cache-used`≈`cache-size` atau `dns` tinggi di `/tool profile` = storm. `max-concurrent-queries` bawaan 100, penuh = klien menunggu.
- **Arti:** query dari luar memakan satu core penuh dan mengisi cache; gejala "speedtest normal tapi buka situs lama". Tanpa IP publik, paparan hanya dari jaringan sendiri — turunkan nada.
- **Tindakan:** accept 53 dari pool sendiri, drop sisanya; resolver ISP terdekat jadi `servers` pertama. Jangan matikan `allow-remote-requests`.

## 3. Queue drops & jumlah queue
```
/queue simple print count-only
/queue simple print stats
/queue type print
/queue simple print where disabled=yes
```
- **Ambang:** >500 queue aktif di tile = biaya CPU per paket. `dropped` naik terus = limit bekerja. `rate` 95–104% `max-limit` pada puluhan queue = jenuh, walau `dropped` terbaca 0 (terukur 0 di 747 queue).
- **Arti:** drop = pembatas, bukan kerusakan. Rate mentok tanpa drop = paket tertahan buffer `pfifo` (`default-small` ≈22 KB).
- **Tindakan:** konsolidasi ke queue dinamis per profil, hapus queue mati; naikkan `pfifo-limit` (100/200), bukan `max-limit`.

## 4. Conntrack & klien terbanyak
```
/ip firewall connection tracking print
:local m [:toarray ""]
:foreach c in=[/ip/firewall/connection/find] do={:local s [/ip/firewall/connection/get $c src-address]; :local p [:find $s ":"]; :if ($p!=nil) do={:set s [:pick $s 0 $p]}; :local v ($m->$s); :if ([:typeof $v]="nil") do={:set ($m->$s) 1} else={:set ($m->$s) ($v+1)}}
:foreach k,v in=$m do={:if ($v>100) do={:put "$k $v"}}
```
- **Ambang:** `total-entries` >80% `max-entries` = bahaya (paket baru dibuang tanpa log). `tcp-time-wait` >30% = tabel dipenuhi sesi mati. Satu klien >100 koneksi (HP normal 20–60, torrent/QUIC ribuan).
- **Arti:** conntrack penuh memutus semua user acak, bukan satu. Loop menghitung per **IP** (`src-address` berisi `IP:port`).
- **Tindakan:** temukan IP, batasi di queue/raw miliknya. Jangan naikkan `max-entries` — menunda masalah, menambah RAM.

## 5. Error & queue-drop di uplink fisik
```
/interface print stats
/interface ethernet print stats
/interface ethernet monitor sfp1G once
```
- **Ambang:** (baca baris sfp1G) `rx-error`, `tx-error`, `rx-fcs-error`, `tx-collision` bertambah antar-baca; `tx-queue-drop` >0 = uplink penuh; `sfp-rx-power` < -20 dBm atau suhu >70 °C = fisik.
- **Arti:** error = kabel/SFP/optik; drop antrean = kapasitas — dua hal ini sering tertukar saat pelaporan.
- **Tindakan:** bersihkan/ganti patchcord & SFP, cek serat. Queue tidak menyembuhkan error.

## 6. Broadcast / multicast storm
```
/interface bridge print
/tool torch interface=bridge-hs dst-address=255.255.255.255 duration=5
/tool torch interface=bridge-hs dst-address=239.255.255.250 duration=5
```
- **Ambang:** broadcast >2–3 Mbps tetap, atau multicast >5% uplink (≈25 Mbps dari 500) = storm. `igmp-snooping=no` = multicast diflood ke semua port.
- **Arti:** flood memaksa CPU menyalin paket per port dan memenuhi wifi; klien "berat" tanpa trafik nyata.
- **Tindakan:** aktifkan `igmp-snooping` + querier, lacak `src` di torch, isolasi port/AP sumber.

## 7. Klien throughput aneh (QUIC/torrent)
```
/tool torch interface=bridge-hs duration=10
:put [/ip firewall connection print count-only where protocol=udp and dst-port=443]
/ip firewall connection print where protocol=udp and dst-port=443
```
- **Ambang:** satu `src` >30% uplink; >200 koneksi udp/443 dari satu IP = QUIC; ratusan koneksi keluar ke port acak = P2P.
- **Arti:** QUIC/P2P sulit diklasifikasi per-port; mengisi buffer + conntrack dan tampak "internet lambat" bagi tetangganya.
- **Tindakan:** pastikan klien itu punya queue berlimit; blokir P2P di `raw` bila diizinkan (jangan fasttrack, #8).

## 8. FastTrack vs rate-limit
```
/ip firewall filter print stats
/ip settings print
```
- **Ambang:** rule `action=fasttrack-connection` counter >0 padahal 741 simple queue aktif = limit per klien dilewati. `ipv4-fast-path-active: true` + simple queue = konflik.
- **Arti:** paket fasttracked melewati queue: klien terberat lolos batas, sisanya membagi sisa link. 0 rule fasttrack pada router ber-limit per user itu **normal**.
- **Tindakan:** `disable` rule fasttrack (rollback `enable`); verifikasi 741 queue tetap dan rate terdistribusi.

## 9. Hotspot auth loop
```
/ip hotspot print
/ip hotspot active print count-only
/ip hotspot user profile print
/log print where topics~"hotspot" and message~"logged out"
```
- **Ambang:** >50 login gagal/menit; `active` berayun >10% per 5 menit; `keepalive timeout` tiap <2 menit per user.
- **Arti:** `keepalive-timeout` 2–4m (bawaan 10m) memutus perangkat diam → login ulang; pelanggan merasa logout. `shared-users` besar pada limit kecil = perangkat hanya dapat `rate-limit ÷ shared-users`.
- **Tindakan:** `keepalive-timeout=10m`; sesuaikan `shared-users` dengan angka paket. Jangan naikkan limit tanpa izin pemilik.

## 10. PPPoE flap
```
/interface pppoe-server server print
/ppp active print count-only
/log print where topics~"ppp" and message~"terminated"
```
- **Ambang:** >10 terminate/menit dari 341 sesi; satu user >3×/jam; `active` berubah >5% per 60 dtk.
- **Arti:** flap = re-auth + churn pool. Penyebab lapangan: timer redial CPE/ONU (21–22 dtk terukur, tak berubah oleh setelan server), keepalive agresif, atau line.
- **Tindakan:** server: `keepalive-timeout=5` + `one-session-per-host=no` (tidak memutus sesi). Per-user: periksa line/CPE, jangan salahkan server.

## 11. Memori & disk router
```
/system resource print
/system health print
/system logging print
/system script print count-only
```
- **Ambang:** `free-memory` <15% (≈<80 MB dari 2 GB) atau turun monoton; `free-hdd-space` <10 MB dari 128 MB; suhu >70 °C; ratusan script `run-count=0` (pernah 585/587).
- **Arti:** RAM rendah = alokasi queue/conntrack gagal → drop misterius tanpa error antarmuka. Flash penuh = simpan konfigurasi gagal.
- **Tindakan:** logging `disk` → `memory`; hapus script voucher sisa (dengan persetujuan); reboot hanya jam sepi.

## 12. Uplink saturasi vs kapasitas
```
/interface monitor-traffic sfp1G once
/interface monitor-traffic vlan-uplink once
```
10 sampel @5 dtk; pakai puncak & rata-rata.
- **Ambang:** puncak >85% (≈850 Mbps) = link jadi rem. 500–800 Mbps = 50–80%: belum saturasi, tapi tanpa headroom burst. Kapasitas terjual: Σ(`rate-limit` profil × user) ÷ 1 Gbps.
- **Arti:** oversubscribe >1× menjelaskan "semua lambat di jam sibuk" — kapasitas, bukan setelan. Puncak <70% = uplink bukan penyebab.
- **Tindakan:** laporkan sebagai kebutuhan upgrade/paket; jangan menyamarkan kapasitas sebagai tuning.

## 30 menit pertama: 5 snapshot
```
/system resource print ; /system resource cpu print
/interface print stats
/queue simple print stats
/ip firewall connection tracking print ; /ip firewall filter print stats
/ppp active print count-only ; /ip hotspot active print count-only ; /log print
```
Catat **uptime** bersama angka: reboot mereset counter. Setelah satu perubahan,
ulangi lima perintah ini: PPPoE aktif, hotspot aktif, queue dinamis, rute default
harus sama — kalau ada yang turun, rollback.

## Yang ditolak
- Menaikkan `max-limit` atau menambah queue saat CPU/queue sudah jadi beban.
- Mematikan `allow-remote-requests` demi "keamanan DNS" — memutus resolusi klien.
- Fasttrack di router ber-rate-limit per user: "hemat CPU" dengan mengorbankan limit.
- Upgrade RouterOS sebagai langkah pertama tanpa backup/angka dasar.
- `reboot` sebagai diagnosa: counter & bukti hilang.
- Menyimpulkan penyebab dari `cpu-load` total atau dari `dropped=0`.
- Menyentuh router dari sesi ini: perintah di atas read-only, perubahan menunggu persetujuan.