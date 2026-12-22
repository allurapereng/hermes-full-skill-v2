# Profil PPPoE: rate-limit yang tidak membebani CPU

Acuan: CCR1009, ROS 6.49.23, 341 PPPoE aktif, 741 queue simple, CPU 45–65%. Angka di bawah contoh;
cocokkan dengan `/queue type print` dan `/ppp profile print detail` di router.

## 1. Anatomi rate-limit di `/ppp profile`

Satu string, token dipisah spasi, **urutan tetap** (yang dilewati harus diisi `0`, bukan dihapus):

```
rate-limit=rx/tx  rxBurst/txBurst  rxThr/txThr  rxTime/txTime  priority  rxMin/txMin
```

| token | nama | arti |
|---|---|---|
| ke-1 | rx-rate / tx-rate | max-limit (MIR). **rx = arah klien→router (upload klien)**, tx = router→klien (download) |
| ke-2 | burst-limit | plafon sementara saat burst aktif |
| ke-3 | burst-threshold | saklar burst: aktif selama rata-rata < angka ini |
| ke-4 | burst-time | jendela rata-rata, **detik** (bukan durasi burst) |
| ke-5 | priority | 1 (tertinggi) … 8 (terendah), satu angka untuk dua arah |
| ke-6 | limit-at | CIR: jatah yang dijamin saat antrean induk penuh |

Angka dalam **bit per detik**; `k`=1.000, `M`=1.000.000. Jadi `20M` = 20.000.000 bit/s = 2,5 MB/s.

Paket 20 Mbps simetris, contoh lengkap:

```
/ppp profile set 2 rate-limit="20M/20M 40M/40M 30M/30M 8/8 3 4M/4M" queue-type=default-small
```

Perhitungan untuk angka itu:

- 20M selama 8 dtk = 20 MB — satu update aplikasi.
- Burst terpanjang = `threshold × burst-time / burst-limit` = 30M × 8 / 40M = **hingga 6 dtk** di 40M,
  lalu turun ke 20M. Data yang lewat saat burst = 40M × 6 / 8 = **30 MB**.
- "Tabungan" burst = `(burst-limit − threshold) × burst-time / 8` = 10M × 8 / 8 = **10 MB**; habis
  dipakai, diisi ulang hanya saat queue idle.
- Rata-rata dihitung tiap `burst-time/16` = 0,5 dtk, atas jendela 8 dtk.
- Paket asimetris 20/5 **ditulis** `5M/20M` (upload dulu). Tertukar = pelanggan dapat 5M download.

## 2. Kenapa profil PPP melahirkan queue dinamis

Setiap sesi PPPoE aktif dengan rate-limit tidak nol dibuatkan simple queue dinamis (flag `D`,
nama `<pppoe-username>`), **satu per arah**. Jadi 341 sesi × 2 = **682 queue**; sisa 741 − 682 = **59**
queue bukan dari PPP (hotspot/manual) — pastikan dengan `count-only`, jangan diasumsikan.
`rate-limit=20M` (satu angka) hanya membuat satu queue: satu arah tanpa limit.

Queue lahir/mati saat connect/disconnect; hujan reconnect = churn tambah/hapus queue di CPU. Cek:

```
/queue simple print where name~"<pppoe-"
/queue simple print count-only where name~"<pppoe-"
/ppp active print count-only
```

## 3. Burst yang benar

Aturan main (dari manual): burst aktif selama rata-rata `burst-time` terakhir **di bawah**
`burst-threshold`; begitu menyentuh threshold, rate jatuh ke max-limit. Rekomendasi: burst-limit 2×
max, threshold 1,5× max, burst-time 8–16 dtk (8 untuk paket ≤50M, 16 untuk paket besar yang jarang
dipakai penuh).

Efek yang dirasakan: beberapa detik pertama 40 Mbps (halaman langsung terbuka, speedtest "kencang"), lalu
duduk stabil di 20 Mbps. Itu asal perasaan "cepat di awal, stabil sesudahnya" — bukan bug, bukan
bonus permanen.

Peringatan jujur: threshold 1,5× max membuat unduhan panjang tidak berhenti di 20M — queue berayun
40M ↔ 20M dengan rata-rata mendekati threshold, jadi **laju mantap ±1,5× paket**. Kalau uplink tidak
mampu (341 × 30M = 10,2 Gbps), pakai `threshold = max-limit` atau 1,1×: laju mantap terkunci di 20M
dan burst hanya kembali setelah idle. Syarat: `threshold < burst-limit`; `burst-time=0` mematikan burst.

## 4. Prioritas 1–8

`priority=1` dilayani dulu saat uplink penuh, 8 paling akhir. Prioritas tidak menambah kecepatan
saat link lega, hanya menentukan pemenang saat rebutan.

Kebijakan yang masuk akal: paket **kecil** diberi prioritas **lebih tinggi** karena trafik absolutnya
kecil, sehingga semburan 1–2 MB-nya tidak tertahan di belakang pelanggan 100M yang sedang unduh.

| paket | priority | alasan |
|---|---|---|
| 15–20M | 3 | trafik kecil, latensi terasa |
| 30–40M | 4 | netral |
| 50–100M | 6 | bulk, boleh menunggu |
| voucher/hotspot | 7 | paling elastis |

Jaga ≤60–70% pelanggan di priority 1–3; kalau semua priority 1, tidak ada yang berprioritas.
Prioritas per aplikasi (VoIP/DNS) tidak bisa dari profil PPP — perlu mangle + queue tree, terlalu
mahal untuk 341 pelanggan.

## 5. Mitigasi CPU: jumlah queue vs queue-type

- 682 queue ≈ 682 kelas HTB + 682 FIFO. `default-small` (pfifo) = satu linked list per queue:
  enqueue/dequeue O(1), tanpa hashing — termurah.
- `pcq-*` per pelanggan = tabel hash per queue: 341 × 2 × pcq-limit 50 ≈ **34.100 slot** plus
  klasifikasi tiap paket. Salah alat untuk per-user.
- Aturan: **per-user → pfifo; agregat → pcq.** Jangan pernah
  `queue-type=pcq-upload-default` di profil PPP 341 user.
- `pfifo-limit` kekecilan = drop dan TCP turun; 50–100 cukup untuk paket ≤100M.
  Baca `/queue type print`: nama tipe tidak menjamin isinya.

Pindah ke queue tree hanya kalau salah satu ini benar:

1. butuh induk agregat (uplink/VLAN) dengan pcq agar adil antar pelanggan;
2. **fasttrack harus tetap aktif** — fasttrack melewati simple queue dan queue tree `parent=global`,
   tapi **tidak** melewati queue tree `parent=<interface>`;
3. butuh shaping per VLAN, bukan per user.

Pindah 341 user ke queue tree butuh ~682 packet-mark mangle: **menambah** CPU. Target otomatis dari
interface PPPoE sekarang justru termurah.

## 6. Kesalahan umum

| kesalahan | akibat |
|---|---|
| max-limit tanpa limit-at | saat uplink penuh semua rebutan FIFO; CIR realistis ≤ 2,93 Mbps/user di uplink 1G (1000/341). `limit-at=4M` × 341 = janji 1,36 Gbps yang tak ada |
| hanya satu angka (`20M`) | satu arah saja yang dibatasi, arah lain bebas |
| rx/tx tertukar | paket 20/5 jadi 5M download |
| burst 3–4× max | 341 × 60–80M = 20–27 Gbps permintaan; buffer uplink penuh, latency naik, burst jadi norma |
| `threshold ≥ burst-limit` | burst tidak pernah aktif |
| `burst-time` 30–60 dtk | burst berlangsung 20–45 dtk, pelanggan merasa dapat "unlimited" lalu kecewa |
| profil tanpa `queue-type` | memakai tipe `default`; kalau pernah diubah ke pcq, 682 queue jadi berat; kalau pfifo-limit 10, throughput drop |
| nama profil duplikat (`15MB/15MB`) | `set [find name=...]` bisa mengenai objek salah — pakai nomor dari `print` |

## 7. Verifikasi (5 perintah)

| # | perintah | dibaca | sehat |
|---|---|---|---|
| 1 | `/ppp profile print detail` | rate-limit, queue-type tiap profil | semua 6 profil punya 6 token + queue-type |
| 2 | `/queue simple print count-only where name~"<pppoe-"` | jumlah queue dinamis | ≈ 2× `/ppp active print count-only` |
| 3 | `/queue simple print stats where name~"<pppoe-budi>"` | rate, dropped, queued | rate ≤ max+burst, dropped kecil, queued 0–5 |
| 4 | `/interface monitor-traffic "<pppoe-budi>" once` | throughput nyata interface | sama dengan rate queue; beda jauh = queue dilewati fasttrack |
| 5 | `/system resource print` lalu `/tool profile duration=5` | cpu-load, fungsi pemakan CPU | cpu-load turun setelah queue-type diseragamkan; `queue` bukan pemuncak |

Queue rate ~0 padahal pelanggan jalan = fasttrack: cek
`/ip firewall filter print stats where action=fasttrack-connection`; angka naik = trafik melewati
queue. Jangan `print stats` seluruh 682 queue saat CPU 45–65% — filter satu nama.

## Yang ditolak

- Tidak menyentuh router dan tidak membaca keadaan live: 341/741/45–65% adalah laporan, bukan hasil
  ukur; semua angka di sini contoh yang wajib dicocokkan.
- Menolak menyimpulkan 59 queue sisa itu hotspot tanpa `count-only` — bisa juga queue manual.
- Menolak burst > 2× atau burst-time > 16 dtk meski permintaannya "biar terasa kencang": uplink 1G
  tidak mampu 13,6 Gbps burst agregat.
- Menolak `pcq-*` sebagai queue-type profil PPP untuk 341 pelanggan.
- Menolak memindahkan seluruh user ke queue tree dengan mangle per user (682 rule) sebagai "hemat CPU".
- Menolak `print stats` massal 682 queue pada CPU 45–65% sebagai "verifikasi".
- Menolak `:tonum` atas properti `rate` (string "1.2Mbps") untuk menjumlah throughput — hasilnya salah.
- Menolak angka `limit-at` besar sebagai "jaminan": CIR hanya nyata kalau jumlahnya ≤ kapasitas uplink.
