# Audit performa RouterOS (router produksi)

Tujuan: menemukan salah setelan yang membuat internet lambat/berat, lalu memperbaiki
dengan perubahan kecil yang bisa dibalik — tanpa menebak dan tanpa menjatuhkan user.

## Urutan kerja

1. **Baca dulu, jangan ubah apa pun.** Kumpulkan angka; tanpa angka, "router berat"
   hanya opini.
1b. **Saat audit ulang setelah user mengubah sendiri** (upgrade versi, ganti DNS),
   verifikasi dulu bahwa perbaikan lama masih terpasang (`pfifo-limit`, `max-neighbor`,
   logging) dan catat uptime — counter baru direset oleh reboot, jadi jangan
   membandingkan angka byte sebelum/sesudah reboot. Perbaikan yang belum diuji
   jangan diulang sebagai temuan baru.
2. Cocokkan dengan kapasitas: jumlah user, jumlah antrean, beban core, drop.
3. Tentukan satu penyebab utama, terapkan, verifikasi jumlah user tidak berubah.
4. Sisa temuan berisiko (upgrade versi, ganti DNS, autentikasi) → minta persetujuan,
   jangan dieksekusi sendiri.

## Kueri diagnosa yang benar-benar dipakai

```
/system/resource/print
/system/resource/cpu/print                 # beban PER CORE (tile sering tidak rata)
/interface/print =stats= .proplist=name,type,running,rx-byte,tx-byte,rx-error,tx-error,rx-drop,tx-drop
/interface/vlan/print                      # uplink sering berupa VLAN di atas sfp/ether
/ip/route/print | dst-address=0.0.0.0/0    # hitung jalur default yang aktif
/queue/simple/print =stats= .proplist=name,target,max-limit,rate,dropped,queue,dynamic
/queue/type/print .proplist=name,kind,pfifo-limit,pcq-limit,pcq-total-limit,pcq-rate
/ppp/active/print ; /ppp/profile/print
/ip/hotspot/active/print ; /ip/hotspot/user/profile/print
/ip/arp/print .proplist=address,interface
/ip/dhcp-server/lease/print .proplist=server,status
/ip/settings/print
/system/logging/print .proplist=.id,topics,action,disabled
/ip/firewall/{filter,mangle,nat,raw}/print .proplist=disabled   # hitung aturan hidup
```

`/tool/profile` (profil CPU per fitur) butuh policy `test` atau `policy`; user API
group `MIKHMON` (read,write,sensitive,api) akan gagal di sini meski bisa menulis
setelan. Policy `test` yang sama juga memblokir `/ping` dan `/tool/bandwidth-test`.
Jangan simpulkan user itu read-only sebelum memeriksa group:
`/user/print` + `/user/group/print` — dan jangan menjanjikan pengukuran latency
sebelum tahu policy-nya.

**`=.proplist=` menyembunyikan nilai turunan.** `/ppp/profile/print` dengan
proplist mengembalikan `rate-limit`, `change-tcp-mss`, `queue-type` sebagai
`None` walau sebenarnya terisi; cetak profil penuh (tanpa proplist, satu profil)
untuk membaca nilainya. Jangan simpulkan "profil tanpa limit" dari hasil proplist.

Skrip siap pakai dari proyek panel: `uji/diagnosa_cpu.py` (beban per core, drop,
antrean teratas) dan `uji/diagnosa_uplink.py` (rute default, VLAN, antrean drop).

**Satu perintah gagal = sesi API bisa desync.** Mengirim `=stats=` ke perintah yang
tidak menerimanya (mis. `/ip/dns/print`) menghasilkan `!trap`; pembacaan sesudahnya
pada socket yang sama bisa mengembalikan baris milik perintah lain — `/ppp/profile/print`
tampak hanya 2 baris dengan semua nilai kosong, `/interface/bridge/print` kosong.
Skrip audit harus membuka **koneksi baru per bagian** (atau per perintah berisiko),
dan jangan menyimpulkan "router tidak punya profil/bridge" dari hasil sesudah `!trap`.

## Temuan kelas: buffer antrean per user terlalu kecil

Gejala: speedtest pelanggan jauh di bawah paket, buka situs lambat, TV buffering,
tetapi antarmuka **tanpa error/drop** dan CPU tidak penuh.

Sebab: antrean dinamis (PPPoE, hotspot) mewarisi tipe antrean dari profil.
Tipe bawaan `default-small` = **pfifo 15 paket ≈ 22 KB**, `hotspot-default` = 10.
Satu aliran TCP butuh buffer ≈ `rate × RTT / 8`; untuk 15 Mbps pada RTT 40 ms
itu ±75 KB. Dengan 22 KB, satu aliran mentok jauh di bawah `max-limit`
walau limitnya benar.

Perbaikan (satu baris, langsung berlaku untuk semua antrean yang memakai tipe itu,
tidak memutus user, bisa dibalik):

```
/queue type set default-small pfifo-limit=100
/queue type set hotspot-default pfifo-limit=200
```

Naikkan batas buffer, **jangan** ubah `max-limit` atau profil siapa pun. Cek RAM
sebelum menaikkan lebih jauh: `pfifo-limit × 1500 B × jumlah antrean` adalah
batas atas worst case.

Bukti pendukung yang sah: hitung antrean dengan `dropped > 0` dan bandingkan
dengan drop/error antarmuka yang nol. Jangan mengarang angka.

## Temuan kelas: MSS tidak di-clamp ("speedtest normal tapi situs macet")

Gejala: kecepatan uji oke, tetapi situs tertentu lambat/menggantung, unduhan besar
tersendat, aplikasi gagal memuat — terutama di jalur yang memblokir ICMP.

Sebab: sesi PPPoE ber-MTU **1480**, sedangkan `change-tcp-mss` di profil paket
masih `default` (tidak clamp). Paket TCP besar dari server tidak pernah diperkecil,
PMTUD gagal karena ICMP diblok, paket hilang tanpa error di antarmuka.

Cek dan perbaiki per profil (hanya profil yang punya `rate-limit`):

```
/ppp/profile/print                 # tanpa proplist: lihat change-tcp-mss & rate-limit
/ppp/profile/set [find change-tcp-mss=default] change-tcp-mss=yes
```

Berlaku untuk **sesi baru**; pelanggan perlu reconnect sekali. Jangan mengubah
MTU sesi ke 1500 — MTU 1480 itu benar untuk PPPoE di atas VLAN 1500.

## Cara mengukur uplink sebelum menyebut "link penuh"

1. Ambil nama antarmuka **persis** dari `/interface/print` — nama bisa berawalan
   `! ` (trik admin menaruh di atas daftar WinBox) atau berakhiran spasi. Salah
   satu karakter = pembacaan 0,0 Mbps tanpa error apa pun.
   Selalu cetak `repr(nama)` saat first run, dan tolak hasil bila sampel pertama 0.
2. Sampel 60 detik (12 × 5 dtk) dengan selisih counter, ambil **puncak** dan rata-rata.
3. Baru simpulkan: puncak < 70% kapasitas = uplink bukan penyebab; 85%+ = kapasitas
   link yang jadi rem, dan itu **bukan kesalahan setting** — sampaikan sebagai
   kebutuhan upgrade/batasi paket, jangan disamarkan sebagai tuning.
4. Uplink sering berupa VLAN di atas `sfp`/`ether`; ukur keduanya (fisik dan VLAN)
   karena VLAN menumpang antarmuka induk.
5. **Hitung kapasitas terjual vs kapasitas link.** Jumlahkan `rate-limit` tiap
   paket (`/ppp/secret/print .proplist=profile` × rate profil, ditambah hotspot)
   dan bandingkan dengan uplink. Contoh nyata: 5,26 Gbps terjual di link 1 Gbps =
   oversubscribe 5,3x. Angka ini yang menjelaskan “semua pelanggan lemot bersamaan
   di jam sibuk” — dan menegaskan penyebabnya kapasitas, bukan setelan. Jangan
   menyamarkan kebutuhan upgrade sebagai tuning.

**Arah `rate-limit` jangan ditebak.** `/ppp/profile` `rate-limit=15m/11m` berarti
**rx/tx = download/upload** (nilai pertama = unduh). Dynamic simple queue dari
profil yang sama menampilkan `max-limit=15000000/11000000` dengan urutan yang sama.
Sempat terbaca sebagai “limit terbalik” padahal normal untuk paket 13 Mbps —
bandingkan dengan angka paket yang dijual sebelum menuduh salah isi.

**`dropped=0` bukan bukti tidak ada penyumbatan.** Pada 747 antrean simple, semua
`dropped` terbaca 0 sementara `rate` banyak yang mentok di 99–104% `max-limit`.
Pakai `rate` vs `max-limit` sebagai bukti penjenuhan, dan drop/error antarmuka
untuk membuktikan masalah fisik.

## CPU: baca per core, bukan total

Total 30% bisa menyembunyikan satu core 45% dengan `irq` 38% (umum pada tile CCR:
interupsi menumpuk di satu core). Saat puncak, core itulah yang mentok lebih dulu,
dan pengguna merasa lemot padahal "CPU rendah". Laporkan core tertinggi + irq-nya,
jangan hanya `cpu-load` total.

## Temuan kelas lain yang sering muncul

- **FastTrack 0 aturan itu normal** pada router dengan pembatasan per user.
  FastTrack melewati queue → limit per pelanggan tidak jalan. `ipv4-fast-path-active:
  false` juga konsekuensi wajar dari adanya simple queue. Jangan "optimasi" ini.
- **Log ke disk di router flash kecil** (`pppoe,ppp,info`, `hotspot,info,debug`):
  aus flash + disk penuh → router tidak stabil. Pindahkan ke `memory`, sisakan
  `error`/`warning`.
- **`max-neighbor-entries`** harus sebanding dengan jumlah lease DHCP/ARP;
  8192 terlalu kecil saat lease ribuan. `send-redirects=no` untuk router banyak subnet.
- **11 rute default nonaktif** sisa config lama: aman dihapus, tapi jangan saat
  jam sibuk dan jangan tanpa persetujuan.
- **Antrean agregat hotspot** (`hs-<server…>`) biasanya berlimit 1 Gbps — praktis
  tanpa batas, jadi hotspot bisa menyedot uplink dan PPPoE kena imbas. Jangan
  langsung turunkan: cek dulu `rate` antrean itu; kalau trafiknya kecil, catat
  sebagai risiko, bukan penyebab.
- **Lease DHCP ≫ entri ARP** = banyak lease basi (masa sewa 1 hari+). Bukan penyebab
  lemot langsung, tapi menghabiskan pool; pendekkan lease hanya dengan persetujuan.
- **Autentikasi PPPoE** masih memuat `mschap1` (usang): `chap,mschap2` cukup.
- **Versi lama** (mis. 6.47) → naikkan ke 6.49.x terakhir untuk arsitektur tile,
  dengan backup + reboot di jam sepi. Jangan pernah upgrade tanpa backup.
- **DNS relay publik untuk ratusan pelanggan.** `allow-remote-requests=true` dengan
  `servers=8.8.8.8,1.1.1.1` membuat setiap lookup pertama menunggu RTT ke luar negeri
  dan membebani satu core (DNS RouterOS tidak paralel lebar; bawaan
  `max-concurrent-queries=100`). Gejala khas: speedtest normal tapi buka situs lama.
  Perbaikan yang disarankan: pakai resolver ISP terdekat (atau DoH), naikkan
  `max-concurrent-queries`, biarkan cache tetap hidup. Jangan matikan
  `allow-remote-requests` — pelanggan yang memakai router sebagai DNS akan kehilangan
  resolusi.
- **Sisa skrip voucher menumpuk di flash.** Generator voucher sering meninggalkan
  ratusan entri `/system/script` bernama bertanggal dengan `run-count=0` (terukur 585
  dari 587). Tidak berjalan, tapi memenuhi flash 128 MB (sisa 73 MB), memperlambat
  operasi konfigurasi, dan jika logging `topics=script` diarahkan ke `disk` tiap
  eksekusi ikut menggerus flash. Bersihkan dengan persetujuan, dan pindahkan
  logging `script` ke `memory`.
- **Hotspot `keepalive-timeout` 4m pada profil voucher** menghasilkan badai login
  ulang: log dipenuhi `logged out: keepalive timeout` tiap belasan detik untuk
  ratusan pengguna. Bawaan 10m cukup; 4m hanya masuk akal kalau memang mau memutus
  perangkat diam secepat itu. Naikkan ke 10m — tidak memutus sesi yang sedang jalan.

## Temuan kelas: hotspot lemot / sering logout

Gejala: pelanggan hotspot diminta login berulang, atau satu voucher terasa sangat
lambat padahal sinyal bagus. Periksa berurutan — penyebabnya hampir selalu setelan
paket, bukan radio.

1. **`keepalive-timeout` terlalu pendek.** Banyak profil diisi `2m`/`5m`; perangkat
yang diam 2 menit langsung di-logout (bawaan RouterOS 10m). Sapu semua profil:
```
/ip/hotspot/user/profile/print .proplist=name,keepalive-timeout,rate-limit,shared-users
/ip/hotspot/user/profile/set [find keepalive-timeout=2m] keepalive-timeout=10m
```
2. **`shared-users` tidak sepadan dengan `rate-limit`.** Antrean hotspot dibuat per
akun, jadi `shared-users=15` pada paket 3 Mbps = **200 kbps per perangkat**. Hitung
`rate-limit ÷ shared-users` sebelum menyalahkan jaringan; perbaiki angka paket atau
turunkan `shared-users`, jangan naikkan limit tanpa keputusan pemilik.
3. **Profil tanpa `rate-limit`** (mis. `free sementara`: shared-users 200,
idle-timeout none) = akses tanpa batas. Beri limit atau hapus.
4. **`addresses-per-mac=unlimited` + `mac-cookie` 3 hari** → satu voucher bisa dipakai
banyak perangkat (tetap dibatasi `shared-users`). Jangan ubah tanpa izin: bisa
memutus pelanggan sah yang memakai router sendiri.
5. **`login-by` memuat `http-pap` tanpa `ssl-certificate`** = sandi terkirim polos.
Catat sebagai risiko; jangan hapus `pap` tanpa tahu perangkat lama di lapangan.
6. **Data kotor:** nama user dobel (`Counter` atas `/ip/hotspot/user/print`), user
tanpa profil, cookie menumpuk (`/ip/hotspot/cookie/print`), `ip-binding` bypass tanpa
keterangan (pernah ada MAC contoh `00:11:22:33:FF:00`).
7. **`rate-limit` di `/ip/hotspot/profile`** biasanya `1000M/1000M` — tidak ada batas
agregat per server. Cek dulu `rate` antrean `hs-<server…>`; kalau kecil, catat
sebagai risiko, bukan penyebab.

## PPPoE: mengukur dan mempercepat konek ulang

Jangan menebak "server lambat". Uji dengan akun uji: putus lewat
`/ppp/active/remove =numbers=<.id>`, lalu polling tiap 2 detik sampai nama muncul
lagi di `/ppp/active/print`.

Hasil pada CCR1009 dengan 340 sesi: **21–22 detik**, dan **tidak berubah** setelah
`one-session-per-host=no` + `keepalive-timeout=5`. Tenggang itu milik **timer redial
CPE/ONU**, bukan server — laporkan apa adanya, jangan menjual perubahan server
sebagai percepatan.

Yang tetap layak dipasang di server (mencegah sesi hantu menahan dial ulang):
```
/interface/pppoe-server/server/set [find] one-session-per-host=no keepalive-timeout=5
/ppp/aaa/set accounting=no          # bila use-radius=no
```
Pertahankan `only-one=yes` di profil: sesi baru menggantikan yang lama tanpa membuka
celah dua sesi satu akun. `pado-delay` biarkan 0. Percepatan sebenarnya ada di
`Redial Interval` ONU (5–10 dtk) atau, untuk CPE MikroTik, `keepalive-timeout=10`
+ `dial-on-demand=no`.

## Verifikasi setelah menulis

Bandingkan sebelum/sesudah, harus sama persis: jumlah PPPoE aktif, hotspot aktif,
antrean dinamis, dan jumlah rute default aktif. Kalau salah satu turun, kembalikan
perubahan (nilai lama dicatat sebelum `set`).

## Cara melaporkan ke pengguna

- Satu angka per metrik, sebutkan sumbernya (antarmuka, antrean, lease).
- Urutkan temuan menurut dampak, bukan menurut urutan perintah.
- Pisahkan tegas: **sudah diterapkan** vs **menunggu persetujuan** vs **jangan diubah**.
- Sebutkan cara menguji hasilnya oleh pengguna sendiri (speedtest dari 2–3 pelanggan,
  amati `dropped` per antrean di panel).
