# Conntrack — sumber beban dan sumber "berat"

Konteks: CCR1009, ROS 6.49.23, 341 PPPoE + 393 hotspot, satu `srcnat masquerade` tanpa `out-interface`, 37 filter rule.

## 1. Isi entri, jumlah, kapan penuh

Entri = 5-tuple + state + sisa timeout + counter byte/paket + hasil NAT + connection-mark. Lahir di paket pertama, hidup sampai timeout habis **walau flow sudah mati**.

| pola pelanggan | entri |
|---|---|
| browsing + sosmed + WA | 100–300 (1 rumah, 3–6 device) |
| + streaming QUIC | 250–600 (flow UDP baru tiap menit) |
| + torrent/DHT | 1.000–5.000 |

700 klien × 30–90 = **21.000–63.000** entri (terukur), puncak malam 60.000–120.000. ≈300 B/entri → 100k ≈ 30 MB, bukan ancaman di RAM 2 GB: "tabel penuh" jarang jadi biang di CCR1009. Yang mahal: **laju buat/hapus entri per detik**.

`max-entries` dihitung dari RAM saat boot, beda tiap perangkat — baca, jangan tebak:

```
/ip firewall connection tracking print
```

Penuh = `total-entries` mendekati `max-entries` **atau** RAM habis: koneksi baru gagal sementara klien lama jalan, log `conntrack table full, dropping packet`. Entri membengkak tanpa trafik nyata = timeout kepanjangan atau torrent (`/system resource print` → `free-memory`).

## 2. Memantau

```
/ip firewall connection print count-only
/ip firewall connection print count-only where protocol=udp
/ip firewall connection print count-only where src-address~"^10.10.0.55:"
```

`count-only` menyusuri seluruh tabel (150k entri = beberapa persen CPU); jangan di-loop per detik. Regex `~` mahal — untuk beberapa tersangka, bukan 700 alamat.

Klien dengan koneksi terbanyak (jalankan di jam sepi):

```
:local th 400
:local r [:toarray ""]
:foreach i in=[/ip firewall connection find] do={
  :local s [/ip firewall connection get $i src-address]
  :local ip [:pick $s 0 [:find $s ":"]]
  :if ([:typeof ($r->$ip)]="nil") do={:set ($r->$ip) 0}
  :set ($r->$ip) (($r->$ip)+1)
}
:foreach k,v in=$r do={:if ($v>$th) do={:put "$k $v"}}
```

Turunkan `th` sesuai baseline; yang tercetak = calon pelaku torrent/QUIC.

## 3. Timeout yang boleh dipendekkan

Global, tidak bisa per-profil PPP:

| parameter | default | aman | efek samping |
|---|---|---|---|
| `tcp-established-timeout` | 1d | **2h** (agresif 30m) | socket idle dilepas; SSH/VPN/unduhan lama putus lalu reconnect — penghemat terbesar |
| `tcp-time-wait-timeout` | 10s | 10s (jangan <5s) | FIN ulang jadi flow baru, port reuse bentrok |
| `udp-timeout` | 10s | 10s (5s hanya tanpa VoIP/game) | <5s memutus keep-alive game/VoIP |
| `udp-stream-timeout` | 3m | 90s | <60s: IPTV/QUIC re-buffer |
| `generic-timeout` | 10m | 5m | tunneling GRE/ESP bisa terputus |
| `icmp-timeout`, `tcp-syn-*` | 10s / 5s | biarkan | |

```
/ip firewall connection tracking set tcp-established-timeout=2h
```

Satu parameter per perubahan; ukur `count-only` sebelum/sesudah 15 menit; simpan nilai lama.

## 4. Masquerade tanpa `out-interface`

Tanpa `out-interface`/`out-interface-list`, **setiap** paket routed yang lewat srcnat dievaluasi rule itu — termasuk trafik antar-subnet pelanggan dan ke perangkat manajemen:

- Trafik LAN→LAN ikut di-NAT: IP asli hilang di log/PCQ/server internal, dan hairpin memakan conntrack + CPU tanpa perlu.
- Sumber NAT dipilih dari interface keluar saat paket pertama; kalau rute berubah (failover), entri lama memegang terjemahan mati sampai timeout → "koneksi nyangkut" yang tak terjelaskan dari routing.

Perbaikan — scoping, bukan mematikan NAT:

```
/interface list add name=WAN
/interface list member add list=WAN interface=ether1
/ip firewall nat set [find action=masquerade] out-interface-list=WAN
```

Verifikasi `/ip firewall nat print stats` (counter hanya naik untuk WAN). Dua uplink → masukkan keduanya.

## 5. Drop invalid + notrack

```
/ip firewall filter add chain=forward action=drop connection-state=invalid \
  comment="drop invalid" place-before=0
```

`invalid` = tidak cocok entri mana pun dan bukan SYN. Peringatan: pada routing asimetris/multi-WAN trafik sah bisa tampak invalid — kalau muncul keluhan acak, batasi dengan `in-interface`/`src-address-list`, jangan hapus.

Notrack untuk trafik satu arah yang tidak di-NAT:

```
/ip firewall raw
add chain=prerouting action=notrack dst-address=224.0.0.0/4 comment="multicast"
add chain=prerouting action=notrack protocol=udp dst-port=5353 comment="mDNS"
add chain=prerouting action=notrack protocol=udp dst-port=1900 comment="SSDP"
```

Peringatan:
- Notrack tak punya state: tak bisa difilter `connection-state=`, di-NAT, atau fasttrack. Jangan notrack UDP yang di-DNAT (game/VoIP) — balasannya dibuang `established,related`, layanan mati tanpa error.
- Jangan notrack TCP 443/80 "biar hemat CPU": NAT, fasttrack, dan rule connection-state trafik utama ikut mati. `raw` jalan sebelum conntrack/filter — cek `/ip firewall raw print` + counter setelah 10 menit.

## 6. Conntrack ↔ CPU ↔ queue

- Tiap flow baru = alokasi entri + traversal 37 rule + lookup route. 700 klien × 20 koneksi/detik = 14.000 operasi/detik hanya untuk membuka koneksi.
- Torrent/DHT dan QUIC = banyak flow kecil: yang naik pps dan entri, bukan throughput. CPU 45–65% bisa jadi 80% karena ini.
- Queue memproses per paket; satu klien 4.000 flow membengkakkan antrean. Kalau PCQ bukan per-`src-address`, klien lain lag walau uplink lega — gejala khas: ping semua naik saat satu orang torrent.

Batasi per klien (`connection-limit=count,mask` = entri per /32):

```
/ip firewall filter
add chain=forward protocol=tcp src-address-list=pelanggan connection-limit=250,32 action=drop log=yes
```

UDP pakai rule terpisah 500,32 tanpa `log`. Koneksi baru di atas batas dibuang, yang lama hidup sampai timeout — klien melihat "loading terus", bukan error. Ambang harus di atas puncak wajar (rumah banyak device 300+; 250 TCP wajar, 100 terlalu ketat); `action=reject` untuk TCP lebih jujur tapi mengirim RST.

## 7. Lima diagnosa cepat

```
/ip firewall connection print count-only
/ip firewall connection tracking print
/ip firewall connection print count-only where protocol=udp
/ip firewall connection print count-only where src-address~"^10.10.0.55:"
/tool profile
```

Baca: total vs `max-entries`; UDP >40% = QUIC/torrent/DNS patologis; satu klien >1.000 = tersangka; `profile` (Ctrl-C ±10 dtk) menunjukkan CPU di `networking`/`firewall`/`ppp`. Kalau keduanya dominan, conntrack dan rule yang jadi biang, bukan uplink (+ `/log print where message~"conntrack"`).

## Yang ditolak

- Menaikkan `max-entries` sebagai langkah pertama: hanya menambah RAM terpakai dan memperpanjang susur tabel; akarnya timeout atau torrent.
- Mematikan connection tracking global (`enabled=no`): NAT, firewall stateful, dan fasttrack ikut mati.
- `action=notrack` untuk TCP 443/80 atau UDP yang di-DNAT.
- `layer7-protocol`/`p2p=all-p2p` untuk membatasi torrent.
- Fasttrack tanpa cek queue: ia melewati firewall, mangle, simple queue, dan queue tree `parent=global` — QoS per pelanggan hilang diam-diam.
- `tcp-established-timeout` <30m atau `udp-timeout` <5s, apalagi beberapa timeout sekaligus tanpa baseline `count-only` dan tanpa `/export` nilai lama.
