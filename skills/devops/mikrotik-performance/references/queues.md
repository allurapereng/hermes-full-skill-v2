# Antrian agar klien tidak lag — ROS 6.49

Baseline: CCR1009-7G-1C-1S+, ROS 6.49.23 (`tile`), uplink 1 Gbit, trafik 500–800 Mbps, 341 PPPoE,
393 hotspot online, 741 simple queue, 0 queue tree.

**Gerbang:** `/ip firewall filter print where action=fasttrack-connection`

FastTrack melewati simple queue & queue tree `parent=global`. **On** → 741 simple queue praktis tak
men-shape trafik established; pembatas nyata hanya `rate-limit` profil PPP/hotspot. **Off** → tiap
paket dicek berurutan ke daftar queue; CPU jadi plafon sebelum uplink.

## 1. Simple queue vs queue tree

| | simple queue | queue tree |
|---|---|---|
| Model | 1 baris = 1 kelas HTB di root `global` (741 = 1.482 kelas), cocok berurutan | 2–6 entri: agregat + anak, 1 hash PCQ |
| CPU | linear, 741 baris @ ~111k pps/arah | 1 pencarian/paket + 3 aturan mangle |
| FastTrack | di-bypass | `parent=global` di-bypass; `parent=<iface>` jalan |
| Tepat untuk | <50 target, policing per-IP persis, uji cepat | >100 pelanggan, agregat/fairness (kasus ini) |

Tree lebih murah karena jumlah objeknya tetap: 741 baris dicocokkan per paket, satu PCQ meng-hash
alamat. Ukur selisihnya per router.

## 2. Kenapa pfifo default buruk untuk trafik interaktif

Default pabrik: `default`/`ethernet-default` pfifo **50** pkt, `default-small` **10**; wireless/hotspot sfq.

**Tail drop** — saat penuh, paket terbaru dibuang: DNS, ACK, game. Satu unduhan mengisi FIFO 50
paket dan menendang paket interaktif di belakangnya (global synchronization).

**Bufferbloat** — delay berdiri = isi buffer ÷ laju; 50 pkt × 1500 B = 600 kbit:

| laju | 10 pkt | 50 pkt | 200 pkt |
|---|---|---|---|
| 5 Mbps | 24 ms | 120 ms | 480 ms |
| 10 Mbps | 12 ms | 60 ms | 240 ms |

Buffer besar menaikkan angka speedtest, bukan rasa: "10 Mbps penuh tapi lag".

### Memilih `pfifo-limit`: BDP adalah lantai, bukan selera

Buffer harus memuat satu jendela TCP penuh (BDP = laju × RTT), kalau kurang, TCP kehilangan jendela
dan throughput justru turun walau latency terlihat bagus. Hitung BDP dalam paket 1500 B:

| laju | BDP @RTT 40 ms | → pfifo-limit minimum |
|---|---|---|
| 7 Mbps | ≈ 23 pkt | 25 |
| 15 Mbps | ≈ 50 pkt | 30 (BDP penuh tak wajib; multi-aliran menutupi) |
| 40 Mbps | ≈ 133 pkt | 40 |
| 100 Mbps | ≈ 333 pkt | 50 (default) |

Angka operasional yang dipakai: **paket ≤15 Mbps → 30 · 20–40 Mbps → 40 · 100 Mbps → 50 ·
profil hotspot (klien kecil) → 40**. Satu angka untuk semua: **30**. Jangan turun ke 10–15 untuk paket
di atas 10 Mbps — itu memotong throughput, bukan menghilangkan lag.

Uji kebenarannya, bukan percaya hitungan: tempel angka, lalu `/ping 1.1.1.1 count=20 interval=0.2`
saat ada klien mengunduh besar. RTT terisi tetap < 30 ms = buffer pas. Kalau masih >100 ms meski limit
sudah 30, antriannya **bukan** di queue pelanggan melainkan di uplink yang belum di-shape (§4 poin 1).

| kind | parameter | pakai untuk |
|---|---|---|
| `pfifo` | `pfifo-limit` (paket) | termurah, tail drop; queue pelanggan ber-limit kecil, iface 1G |
| `sfq` | `sfq-perturb`, `sfq-allot` | hash 4-tuple → 1024 sub-stream RR (total 128 pkt); tanpa AQM |
| `red` | `red-limit`, `red-min/max-threshold`, `red-avg-packet`, `red-burst` | AQM drop acak; backbone, bukan per pelanggan |
| `pcq` | `pcq-classifier/-rate/-limit/-total-limit/-burst-*/-*-mask` | fairness per alamat + plafon sub-stream → kasus ini |
| `mq-pfifo` | `mq-pfifo-limit` | multicast/IPTV |

## 3. PCQ untuk 341 PPPoE + 393 hotspot

```
/queue type add name=pcq-dn-1g kind=pcq pcq-classifier=dst-address pcq-rate=0 pcq-limit=32 pcq-total-limit=3072
/queue type add name=pcq-up-1g kind=pcq pcq-classifier=src-address pcq-rate=0 pcq-limit=32 pcq-total-limit=2048
/queue type add name=pcq-guest kind=pcq pcq-classifier=src-address pcq-rate=15M pcq-limit=24 pcq-total-limit=3072

/ip firewall mangle add chain=forward out-interface=<uplink> packet-length=0-120 action=mark-packet new-packet-mark=up-fast passthrough=no
/ip firewall mangle add chain=forward out-interface=<uplink> action=mark-packet new-packet-mark=up-bulk passthrough=no
/ip firewall mangle add chain=forward in-interface=<uplink> action=mark-packet new-packet-mark=dn-bulk passthrough=no

/queue tree add name=up-fast parent=global packet-mark=up-fast max-limit=120M limit-at=20M priority=1 queue=pcq-up-1g
/queue tree add name=up-bulk parent=global packet-mark=up-bulk max-limit=780M priority=8 queue=pcq-up-1g
/queue tree add name=dn-bulk parent=global packet-mark=dn-bulk max-limit=900M queue=pcq-dn-1g
```
Satu paket hanya punya **satu** mark, jadi urutan mangle = desain: paket kecil → `up-fast`,
sisanya jatuh ke `up-bulk`/`dn-bulk`. Tanpa mark, satu entri `parent=global` menelan semua paket dan
entri kedua kosong.

| parameter | nilai | alasan |
|---|---|---|
| classifier | down `dst-address`, up `src-address` | klien = tujuan download / sumber upload; 734 sub-stream |
| `pcq-rate` | 0 | plafon sudah di profil PPP/hotspot; 0 = sisa dibagi rata (`pcq-guest` 15M untuk voucher tanpa limit) |
| `pcq-limit` | 32 | **KiB per sub-stream, bukan paket**: 26 ms @10M, 52 ms @5M, 13 ms @20M; default 50 KiB = 82 ms di 5M |
| `pcq-total-limit` | 3072 down / 2048 up | 28 ms @900M down, 42 ms @400M up; default 2000 KiB = 18 ms, tipis untuk 734 stream |
| `pcq-*-address-mask` | 32 | 1 pelanggan = 1 /32; `/24` bikin 1 RT jadi 1 stream |

Rumus: `pcq-limit ≈ 0,128 × delay_ms × laju_Mbps` (KiB). `900M` bukan 1000M: sisakan ~10% untuk ACK/overhead/pppoe.

## 4. Prioritas (DNS/ACK/paket kecil)

`priority=1..8` (1 tercepat) berlaku di dalam parent yang sama dan hanya terasa kalau parent itulah
bottleneck sebenarnya.

Aturan pertama §3 = jalur cepat: `packet-length=0-120` menangkap ACK (40–52 B), DNS (<100 B), dan
keepalive game; VoIP G.711 20 ms ≈ 200 B → entri `121-300` dengan mark sendiri. `limit-at=20M` =
jatah minimum yang dijamin HTB, `max-limit=120M` = plafon agar kelas cepat tak menelan uplink;
`780M + 120M = 900M`, tidak over-subscribe.

**Kenapa prioritas tanpa limit tidak menolong:**
1. Butuh antrian sebagai bottleneck: di 1000M queue tak menumpuk; antrian nyata ada di buffer
   modem/OLT/AP dan paket di sana tak bisa didahulukan.
2. Tanpa `limit-at` tak ada jaminan — 8 kelas `priority=1` saling mengalahkan, dan kelas cepat
   tanpa `max-limit` bisa diisi unduhan lalu jadi korban dirinya sendiri.
3. Tak menyembuhkan airtime wifi: klien 2 Mbps mengantre 6 ms/paket 1500 B di udara — perlu limit
   per klien di AP/profil.
4. Mark butuh fasttrack mati (mark kosong untuk established): pilih CPU atau granularitas; tanpa
   fasttrack CPU >60% → jangan dimatikan.

## 5. Burst — jangan over-subscribe

`burst-time` = jendela rata-rata (10s), bukan durasi burst: selama rata-rata < `burst-threshold`,
laju boleh naik ke `burst-limit`. Kredit per pelanggan = `(burst-limit − threshold) ×
burst-time`; batas aman `N ≈ uplink ÷ (burst-limit − threshold)`.

Paket 10M @ 15M/10M/8s → kredit 5M × 8 s = **5 MB**/pelanggan. Uplink 900M → maksimum 180 pelanggan
burst bersamaan, padahal 393 hotspot bisa online serentak (393 × 5 MB = 1,9 GB vs 900 MB/8 detik) —
sisanya dipotong parent: klien melihat throughput jatuh, bukan burst.

Angka yang masuk: selisih ≤ 900M ÷ 393 ≈ **2,2M** → `burst-limit=12M burst-threshold=10M
burst-time=4s`. Ragu → `pcq-burst-*=0`, burst di parent: `burst-limit=950M burst-threshold=800M`.

## 6. Migrasi 741 simple queue → tree tanpa menyentuh billing

Billing menyentuh `/ppp/secret` dan `/ppp/profile rate-limit`; yang diubah hanya `/queue/*`,
`/queue/type`, dan mangle penanda.

1. **Backup**: `/system backup save name=pre-queue`, `/export file=pre-queue`, simpan
   `/queue simple print detail` — 741 baris itu rollback.
2. **Tentukan dunia** dari gerbang fasttrack. On + CPU <50%: jangan dimatikan; cukup disable simple
   queue yang menumpuk di atas rate-limit profil (dua pembatas = throughput turun).
3. **Bangun objek baru mati dulu**: queue type PCQ + mangle (§3) + `/queue tree add ... disabled=yes`.
4. **Uji satu profil**: salin profil asli ke profil uji + 1 secret, lalu
   `/queue tree add name=pilot-dn parent=<pppoe-useruji> max-limit=10M queue=pcq-dn-1g` (plus
   `pilot-up` 2M) — parent = interface sesi, hanya pelanggan itu kena. 30 menit unduh + ping,
   bandingkan RTT/throughput vs kondisi lama.
5. **Canary 100 pelanggan**: enable `up-bulk`/`dn-bulk` tanpa mengubah profil (rate-limit profil
   tetap jalan), lalu disable 100 simple queue yang menumpuk di atasnya. Tunggu 1 jam, cek §7.
6. **Matikan, jangan hapus**: `/queue simple disable [find]`; `remove` setelah 7 hari bersih.
7. **Rollback satu menit**: `/queue tree disable [find]` → `/queue simple enable [find]` → enable
   lagi `fasttrack-connection` bila langkah 2 mematikannya.

## 7. Verifikasi (sebelum & sesudah)

```
/queue tree print stats
/queue simple print stats where disabled=no
/tool profile duration=10
/interface ethernet print stats
/ping 1.1.1.1 count=50 interval=0.2
```
- `print stats` → `rate packet-rate queued-bytes queued-packets bytes packets dropped`; `dropped`
  naik terus = buffer/parent kekecilan, `queued-bytes` tinggi = bufferbloat.
- `/tool profile` memecah CPU per proses (`queuing`, `firewall`, `mangle`) — cara sah menjawab
  "simple queue vs tree lebih mahal mana". `tx-drop` di `/interface ethernet print stats` = drop di
  ring hardware, bukan queue.
- Ping router = router→upstream. Uji dari klien: ping 8.8.8.8 sambil unduh, selisih RTT
  terisi vs kosong <30 ms.

## Yang ditolak

- **CAKE / fq-codel / codel** — sejak 7.1beta3, tak ada di 6.49; pakai `pcq`/`sfq`/`red`.
- **`pcq-limit` dianggap paket** — di ROS6 satuannya KiB (default 50 KiB, total 2000 KiB).
- **`mq-pfifo` untuk lag unicast** — itu multicast.
- **"priority=1 menjamin bandwidth"** — tanpa `limit-at` cuma urutan keluar.
- **packet-mark di tree sambil fasttrack hidup** — mark hilang saat established.
- **Menghapus `rate-limit` profil "supaya tidak dobel"** — itu kontrak billing.
- **`only-hardware-queue` di uplink lalu berharap shaping** — tak ada software queue.
- **Burst sebagai kapasitas** — 734 klien : 1 Gbit, kredit mustahil dibayar serentak.
- **Menaikkan `pfifo-limit` mengejar throughput** — yang naik cuma angka speedtest.
- **Menurunkan `pfifo-limit` sampai 10–15 di paket >10 Mbps** — buffer < BDP memotong throughput; lag yang tersisa berasal dari uplink yang tak di-shape, bukan dari queue pelanggan.
