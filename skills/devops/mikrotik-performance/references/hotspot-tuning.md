# Hotspot 393 user — ringan CPU, login tidak lambat (ROS 6.49)

CCR1009 tile, ROS 6.49.23, 393 sesi, `server7olt` + VLAN 200–700, CPU 45–65%; ganti `<...>`.
`HS` = interface list hotspot: `/interface list add name=HS` + member `<VLAN + server7olt>`.

## 1. Rantai paket dan titik termahal

Chain dinamis (tanda `D`):

1. `prerouting` → `dstnat`: `chain=dstnat hotspot=from-client action=jump jump-target=hotspot`.
2. `chain=hotspot`: `action=jump jump-target=pre-hotspot` — satu-satunya tempat pengecualian sendiri.
3. `chain=hotspot`: unauth TCP 80 → `redirect to-ports=64872`, 443 → `64873`, user login buka HTTP → `chain=hs-auth` → `64874` (servlet).
4. `srcnat` masquerade → `forward`: rule walled garden `hs-unauth` / `hs-unauth-to`, `action=return` bila cocok.
5. Paket ke router (DNS, portal): `input` → `chain=input hotspot=from-client action=jump jump-target=hs-input` → `pre-hs-input`.

| Titik mahal | Sebab | Perbaikan |
|---|---|---|
| `transparent-proxy=yes` | HTTP user login lewat web-proxy | `transparent-proxy=no` |
| Servlet 64872–64875 | tiap request unauth = koneksi + parse | `connection-limit` |
| 8 rule NAT per paket | rantai panjang sebelum accept | accept di `pre-hotspot` |
| 393 queue dinamis | enqueue + memori per user | PCQ agregat (§4) |
| Ratusan rule walled garden | linear scan paket unauth | `dst-address-list` (§2) |

```
/ip firewall nat add chain=pre-hotspot action=accept dst-address-type=!local hotspot=auth comment="auth langsung ke internet"
/ip firewall filter add chain=pre-hs-input protocol=tcp dst-port=64872-64875 connection-limit=20,32 action=drop comment="batasi servlet per IP"   # terapkan
```

## 2. Walled garden yang benar

Pra-login hanya tiga yang lolos: portal, DNS ke router, endpoint pembayaran.

```
/ip firewall address-list add list=wg-pre address=<IP-PAYMENT-1> comment="payment"
/ip firewall address-list add list=wg-pre address=<IP-PAYMENT-2> comment="payment"
/ip hotspot walled-garden ip add server=server7olt action=accept dst-address-list=wg-pre comment="payment via list"
/ip hotspot walled-garden ip add server=server7olt action=accept dst-address=<IP-GW>/32 protocol=tcp dst-port=80,443 comment="portal"
```
Tambah rule `dst-port=53 dst-address=<IP-GW>` (udp + tcp) untuk DNS.

`<IP-GW>` = gateway hotspot tiap VLAN; `server=` membatasi per server.

- `dst-address-list` = satu rule untuk ratusan IP — cara memuat daftar besar.
- `dst-host=` membuat entri dinamis (IP hasil resolve + rule filter/NAT): 1 domain = 1+ rule. Pakai ≤10 domain.
- Daftar besar: `wg-pre.rsc` (address-list + satu rule), `/import file=wg-pre.rsc` di luar jam sibuk; jangan tempel ratusan baris di terminal.
- Linear: DNS/payment paling atas (`place-before=0`); `deny/reject` hanya untuk blokir.

## 3. DNS sebelum login

Klien pra-login hanya resolve lewat router (DHCP hotspot memberi DNS = gateway). Tanpa DNS: payment/`dst-host` gagal dan deteksi captive portal Android/iOS gagal. `allow-remote-requests=yes` tetap, tapi ditutup:

```
/ip firewall nat add chain=dstnat in-interface-list=HS protocol=udp dst-port=53 action=redirect to-ports=53 comment="paksa DNS ke router"   # terapkan
/ip firewall filter add chain=input in-interface-list=HS protocol=udp dst-port=53 dst-address=<IP-GW> action=accept
/ip firewall filter add chain=input in-interface-list=HS protocol=tcp dst-port=53 dst-address=<IP-GW> action=accept
/ip firewall filter add chain=forward in-interface-list=HS protocol=udp dst-port=53 action=drop
/ip firewall filter add chain=input in-interface=<uplink> protocol=udp dst-port=53 action=drop
/ip firewall filter add chain=input in-interface=<uplink> protocol=tcp dst-port=53 action=drop
```
Semua klien memakai cache router: query upstream turun, tak ada jalur DNS keluar. Pemaksa 8.8.8.8 ikut router; DoH lewat 443 tak bisa dipaksa.

## 4. Rate-limit: user vs profil vs queue

- `/ip hotspot user`: menimpa profil, tetap 1 queue/user — jangan untuk 393 voucher.
- `/ip hotspot user profile`: 1 queue dinamis per user (393 queue), dipakai bila kecepatan dijual per paket.
- Queue agregat + PCQ: 1 queue untuk semua, klasifikasi per IP. Paling murah CPU; jaminannya fairness, bukan cap.

Biaya: PCQ agregat < profil < per-user < (profil + queue tree). 393 user, uplink 300M:

```
/queue type set pcq-download-default pcq-limit=50 pcq-total-limit=2000
/queue type set pcq-upload-default pcq-limit=50 pcq-total-limit=2000
/queue simple add name=hs-aggregate target=<subnet-hotspot>/24 max-limit=280M/280M queue=pcq-upload-default/pcq-download-default comment="fair share 393 user"   # terapkan
```
Cap per voucher: `rate-limit=3M/3M 6M/6M 2M/2M 8/8 8` di user profile (rx=upload, tx=download; burst 6M, ambang 2M, 8 dtk, prioritas 8); tanpa queue agregat di subnet itu.

## 5. Cookie, login-timeout, keepalive

```
/ip hotspot profile set [find name=default] login-by=cookie,http-chap http-cookie-lifetime=1d https-redirect=no   # terapkan
/ip hotspot set [find name=server7olt] login-timeout=10m keepalive-timeout=2m idle-timeout=30m addresses-per-mac=2   # terapkan
/ip hotspot user profile set [find name=default] shared-users=1 keepalive-timeout=10m idle-timeout=1h add-mac-cookie=yes   # terapkan
```
- `http-cookie-lifetime=1d`: klien tak minta login tiap menit (7d untuk pelanggan tetap).
- `login-timeout=10m`: host yang tak kunjung login dihapus, loop ulang — tabel host tak membengkak.
- `keepalive-timeout=10m` / `idle-timeout=1h`: terlalu pendek = login ulang massal.
- `add-mac-cookie=yes`: HP yang kehilangan cookie (private mode, update browser) login otomatis.
- Cookie terikat host, bukan IP: `dns-name=login.<domain>`, arahkan klien ke nama itu; campur IP ↔ nama = belum login.
- `https-redirect=no` menghindari loop sertifikat; ROS 6.48+ kirim DHCP option 114 (RFC7710), HP buka portal sendiri.

## 6. Chatter klien (mDNS/SSDP/QUIC)

393 perangkat = ribuan paket multicast per menit, semuanya membuat conntrack dan evaluasi rule.

```
/ip firewall raw add chain=prerouting in-interface-list=HS protocol=udp dst-port=5353,1900 action=drop comment="mDNS/SSDP"   # terapkan
/ip firewall filter add chain=forward in-interface-list=HS protocol=udp dst-port=5355,137 action=drop comment="LLMNR/NBNS"   # terapkan
/ip firewall filter add chain=forward in-interface-list=HS protocol=udp dst-port=443 action=drop comment="QUIC paksa TCP"   # terapkan
```
`raw` sebelum conntrack → paling murah. QUIC tak bisa di-redirect: dibiarkan = portal tak muncul; di-drop = fallback TCP 443. Jangan drop DHCP/DNS.

## 7. Lima perintah diagnosa

1. User aktif: `:put [:len [/ip hotspot active find]]`
2. Voucher per profil:
```
:foreach p in=[/ip hotspot user profile find] do={:put ([/ip hotspot user profile get $p name]."=".[:len [/ip hotspot user find where profile=[/ip hotspot user profile get $p name]]])}
```
3. Login terlama:
```
:local m 0s; :local u ""; :foreach i in=[/ip hotspot active find] do={:local t [/ip hotspot active get $i uptime]; :if ($t>$m) do={:set m $t; :set u [/ip hotspot active get $i user]}}; :put "$u $m"
```
4. Trafik aneh (bytes-in > 100 MB):
```
:foreach i in=[/ip hotspot active find] do={:local b [/ip hotspot active get $i bytes-in]; :if ($b>100000000) do={:put ([/ip hotspot active get $i user]." ".[/ip hotspot active get $i address]." ".$b)}}
```
5. Drop rantai hotspot: `/ip firewall filter print stats where chain~"hs"`, idem `/ip firewall mangle` (counter `hs-*`). Chatter: `:len [/ip hotspot host find where authorized=no]`.

## Yang ditolak

- Menyentuh rule dinamis hotspot (`D`) — dibuat ulang.
- `allow-remote-requests=yes` tanpa penutup 53 dari uplink; NAT 53 dari WAN; walled garden `0.0.0.0/0`.
- Satu rule walled-garden per IP untuk daftar besar; `dst-host` untuk ratusan domain.
- Mengubah `queue type` sebagai "perbaikan kecepatan" — kecepatan ada di `rate-limit`.
- `transparent-proxy=yes` untuk 393 user; rate-limit per user + queue agregat di subnet yang sama.
- `keepalive-timeout`/`idle-timeout` sangat pendek "supaya tabel bersih"; `login-by=mac` saja sebagai pengganti cookie.
- `pcq-limit`/`pfifo-limit` besar-besaran — bufferbloat, bukan kecepatan.
- Menerapkan perintah `# terapkan` tanpa persetujuan operator.
