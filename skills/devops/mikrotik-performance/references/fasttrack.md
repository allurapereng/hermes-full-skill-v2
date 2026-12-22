# FastTrack di RouterOS 6.49

**Verdict untuk router ini (CCR1009, 741 simple queue, 341 PPPoE, 393 hotspot): jangan dipakai.**
Fasttrack melewati queue, jadi setiap paket yang di-fasttrack berhenti di-rate-limit. Kalau trafik pelanggan
dikecualikan (wajib), hampir tidak ada sisa trafik forward yang bisa di-fasttrack → hemat CPU ≈ nol.

## 1. Cara kerja

- Berlaku **IPv4 saja**, **chain=forward saja**, **TCP/UDP**. IPv6 tidak punya fasttrack di v6 → tetap jalur lambat.
- Paket **pertama** tiap koneksi menempuh seluruh firewall. Bila match `action=fasttrack-connection`, entri
  conntrack ditandai (flag `F`, properti `fasttrack=yes`); **paket berikutnya** koneksi itu diteruskan handler
  fasttrack dan tidak lagi menempuh jalur lambat.
- Tidak semua paket bisa di-fasttrack (fragmen, kasus tertentu). Karena itu rule fasttrack **selalu** diikuti
  `action=accept connection-state=established,related`, kalau tidak sisa paket kena rule drop di bawahnya.
- NAT tetap benar (SNAT/DNAT), byte/paket tetap dicatat di conntrack.

## 2. Yang dilewati (ini yang menyakitkan)

| Dilewati | Konsekuensi |
|---|---|
| `/ip mangle` (semua mark) | policy routing, mark-routing, mark-packet, parental control mati untuk koneksi itu |
| `simple queue` | rate-limit pelanggan mati |
| `queue tree` | shaping/prioritas mati |
| filter rule **setelah** rule fasttrack | blokir mid-session tidak berlaku sampai conntrack expired |
| hotspot mangle/queue | kontrol & rate-limit user hotspot mati |

Tidak dilewati: `/ip firewall raw` (raw dievaluasi sebelum conntrack — inilah satu-satunya titik drop murah yang
tetap jalan), NAT, routing dasar, conntrack accounting.

## 3. Berapa CPU yang dihemat — ukur sendiri

Jangan percaya angka persen dari forum. Fasttrack hanya memangkas biaya **"paket menempuh ruleset + mangle +
queue"**; pada router ini biaya terbesar justru queue HTB yang tidak disentuhnya.

```ros
/tool profile duration=15          # baseline saat jam sibuk; catat firewall, queue, networking
# ... aktifkan rule §4, tunggu 1-2 menit ...
/tool profile duration=15          # bandingkan
:put [:len [/ip firewall connection find where fasttrack=yes]]
:put [:len [/ip firewall connection find]]
```

- Turun = kolom `firewall` (sedikit `networking`). **Tidak** turun = `queue`.
- Kalau `queue` ≥ `firewall` di baseline, fasttrack bukan jawaban.
- Kalau koneksi fasttrack < ~5% total, hematnya kecil. Itu ukuran Anda, bukan tebakan.

## 4. Kasus kita: 741 simple queue

741 simple queue = 741 HTB yang harus dilihat tiap paket pelanggan. Fasttrack membuat queue itu **tidak pernah
melihat** paket → counter rate 0, klien efektif unlimited. Dua pilihan jujur:

**a) Fasttrack hanya untuk trafik non-pelanggan** (uplink/management). Wajib ada address-list pengecualian:

```ros
/ip firewall address-list add list=shaped address=10.10.0.0/16  comment="PPPoE pelanggan"
/ip firewall address-list add list=shaped address=172.16.0.0/16 comment="hotspot"
/ip firewall address-list add list=shaped address=192.168.88.0/24 comment="mgmt"
/ip firewall filter add chain=forward action=fasttrack-connection \
    connection-state=established,related \
    src-address-list=!shaped dst-address-list=!shaped comment="ft-nonshaped"
/ip firewall filter move [find comment="ft-nonshaped"] destination=0
```

Dua-duanya dinegasi: arah upload (src pelanggan) dan arah download (dst pelanggan) harus sama-sama kena tolak.
Rule `accept established,related` milik defconf tetap tepat di bawahnya.

**b) Yang saya sarankan: fasttrack tetap mati, pangkas biaya di tempat yang benar.**

- 741 simple queue → **queue tree + PCQ**: beberapa parent per paket (3/5/10 Mbps) dengan `pcq-rate`, jumlah queue
  turun drastis dan HTB per-klien hilang. Ini yang menyerang kolom `queue` di profiler.
- `/ip firewall raw` untuk drop bogon/scan sebelum conntrack (hemat conntrack + queue untuk trafik sampah).
- Rapikan 37 rule filter (jump chain) — tapi jangan taruh rule mahal di depan jalur established.

## 5. Interaksi hotspot

- Halaman login tetap muncul: redirect `dst-nat` ke port 6488 terjadi di prerouting, dan paket pertama tiap koneksi
  selalu lewat jalur lambat. Fasttrack tidak memutus redirect.
- Bahayanya: setelah user login, koneksinya di-fasttrack → tidak lagi diproses hotspot. Saat masa aktif habis atau
  user di-kick, TCP flow lama **tetap jalan** sampai conntrack timeout (established bisa berjam-jam). User browsing
  tanpa login. Queue user-profile hotspot juga mati.
- Karena itu subnet hotspot wajib masuk `list=shaped` (§4). Fasttrack tidak pernah menolong queue hotspot.

## 6. Uji: rate-limit masih jalan?

```ros
# 1. dari klien 10.10.1.37 (queue "cust-37"): unduh file besar, mis.
#    wget -O /dev/null http://<server>/file-1gb.bin
# 2. di router, lihat rate queue hidup:
/queue simple monitor [find name="cust-37"]
# 3. counter byte harus naik:
/queue simple print stats where name="cust-37"
# 4. pastikan klien TIDAK di-fasttrack (harus tidak muncul / 0):
/ip firewall connection print detail where fasttrack=yes
```

Lulus bila: rate mentok di `max-limit` queue (bukan line-rate), counter byte naik, dan IP klien tidak ada di daftar
`fasttrack=yes`. Gagal bila rate 0 sementara klien jelas mengunduh → trafiknya ke-fasttrack, rate-limit mati.
Ulangi saat jam sibuk, dan ulangi untuk satu klien hotspot.

## 7. Rollback satu baris

```ros
/ip firewall filter remove [find action=fasttrack-connection]
```

Bersihkan pengecualian bila perlu: `/ip firewall address-list remove [find list=shaped]`.

## Yang ditolak

- Mengarang persentase penghematan CPU ("hemat 30–40%") — tidak ada sumber, dan pada router ini justru bisa 0%.
- Mengaktifkan fasttrack untuk trafik ber-queue atau ber-hotspot, walau hanya "sebentar untuk tes" di jam sibuk.
- Klaim "fasttrack menyelesaikan CPU 45–65%" tanpa `/tool profile` baseline; yang dibakar di sini `queue`.
- Perintah v7-only (`/ipv6 firewall`, `queue simple print stats interval=`), dan perintah yang mengubah router:
  berkas ini draf untuk operator, bukan aksi.
- Menyentuh router atau menulis SKILL.md pada tugas ini.
