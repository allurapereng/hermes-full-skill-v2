# CPU CCR1009: ke mana habis, cara menurunkan (ROS 6.49)

Konteks: CCR1009-7G-1C-1S+ (8 core tile, 1 GB), ROS 6.49.23; 741 simple queue, 341 PPPoE, 393 hotspot, 37 filter, 41 mangle (**disabled**), uplink 1 G, 500–800 Mbps malam, CPU 45–65%.

CPU tidak habis "merutekan" 700 Mbps, tapi **mengantrekan** 741 queue dan **membaca tiap paket berkali-kali** (queue → filter → NAT → hotspot → PPP).

## 1. Sumber beban (urut dampak)

| sumber | jumlah | biaya | pangsa |
|---|---|---|---|
| simple queue | 741 | **O(n)/paket**, dicek berurutan (`queuing`,`queue-mgmt`) | **terbesar** |
| hotspot | 393 | per paket: chain, redirect, queue user (`hotspot`) | besar |
| conntrack+NAT | ~20–60k | per koneksi baru; lookup O(1) (`networking`) | sedang |
| PPPoE | 341 | enkapsulasi + queue profil (`ppp`) | sedang |
| filter | 37 | O(n)/paket, stop di match (`firewall`) | kecil |
| mangle | 41 disabled | tak dievaluasi → ~0 | nol |
| DNS | ~700 klien | per **query**, bukan per bit (`dns`) | besar saat penuh |
| logging | debug, `log=yes` | per **baris log** (`logging`) | bisa besar |

Aritmatika: 700 Mbps ≈ 100–120k pps; 741 queue × 100k = puluhan juta cek/detik, 37 filter × 100k = 3,7 juta. **Queue dulu, filter kemudian.**

O(n)/paket: simple queue, chain filter/mangle/nat, address-list. O(1): conntrack, routing. Per event: DNS query, login, log line.

## 2. Ukur (5 menit)

```
/system resource cpu print interval=1   # per core; Ctrl-C
/system resource print                  # cpu-load, cpu-count
/tool profile                           # snapshot per subsistem (~1 s)
```

`/tool profile` ROS 6, kolom **NAME / USAGE**; sampel lebih panjang: `/tool profile duration=10` (ditolak? `/tool profile` lalu `q`).
- `USAGE` = persen **total** semua core; `idle` melengkapinya ke ~100%. 60% di 8 core ≠ satu core penuh. Ukur di jam sibuk; 1 detik menyesatkan.
- `queuing` = kerja per paket; `queue-mgmt` = update statistik queue. `queue-mgmt` tinggi + 741 queue = tabel kebesaran.
- `networking` dominan + `firewall` kecil → biaya di conntrack/NAT/routing, bukan 37 rule.
- Satu core 95%, lain 40% = beban per-flow/IRQ; cek `/system resource irq print` (v6). ROS 6 tak memecah per core di profile (`cpu=all` itu v7).

## 3. FastTrack: penghemat terbesar, jebakan terbesar

`action=fasttrack-connection` di chain forward menandai koneksi; **paket kedua dan seterusnya** dikirim langsung ke interface, melewati jalur mahal. Paket pertama tetap lewat semua.

Dampak: pembeda ~1,5 Gbps (tanpa FT) vs ~9–10 Gbps (dengan FT) satu aliran TCP; pada lalu lintas padat hemat CPU 20–40%.

**Jebakan (dokumentasi resmi):** paket fasttracked melewati `filter`, `connection tracking`, **`simple queue`**, `queue tree parent=global`, `ip traffic-flow`, IP accounting, IPsec, hotspot universal client, VRF. Jadi:

1. **Rate-limit pelanggan berhenti bekerja.** 741 queue — termasuk queue dinamis `/ppp profile` — dilewati; pelanggan dapat kecepatan penuh uplink. Itu definisi FT, bukan bug. `queue tree` parent interface disebut masih kena queue, tapi laporan lapangan banyak yang bypass — uji `/queue tree print stats`.
2. **Mangle tak jalan** → packet-mark hilang → PBR/prioritas/DSCP rusak.
3. **Tak menolong trafik ke router**: DNS, login hotspot, winbox, kontrol PPPoE — semua `input`; FT hanya `forward`.
4. **Urutan fatal**: FT harus **di atas** `accept connection-state=established,related`; kalau di bawah, accept menelan paket dan counter FT tetap 0.

**Jujur:** kalau semua pelanggan di-shape, FT dan rate-limit **saling eksklusif** — pilih satu.

Kecualikan pelanggan (pola aman 6.49):
```
/ip firewall filter
add chain=forward action=accept connection-state=established,related src-address-list=shaped place-before=0
add chain=forward action=fasttrack-connection connection-state=established,related
```
`shaped` = address-list subnet pelanggan (`/ip firewall address-list add list=shaped address=10.10.0.0/16`); FT selektif pakai `src-address-list=unlimited`. Jangan FT trafik hotspot/IPsec. Cek `/ip firewall filter print stats` (counter FT naik) dan `/queue simple print stats` (rate pelanggan di-shape **tidak** boleh 0).

## 4. Matikan / kurangi

```
/ip service print
/ip service disable telnet,ftp,www,api,api-ssl
/ip service set winbox address=<IP-admin>/32
/ip service set ssh address=<IP-admin>/32
/tool bandwidth-server set enabled=no
```
- `www` hanya WebFig; login hotspot dilayani servis hotspot — mematikan `www` tidak memutus login hotspot.
- `api`/`api-ssl`: jangan matikan kalau billing (Mikhmon) memakainya; batasi `address=`.
- Lain-lain: `/tool torch`, `/tool sniffer`, `/tool graphing interface print`, `/system scheduler print`, `/ip proxy`.

Logging (mahal: per baris, menulis RAM/disk):
```
/system logging print
/ip firewall filter print where log=yes
/system logging action set memory memory-lines=500 memory-stop-on-full=no
```
`topics=debug` = pembakar CPU nomor satu di daftar log; hapus. `log=yes` di rule `drop` (invalid/bogon) menulis satu baris **per paket** — saat serangan. Hapus, atau pindah ke `/ip firewall raw` tanpa log. `disk`/`remote` > `memory`.

DNS (per query; 700 klien menembak router terus):
```
/ip dns print
/ip dns static print where regexp!=""
/ip dns set cache-size=10240 cache-max-ttl=12h max-concurrent-queries=800
```
- Hotspot mengintersep port 53 → **semua** query pelanggan masuk CPU; ini yang membesarkan baris `dns`. Tanpa filter: lepas intersepsi DNS hotspot — `dns` turun, kontrol hilang.
- Static DNS ber-`regexp` dievaluasi tiap query; ganti nama persis, blokir pakai `address=0.0.0.0` + nama exact. Cache 9900–10240 KiB + TTL 12h memotong query upstream.

## 5. Urutan optimasi (dampak, bukan teori)

| # | langkah | turun | risiko |
|---|---|---|---|
| 1 | Ukur `cpu print interval=1` + `tool profile` di jam sibuk | 0 | nol |
| 2 | Matikan pembakar konstan: torch/sniffer/graphing, debug, `log=yes`, layanan terbuka | 3–10% | nol |
| 3 | Higiene firewall: drop bogon/scan di `/ip firewall raw prerouting` (sebelum conntrack), hapus `layer7`/`content`, rule sering-match ke atas | 5–15% | rendah |
| 4 | **741 simple → 2–6 queue tree PCQ per grup paket** (atau queue di ppp/hotspot profile) | **15–35%** | sedang |
| 5 | FastTrack **selektif** hanya trafik tanpa queue | 10–30% trafik itu | tinggi |
| 6 | Pisah peran: hotspot ke perangkat lain, CCR1009 khusus PPPoE/routing | 25–40% | sedang |
| 7 | Ganti perangkat (CCR2004/CCR2116) kalau >800 Mbps tetap dengan queue | plafon baru | tinggi |

Langkah 4 > 5; 5 tak bisa penuh selama pelanggan di-shape.

Contoh: `/queue type add name=pcq-grup kind=pcq pcq-rate=0 pcq-classifier=dst-address` + `/queue tree add name=DL parent=<LAN> max-limit=800M queue=pcq-grup`; upload pakai `pcq-upload-default`, `parent=<WAN>`. Tanpa `packet-mark` item cocok ke semua paket di parent — cek byte naik di `/queue tree print stats` sebelum hapus simple queue. `pcq-rate=0` = bagi rata; isi per grup untuk batas.

## 6. Verifikasi sebelum/sesudah

```
/system resource cpu print interval=1        # rata-rata + core tertinggi
/tool profile duration=10                    # USAGE per subsistem, jam sama
/ip firewall connection print count-only     # ukuran conntrack
/queue simple print stats                    # rate pelanggan masih jalan?
/ip firewall filter print stats              # counter rule fasttrack naik?
```
Bandingkan pada **throughput sama** (`/interface monitor-traffic interface=<uplink> once`): 65% pada 400 Mbps ≠ 65% pada 700.

## Yang ditolak

- "`/ip firewall raw` v7-only" — salah; ada sejak 6.36 (raw table, CLI only), ada di 6.49.
- "FastTrack tidak didukung di CCR1009" — salah; didukung, penghemat terbesar; jebakannya di §3.
- "41 mangle memakan CPU" — semua disabled, biayanya nol.
- "37 filter rule penyebab CPU tinggi" — ≈3,7 juta cek/detik, kecil; mahal bila ada `layer7`/`content`/address-list besar.
- "Matikan conntrack untuk hemat CPU" — ditolak: NAT, queue, hotspot butuh conntrack; yang benar mengurangi paket **sebelum** conntrack lewat raw.
- "Ganti kind ke pcq untuk 741 queue yang sama" — jumlah tetap 741, O(n) tak berubah; yang turun harus **jumlah** queue.
