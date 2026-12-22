# Checklist audit DNS RouterOS (perintah + ambang + perbaikan)

## Perintah pembacaan

```
/ip/dns/print                     # servers, dynamic-servers, allow-remote-requests, cache-size,
                                  # cache-max-ttl, max-udp-packet-size, timeout, max-concurrent-queries
/ip/dns/static/print              # entri statis + yang dibuat otomatis oleh hotspot (dynamic=true)
/ip/dns/cache/print               # besar — hitung jumlah & contoh; cari entri yang menunjuk IP lokal
/ip/dhcp-client/print             # dari mana DNS upstream diambil (use-peer-dns)
/ip/dhcp-server/network/print     # DNS yang dibagikan ke klien (harus = gateway tiap network)
/ip/hotspot/profile/print         # kolom dns-name per profil
/ip/firewall/filter/print         # chain=input: apakah port 53 dibatasi?
/ip/firewall/nat/print            # chain=hotspot: redirect udp/tcp 53 (mekanisme normal MikroTik)
/ip/address/print                 # apakah router punya IP publik? menentukan tingkat paparan
/ping <domain> count=2            # uji fungsional end-to-end (bukan sekadar baca konfigurasi)
```

## Acuan "sehat" (dari router ISP nyata, sebagai skala)

- `servers` terisi (mis. dua resolver publik) dan uji `ping <domain>` menyelesaikan nama dalam ±1-2 detik.
- `allow-remote-requests=true` memang benar untuk router yang melayani klien.
- DHCP server network membagikan `dns-server` = gateway masing-masing network (bukan 8.8.8.8 — kalau
  klien memakai resolver luar, cache router jadi sia-sia dan kontrol DNS hilang).
- NAT `chain=hotspot` memuat redirect `udp`/`tcp` port 53 → klien hotspot dipaksa lewat DNS router.
- Cache: `cache-size` 9-10 MB dengan pemakaian beberapa MB dan ribuan entri = normal.

## Yang harus ditandai

1. **Tidak ada pembatasan port 53 di `chain=input`.** Kalau chain input hanya berisi 1-2 rule dan tidak
   satu pun menyentuh port 53, DNS router terbuka untuk siapa pun yang bisa menjangkaunya. Sebut dulu
   paparannya: uplink privat (/32 di belakang NAT ISP) ≠ terekspos internet. Dampak: query besar dari
   pihak lain → CPU naik, nama baik IP di mata ISP.
   Perbaikan (contoh, sesuaikan `place-before` dengan posisi rule yang ada):
   ```
   /ip firewall filter add chain=input action=accept protocol=udp dst-port=53 src-address=192.168.0.0/16 comment="DNS dari jaringan sendiri"
   /ip firewall filter add chain=input action=accept protocol=tcp dst-port=53 src-address=192.168.0.0/16 comment="DNS dari jaringan sendiri"
   /ip firewall filter add chain=input action=drop  protocol=udp dst-port=53 comment="tolak DNS dari luar"
   /ip firewall filter add chain=input action=drop  protocol=tcp dst-port=53 comment="tolak DNS dari luar"
   ```
2. **`max-udp-packet-size` > MTU ethernet (mis. 6096).** Jawaban DNS besar (EDNS/DNSSEC) akan
   terfragmentasi; di jalur OLT/PPPoE yang tidak rapi gejalanya "sebagian domain gagal/timeout"
   (Google jalan, situs lain tidak). Saran: `1232` (aman modern) atau paling tinggi 4096.
3. **`cache-max-ttl` berhari-hari (mis. 3d3h).** Perubahan DNS (pindah hosting, situs baru diblokir)
   lambat terpakai dan membingungkan saat penelusuran. Saran `1d`.
4. **`dynamic-servers` kosong** (DHCP client uplink dimatikan / `use-peer-dns=no`). Router hanya
   mengandalkan resolver publik; kalau ISP meng-intercept atau membatasi DNS publik, resolusi lambat
   atau ditolak, dan cache CDN lokal ISP tidak terpakai. Saran: resolver operator sebagai server
   pertama, publik sebagai cadangan — `/ip dns set servers=<dns-isp-1>,<dns-isp-2>,8.8.8.8,1.1.1.1`.
5. **Satu `dns-name` untuk banyak profil hotspot.** Bila 8 profil memakai `anas.com` tetapi
   `hotspot-address` berbeda-beda, RouterOS hanya menyimpan SATU entri statis (buktikan di
   `/ip/dns/static/print` dan cache) — klien VLAN lain yang membuka nama itu diantar ke alamat VLAN
   yang menang, sehingga halaman login tidak muncul. Perbaikan: `dns-name` unik per profil
   (mis. `anas200.com`, `anas300.com`) atau samakan `hotspot-address`-nya.

## Verifikasi sesudah melapor

- Cache: entri yang menunjuk alamat privat seharusnya hanya nama hotspot — kalau ada domain publik
  dipetakan ke IP lokal, periksa apakah itu sisa uji atau entri statis yang salah.
- Setelah perubahan setelan, ulangi `ping <domain>` dan pastikan hitungan klien tidak berubah.
