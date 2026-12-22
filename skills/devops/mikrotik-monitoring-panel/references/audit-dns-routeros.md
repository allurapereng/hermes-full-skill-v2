# Audit setelan DNS RouterOS

Dipakai saat operator minta "cek setingan DNS router saya, ada yang salah?" — atau saat gejalanya
browsing sebagian gagal / halaman login hotspot tidak muncul. Semua langkah baca-saja; perubahan setelan
hanya setelah operator menyetujui (sediakan perintah siap-tempel).

## Perintah (koneksi baru per menu)

```
/ip/dns/print                     # servers, dynamic-servers, allow-remote-requests, cache-size,
                                  # cache-max-ttl, max-udp-packet-size, query-*-timeout, max-concurrent-queries
/ip/dns/static/print              # entri statis + yang dibuat otomatis hotspot (dynamic=true)
/ip/dns/cache/print               # besar: hitung jumlah + contoh; cari entri yang menunjuk alamat privat
/ip/dhcp-client/print             # dari mana DNS upstream diambil (use-peer-dns)
/ip/dhcp-server/network/print     # DNS yang dibagikan ke klien — harus gateway tiap network
/ip/hotspot/profile/print         # kolom dns-name per profil
/ip/firewall/filter/print         # chain=input: apakah port 53 dibatasi?
/ip/firewall/nat/print            # chain=hotspot: redirect udp/tcp 53 (mekanisme NORMAL MikroTik)
/ip/address/print                 # apakah router punya IP publik? menentukan tingkat paparan
/ping <domain> count=2            # uji fungsional end-to-end (bukan sekadar baca konfigurasi)
```

## Acuan "sehat" (dari router ISP nyata, sebagai skala)

- `servers` terisi dan `ping <domain>` menyelesaikan nama dalam ±1-2 dtk (terukur 1,27 dtk / 24 ms).
- `allow-remote-requests=true` memang BENAR untuk router yang melayani klien sendiri.
- Tiap `/ip/dhcp-server/network` membagikan `dns-server` = gateway network itu (bukan resolver publik —
  kalau klien memakai 8.8.8.8 langsung, cache & kontrol DNS router jadi sia-sia).
- NAT `chain=hotspot` memuat redirect `udp`/`tcp` port 53 → klien hotspot dipaksa lewat DNS router.
- Cache: `cache-size` 9-10 MiB dengan pemakaian beberapa MiB dan ribuan entri = normal.

## Yang harus ditandai

1. **Tidak ada pembatasan port 53 di `chain=input`.** Kalau chain input hanya berisi 1-2 rule dan tidak satu pun
   menyentuh port 53, DNS router melayani siapa pun yang bisa menjangkaunya. **Sebut paparannya lebih dulu**:
   uplink privat (/32 di belakang NAT ISP) ≠ terekspos internet — jangan menaikkan nada sebelum `/ip/address`
   diperiksa. Dampak saat memang terjangkau: query besar dari pihak lain → CPU naik, reputasi IP di mata ISP.
2. **`max-udp-packet-size` di atas MTU ethernet (mis. 6096).** Jawaban DNS besar (EDNS/DNSSEC) akan
   terfragmentasi; di jalur OLT/PPPoE yang tidak rapi gejalanya "sebagian domain gagal/timeout" (Google jalan,
   situs lain tidak). Saran `1232` (aman modern), paling tinggi 4096.
3. **`cache-max-ttl` berhari-hari (mis. 3d3h).** Perubahan DNS (pindah hosting, situs baru diblokir) lambat
   terpakai dan membingungkan saat penelusuran. Saran `1d`.
4. **`dynamic-servers` kosong** (DHCP client uplink dimatikan / `use-peer-dns=no`): router hanya mengandalkan
   resolver publik; kalau ISP mem-intercept atau membatasi DNS publik, resolusi lambat/ditolak dan cache CDN
   lokal ISP tidak terpakai. Saran: resolver operator sebagai server pertama, publik sebagai cadangan —
   `/ip dns set servers=<dns-isp-1>,<dns-isp-2>,8.8.8.8,1.1.1.1` (angka DNS ISP diminta ke operatornya).
5. **Satu `dns-name` dipakai banyak profil hotspot = bug.** Bila beberapa profil memakai nama sama
   (mis. `anas.com`) sedangkan `hotspot-address`-nya berbeda-beda, RouterOS hanya menyimpan SATU entri statis
   (buktikan di `/ip/dns/static/print` + cache) — klien VLAN lain yang membuka nama itu diantar ke VLAN yang
   menang, sehingga halaman login tidak muncul. Perbaikan: `dns-name` unik per profil (`anas200.com`, …) atau
   samakan `hotspot-address`-nya.

## Perbaikan siap-tempel (contoh pembatasan port 53)

```
/ip firewall filter add chain=input action=accept protocol=udp dst-port=53 src-address=192.168.0.0/16 comment="DNS dari jaringan sendiri"
/ip firewall filter add chain=input action=accept protocol=tcp dst-port=53 src-address=192.168.0.0/16 comment="DNS dari jaringan sendiri"
/ip firewall filter add chain=input action=drop  protocol=udp dst-port=53 comment="tolak DNS dari luar"
/ip firewall filter add chain=input action=drop  protocol=tcp dst-port=53 comment="tolak DNS dari luar"
```

Sesuaikan blok jaringan dengan subnet yang benar-benar dipakai (pool PPPoE + VLAN hotspot operator) dan
`place-before` dengan posisi rule yang ada. Setelah perubahan: ulangi `ping <domain>` dan pastikan jumlah klien
aktif tidak berubah.

## Verifikasi & pelaporan

- Entri cache yang menunjuk alamat privat seharusnya hanya nama hotspot; domain publik yang dipetakan ke IP
  lokal patut diperiksa ulang.
- Laporkan dalam dua blok: "sudah BENAR" (dengan angka) dan "perlu DIPERBAIKI" (bukti → dampak → perintah).
- Simpan hasilnya ke `data/CATATAN-DNS.md` supaya operator bisa memeriksa sendiri kapan saja.
- Bandingkan dengan snapshot (`data/snap-ccr-lengkap.json` memuat kunci `dns`) supaya klaim "tidak ada yang
  berubah" punya bukti.
