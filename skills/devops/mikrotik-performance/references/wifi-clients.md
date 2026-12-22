# Klien WiFi Berat: yang BISA dan TIDAK BISA dilakukan router

Konteks: CCR1009, PPPoE **341** + hotspot **393**, uplink **1 Gbit** (sfp1G VLAN13), AP terpisah.
Router ini **bukan** yang mengatur udara.

## 0. Batas tegas (baca dulu sebelum menyalahkan router)

| Hanya ada di AP — router tidak punya perintahnya | Bisa di router |
|---|---|
| airtime, Airtime Fairness, CCQ/RSSI, retry rate | rate-limit per klien (L3) |
| channel, lebar kanal, band steering, 802.11k/v/r | burst + CIR + prioritas antrean |
| WMM/EDCA, min basic rate, multicast-to-unicast | cache DNS |
| jumlah klien per radio, aggregation, guard interval | menolak broadcast/multicast antar-port |
| | batas conntrack per IP |

Kalau AP memakai 80 MHz di 2,4 GHz atau 40 klien satu radio, tidak ada perintah ROS
yang memperbaikinya. Router hanya bisa membuat **sisa yang sampai ke klien** terasa ringan.

## 1. Rate-limit per klien (hotspot & PPPoE)

Format: `rx/tx burst-rx/tx threshold-rx/tx time-rx/tx priority limit-at-rx/tx`.
**rx = arah dari klien (upload), tx = ke klien (download).**

```
/ip hotspot user profile set "default" rate-limit="1500k/1500k 6M/6M 1200k/1200k 8/8 8 384k/384k"
/ppp profile set "<nama profil>" rate-limit="10M/10M 20M/20M 8M/8M 8/8 6 2M/2M"
```

Angka wajar untuk 393 klien di 1 Gbit: **base 1,5 M**, burst 6 M selama 8 dtk, CIR 384 k.

| Parameter | Nilai | Alasan |
|---|---|---|
| base | 1500k/1500k | 393 × 1,5 M = **590 M ≈ 59% uplink**; sisa untuk 341 PPPoE |
| burst | 6M/6M | halaman 600 KB = 4,8 Mbit: 3,2 dtk di 1,5 M vs **0,8 dtk di 6 M** |
| burst-threshold | 1200k | harus **< burst**, kalau terbalik burst tak pernah aktif |
| burst-time | 8/8 | 20+ dtk membuat klien kenyang terus dan menggeser yang lain |
| priority | 8 | angka besar = prioritas rendah |
| limit-at (CIR) | 384k/384k | jaminan minimum saat jaringan padat |

Jangan 4 M base: 393 × 4 M = 1,57 G > uplink → semua klien lambat bersamaan.
`shared-users` >1 berarti satu voucher dipakai 3–4 device dan limitnya dibagi.

## 2. Broadcast / multicast noise (mDNS, SSDP, NetBIOS, DHCP storm)

**Ukur dulu.** Counter broadcast hanya ada di port **fisik**, bukan di `vlan30`:

```
/interface ethernet print stats
/tool torch interface=ether3 port=67 duration=10     # DHCP
/tool torch interface=ether3 port=1900 duration=10   # SSDP
/tool torch interface=ether3 port=5353 duration=10   # mDNS
/tool torch interface=ether3 port=137 duration=10    # NetBIOS
/ip dhcp-server lease print count-only
```

Ambang `rx-broadcast` (selisih 10 dtk): **<100 pps wajar · 100–500 ramai ·
>500 storm · >2000 wifi praktis mati**. DHCP >50 pps = lease terlalu pendek atau
ada loop. mDNS/SSDP >20 pps = ada TV/STB/Chromecast yang giat.

Aturan aman (DHCP & ARP tidak dibunuh):

```
/ip firewall filter add chain=input protocol=udp dst-port=5353,1900,137,138 action=drop comment="noise ke router"
/interface bridge filter add chain=forward in-interface=ether3 mac-protocol=ip packet-type=broadcast ip-protocol=udp dst-port=67,68 action=accept comment="DHCP"
/interface bridge filter add chain=forward in-interface=ether3 mac-protocol=ip packet-type=broadcast action=drop comment="sisa broadcast IPv4"
/interface bridge filter add chain=forward in-interface=ether3 mac-protocol=ip dst-mac-address=01:00:5E:00:00:FB action=drop comment="mDNS"
/interface bridge filter add chain=forward in-interface=ether3 mac-protocol=ip dst-mac-address=01:00:5E:7F:FF:FA action=drop comment="SSDP"
/ip dhcp-server set "servervlan300" lease-time=1d
```

Urutan penting: rule `accept` DHCP harus **di atas** rule `drop` broadcast.
`mac-protocol=ip` membuat ARP (`mac-protocol=arp`) tidak tersentuh.
Rule bridge hanya cocok kalau ether3 anggota bridge (`/interface bridge port print`);
bridge filter memaksa jalur software — bandingkan `/tool profile`.

Batas jujur: broadcast yang sudah berada di L2 yang sama tetap dikirim AP ke udara.
Router hanya bisa memotong yang **melewati dirinya**, plus berhenti memproduksi
sendiri (lease panjang = renewal DHCP jauh lebih jarang).

## 3. Cache DNS = pengurang "berat" paling langsung

Satu halaman modern menyentuh **15–40 domain**. Tiap cache miss menambah 30–80 ms
(RTT ke resolver upstream) sebelum TCP/TLS dimulai: cold cache = 0,5–1,5 dtk ekstra
per halaman, hit rate 85%+ setelah hangat.

```
/ip dns print                                    # cache-size vs cache-used (KiB)
/ip dns set cache-size=9900 cache-max-ttl=12h max-concurrent-queries=800
/ip dns cache all print count-only               # jumlah entri
/ip dns cache flush
/ip firewall nat add chain=dstnat protocol=udp dst-port=53 in-interface=vlan30 action=redirect to-ports=53 comment="paksa DNS ke router"
/ip firewall nat add chain=dstnat protocol=tcp dst-port=53 in-interface=vlan30 action=redirect to-ports=53
```

`cache-used` ≥85% `cache-size` = naikkan. Klien ber-8.8.8.8 melewati cache; redirect di atas yang mengembalikan.

## 4. QUIC / UDP 443

```
/ip firewall connection print where protocol=udp
```

Yang terlihat: banyak baris `udp ... :443` dengan timeout **180 dtk** (udp-stream) yang
tetap 3 menit setelah aplikasi tutup → conntrack bengkak; `torch` cuma lihat udp.

- **Mitos**: QUIC menembus rate-limit. Tidak. Simple queue bekerja per-IP, bukan
  per-flow. Yang hilang adalah *klasifikasi* (`tls-host` tidak cocok) dan visibilitas.
- **Blokir**: `... chain=forward protocol=udp dst-port=443 action=reject reject-with=icmp-port-unreachable`
  → Chrome/YouTube fallback ke TCP dalam ~100–400 ms. Konsekuensi nyata: di wifi
  lossy, TCP kena head-of-line blocking sehingga video justru lebih tersendat, dan
  CPU CCR naik karena menangani lebih banyak TCP.
- **Biarkan**: pilihan default kalau uplink bersih; queue tetap jalan, Anda hanya
  kehilangan detail per-domain.
- Jangan `action=drop` tanpa reject: klien menunggu timeout ~300 ms–3 dtk di setiap
  koneksi baru sebelum fallback.

## 5. Batas koneksi per klien (conntrack per IP)

```
/ip firewall filter add chain=forward protocol=tcp tcp-flags=syn connection-state=new connection-limit=500,32 action=drop comment="cap 500 koneksi/IP"
/ip firewall connection print count-only
/ip firewall connection print count-only where src-address=192.168.30.5
```

Angka: Chrome membuka ~6 koneksi/host × 20–40 host = **120–240**. Jadi 500 aman,
tetapi 200 akan memutus browsing normal. 800+ hanya untuk torrent/P2P.
Matcher `connection-limit` mahal → wajib dipasangkan `tcp-flags=syn connection-state=new`,
dan taruh sebelum rule `fasttrack` agar hanya SYN yang dinilai.

Ambang total: `>150.000` baris di RAM 2 GB mulai berbahaya — CCR menolak koneksi baru
dan semua klien terasa lag serentak.

## 6. Sepuluh pemeriksaan cepat "kenapa klien ini lag"

| # | Perintah | Ambang / arti |
|---|---|---|
| 1 | `/system resource print` | `cpu-load` >60% → plafon CPU |
| 2 | `/interface ethernet print` | bukan `1Gbps`/full-duplex → fisik |
| 3 | `/interface print stats` | `tx-drop`/`rx-drop` naik → link jenuh |
| 4 | `/interface ethernet print stats` | `rx-broadcast` >500 pps → noise L2 |
| 5 | `/interface monitor-traffic interface=<uplink> once` | >850 M terus = uplink penuh |
| 6 | `/queue simple print stats` | `dropped` naik + `queued-bytes` >64k |
| 7 | `/ip firewall connection print count-only` | >150k total; per IP >500 |
| 8 | `/ip dns print` | `cache-used` ≥85% `cache-size` |
| 9 | `/ip hotspot active print` / `/ppp active print` | `uptime` <5 menit berulang = flap |
| 10 | `/tool torch interface=vlan30 src-address=<ip> duration=15` | satu klien >30% trafik VLAN |

Kalau #1–#5 bersih tetapi klien tetap lag, penyebabnya di radio: minta RSSI/CCQ/airtime
dari AP. Router tidak bisa melihat angka itu.

## Yang ditolak

- Tidak menyentuh router; semua perintah untuk ditempel operator.
- Tidak menulis `SKILL.md`.
- Tidak menyarankan tuning airtime/channel/band steering dari router — perintah itu tidak ada di RouterOS dan bukan wewenang router.
- Tidak menyarankan blokir seluruh multicast `01:00:5E:00:00:00/...`, karena `server7olt` bisa membawa IPTV.
- Tidak pernah memblokir DHCP (67/68) atau ARP dalam aturan broadcast.
- Tidak mengarang angka klien/throughput yang tidak diukur di router ini.
