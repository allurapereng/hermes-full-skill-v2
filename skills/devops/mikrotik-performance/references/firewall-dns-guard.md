# dns-guard — tutup resolver terbuka tanpa memutus pelanggan

CCR1009, ROS 6.49.23, `allow-remote-requests=yes`, belum ada rule port 53. Prinsip: nilai tetap
`yes`; hanya sumbernya dibatasi (`src-address-list=LAN_DNS`).

## 0. Baseline

```
/ip dns print
/ip firewall filter print stats where chain=input
/ip address print
/tool torch interface=ether1 port=53 protocol=udp duration=10
```

## 1. LAN_DNS tanpa 700 entri

```
/ip firewall address-list
add list=LAN_DNS address=192.168.68.0/22 comment="pool PPPoE"
add list=LAN_DNS address=192.168.56.0/21 comment="ether3 bridge"
add list=LAN_DNS address=192.168.38.0/24 comment="tunnel mgmt"
```

VLAN hotspot 30/200/300/400/500/600/700 — generate, jangan ketik. Properti read-only `network`
pada `/ip address` membuat yang masuk list benar-benar subnet:

```
:foreach i in=[/ip address find where interface~"vlan"] do={
  :local n [/ip address get $i network]
  :if ([:len [/ip firewall address-list find where list=LAN_DNS and address=$n]]=0) do={
    /ip firewall address-list add list=LAN_DNS address=$n \
      comment=("hs-" . [/ip address get $i interface])}}
```

Hasil wajar 9–11 entri; pool berganti → ulangi (guard `find` cegah duplikat). Entri per-lease
ditolak: list ribuan, `find` di chain input membengkak.

## 2. Urutan rule

```
/ip firewall filter
add chain=input action=accept connection-state=established,related comment="dns-guard 10 est-rel"
add chain=input action=drop   connection-state=invalid                comment="dns-guard 20 invalid"
add chain=input action=accept protocol=udp dst-port=53 src-address-list=LAN_DNS limit=300,100:packet comment="dns-guard 30 lan-udp"
add chain=input action=add-src-to-address-list protocol=udp dst-port=53 src-address-list=LAN_DNS address-list=DNS_FLOOD address-list-timeout=10m comment="dns-guard 31 tandai"
add chain=input action=drop   protocol=udp dst-port=53 src-address-list=DNS_FLOOD comment="dns-guard 32 blokir-flood"
add chain=input action=accept protocol=tcp dst-port=53 src-address-list=LAN_DNS comment="dns-guard 33 lan-tcp"
add chain=input action=drop   protocol=udp dst-port=53 comment="dns-guard 40 wan-udp"
add chain=input action=drop   protocol=tcp dst-port=53 comment="dns-guard 41 wan-tcp"
```

Rule masuk di akhir chain; kalau ada `action=drop` di ujung chain input, blok ini tak tercapai
(counter 0 = 53 tetap terbuka). Naikkan, dibalik supaya hasilnya 10→41:

```
:foreach c in={"dns-guard 41 wan-tcp";"dns-guard 40 wan-udp";"dns-guard 33 lan-tcp";"dns-guard 32 blokir-flood";"dns-guard 31 tandai";"dns-guard 30 lan-udp";"dns-guard 20 invalid";"dns-guard 10 est-rel"} do={
  /ip firewall filter move [find comment=$c] destination=0}
```

| urutan salah | gejala |
|---|---|
| drop 53 di atas accept LAN | dapat IP, nama tak resolve; login hotspot tak muncul |
| `action=drop` polos | DHCP + keepalive PPPoE mati → 169.254.x.x, tak dapat IP |
| `drop invalid` di atas est/rel | fragmen/retransmisi dibuang; resolver intermiten |
| blok 53 di bawah `drop` lama | tak pernah dieksekusi, counter 0 (terlihat terpasang) |

## 3. Bukti dari luar (VPS, tanpa `dig`/`nc`)

```
python3 - <<'PY'
import socket,struct,random
ip="IP-PUBLIK-ROUTER"; u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.settimeout(3)
q=struct.pack(">HHHHHH",random.randrange(65536),0x0100,1,0,0,0)+b"\x07example\x03com\x00"+struct.pack(">HH",1,1)
u.sendto(q,(ip,53))
try: print("UDP/53 TERBUKA:",u.recvfrom(512)[0][:12].hex())
except socket.timeout: print("UDP/53 tertutup/difilter = BENAR")
t=socket.socket(); t.settimeout(3)
print("TCP/53:","TERBUKA" if t.connect_ex((ip,53))==0 else "tertutup = BENAR")
PY
```

Harapan: UDP timeout + TCP `tertutup = BENAR` (di-drop, tak membocorkan keberadaan resolver). Rcode 5
(REFUSED) atau ICMP port-unreachable = **masih terjangkau**; "recursion disabled" bukan penutupan.
Balik: dari LAN `nslookup example.com 192.168.56.1` harus sukses.

## 4. Rate-limit per klien (`dns-query limit`)

Rule 30–32 penahannya: `limit=300,100:packet` = plafon agregat (~300 qps, burst 100); di atas plafon →
31 masukkan sumber ke `DNS_FLOOD` 10 menit → 32 buang sisanya (hukuman per-IP, lepas sendiri).
Jujur: `limit` dihitung per-rule (global), `dst-limit` per dst (= router, tak berguna) — **tak ada
policer qps per-klien di 6.49**; jangan janjikan. Ukur dulu (700 klien normal 150–400 qps) dan ingat
plafon terlalu rendah membuat pelanggan wajar ikut kena. Pelaku yang diketahui:
`/ip firewall address-list add list=DNS_FLOOD address=192.168.71.34 address-list-timeout=1h comment="flood manual"`

## 5. Dampak ke hotspot (login harus tetap muncul)

1. Subnet VLAN hotspot **wajib** ada di `LAN_DNS`; kalau tidak, klien pra-login tak bisa resolve,
   halaman login kosong — bukan hotspot rusak, tapi rule 40.
2. Paksa DNS pra-login ke router, jangan bergantung walled-garden:
   `/ip firewall nat add chain=hotspot action=redirect to-ports=53 protocol=udp dst-port=53 comment="paksa dns"`
3. `walled-garden` tetap perlu untuk portal + endpoint auth:
   `/ip hotspot walled-garden ip add dst-address=<hotspot-address> action=accept`
   `/ip hotspot walled-garden ip add dst-address=<ip-dns-luar> protocol=udp dst-port=53 action=accept`
4. `dns-name` tiap profil harus unik (`/ip hotspot profile print`); nama ganda → hanya satu entri
   statis disimpan, portal VLAN lain salah arah (`/ip dns static print where dynamic=yes`).

## 6. Rollback 3 baris

```
/ip firewall filter remove [find comment~"dns-guard"]
/ip firewall filter remove [find comment~"paksa dns"]
/ip firewall address-list remove [find where list=LAN_DNS or list=DNS_FLOOD]
```

`allow-remote-requests` tak pernah diubah — tak ada yang perlu dinyalakan lagi.

## 7. Verifikasi (5 perintah)

```
/ip firewall filter print stats where comment~"dns-guard"
/ip firewall address-list print count-only where list=LAN_DNS
/ip dns cache print count-only
:put [:resolve "google.com"]
/tool torch interface=ether1 port=53 protocol=udp duration=10
```

Lulus: counter 30 naik terus, 40/41 hanya naik saat ada tembakan luar, `LAN_DNS` 9–11 entri, cache
bertambah, `:resolve` <1 dtk, `torch` uplink ~0 byte port 53.

**v7-only** (jangan di 6.49): `use-doh-server=` di `/ip dns`, `dns static ... type=FWD`, dan
`/ip/dns/cache` sebagai objek terpisah. Dokumen ini hanya memakai `regexp=` + `cache-size` 6.49.

## Yang ditolak

- **`allow-remote-requests=no`** — mematikan DNS semua pelanggan + login hotspot; menutup resolver
  dengan mematikan layanan bukan penutupan.
- **`action=drop` polos di chain input** — membunuh DHCP/ICMP/keepalive PPPoE. Drop selalu dibatasi
  protocol + dst-port + src-address-list.
- **700 entri address-list per-lease** — churn tiap reconnect, `find` makin mahal.
- **Blok UDP/53 di chain `forward`** — memutus pelanggan sah pemakai resolver lain, tanpa menutup
  resolver di router.
- **`dst-limit` sebagai limiter per-klien** — rate-nya per dst-address (router); klaim menyesatkan.
- **`action=reject` dari WAN** — membalas dan mengonfirmasi keberadaan resolver.
- **DoH/DoT sebagai "perbaikan"** — v7-only, port 53 tetap terbuka.
- **Eksekusi ke router** — berkas ini dokumen; eksekusi menunggu operator.
