## DNS ROS 6.49 — CCR1009, 341 PPPoE + 393 hotspot

Awal: `allow-remote-requests=yes` tanpa aturan port 53 (open resolver), cache 9900 KiB penuh domain chatty, upstream 8.8.8.8 + 1.1.1.1. Target: resolver tertutup, cache sehat, lookup sampah dipotong, klien jalan.

### 1. Cache: KiB, entri, kapan besar merugikan

Default v6:

| Properti | Default | Catatan |
|---|---|---|
| `cache-size` | 2048 | **satuan KiB**, rentang 64..4294967295 |
| `cache-max-ttl` | 1w | batas atas; TTL upstream lebih pendek tetap dipakai |
| `max-concurrent-queries` | 100 | query paralel |
| `max-concurrent-tcp-sessions` | 20 | |
| `query-server-timeout` | 2s | per server |
| `query-total-timeout` | 10s | total; ≥ server-timeout × jumlah server |
| `cache-used` (ro) | – | KiB terpakai sekarang |

Entri tak bisa ditebak dari KiB; ukur rasio:

```
/ip dns print
/ip dns cache all print count-only
```

`byte/entri = cache-used × 1024 / jumlah entri` (saat cache hampir penuh). Kira-kira: 9900 KiB ≈ 30–60 ribu entri (170–330 B/entri); cek dengan rumus ini.

Kapan 9900 KiB merugikan:
- **Memori** — bukan masalah di sini (RAM 1,98 GB, ~1,74 GB bebas).
- **Thrash** — cache penuh telemetry ber-TTL pendek membuang entri panas (CDN, OCSP, API) → miss/upstream naik. Obatnya potong domain sampah (§5).
- **Poisoning** — entri hidup sampai `cache-max-ttl`; makin besar cache + panjang TTL, makin lama record/NXDOMAIN palsu bertahan. Resolver terbuka: menutup port 53 (§3) lebih penting daripada ukuran cache.

```
/ip dns set cache-size=4096 cache-max-ttl=1d max-concurrent-queries=300 \
  max-concurrent-tcp-sessions=50 query-server-timeout=2s query-total-timeout=6s
/ip dns cache flush
```

4096 KiB ≈ 2× default; `cache-max-ttl=1d` memotong retensi. Sesudahnya: `cache-used` mentok di `cache-size` → 8192 atau potong domain chatty.

### 2. cache-max-ttl & max-concurrent-queries yang aman

- Naikkan paralel bertahap 100 → 300; tiap query in-flight makan slot + RAM. Jangan 1000.
- `query-total-timeout=6s`: slot tak tertahan 10s saat upstream loss (2 server × 2s).
- Slot habis: klien timeout, `/ip dns print` normal, log kosong, pulih sendiri → naikkan slot atau pendekkan timeout.
- `cache-max-ttl` jangan >1d: makin lama poisoning bertahan, makin banyak nama mati menumpuk.

### 3. Tutup open resolver tanpa memutus pelanggan

`allow-remote-requests` **tetap yes**; yang dibatasi cuma sumber paket ke port 53. Klien sah dari pool (interface PPPoE dinamis tak bisa masuk interface-list).

```
/ip pool print
/ip firewall address-list add list=dns-clients address=10.10.0.0/16 comment=pppoe-pool
/ip firewall address-list add list=dns-clients address=10.20.0.0/16 comment=hotspot-pool
/ip firewall address-list add list=dns-clients address=192.168.88.0/24 comment=mgmt
```

Ganti CIDR dari `/ip pool print`. Opsional otomatis PPP: `/ppp profile set [find] address-list=dns-clients` (bukti `/ppp profile print detail`).

Urutan: accept dulu, drop belakangan; dibalik = semua putus. Tambah dengan drop `disabled=yes`:

```
/ip firewall filter
add chain=input protocol=udp dst-port=53 src-address-list=dns-clients action=accept comment=dns-lan-udp
add chain=input protocol=tcp dst-port=53 src-address-list=dns-clients action=accept comment=dns-lan-tcp
add chain=input protocol=udp dst-port=53 action=drop disabled=yes comment=dns-drop-external-udp
add chain=input protocol=tcp dst-port=53 action=drop disabled=yes comment=dns-drop-external-tcp
```

Posisi: sebelum drop umum `input` (`place-before=` bila perlu). Aktifkan bertahap:

```
/ip firewall filter enable [find comment~"dns-drop-external"]
/ip firewall filter print stats where comment~"dns-"
```

Rollback: `/system scheduler add name=dns-rollback interval=0s on-event="/ip firewall filter disable [find comment~\"dns-drop-external\"]"`.

Uji dari luar (VPS):
```
dig @<IP-WAN> example.com +time=2 +tries=1     # timeout
```

Dari dalam: `dig @<IP-LAN> example.com +short` → tetap menjawab. Utuh: `/ppp active print count-only` (341), `/ip hotspot active print count-only` (393).

### 4. Forwarder ISP + DoH

Resolusi tercepat biasanya resolver ISP yang masuk otomatis — cek `/ip dns print`, baris `dynamic-server`: jalur terpendek (<5 ms), akurat untuk CDN lokal.

Uji, pilih 2 terbaik (RTT rendah, 0% loss); jangan 4–6 server:

```
/ping 202.134.1.10 count=5
/ping 1.1.1.1 count=5
/ip dns set servers=202.134.1.10,1.1.1.1
```

Kandidat di ID: Telkom `202.134.1.10` / `202.134.0.155`, Cloudflare `1.1.1.1` (PoP Jakarta), Google `8.8.8.8`. RTT berubah per lokasi/waktu — ini kandidat, putuskan dari `/ping`.

DoH sejak **RouterOS 6.47** (`use-doh-server`), jadi 6.49.23 mendukung:

```
/tool fetch url="https://cacerts.digicert.com/DigiCertGlobalRootCA.crt.pem"
/certificate import file-name=DigiCertGlobalRootCA.crt.pem
/ip dns set use-doh-server=https://cloudflare-dns.com/dns-query verify-doh-cert=yes
/ip dns static add name=cloudflare-dns.com address=1.1.1.1
```

v6: DoH menang atas `servers`, butuh satu DNS biasa untuk bootstrap hostname DoH, **tak kompatibel dengan static `type=FWD`**. Pada 500–800 Mbps + CPU 45–65% tiap miss = TLS baru: pakai hanya bila perlu privasi/compliance, ukur `/system/resource print` sebelum vs sesudah.

### 5. Static/regexp untuk domain chatty

v6: `/ip dns static` menerima pola regex (contoh resmi `regexp=`; tabel properti manual `regex`). Nama yang bukan nama DNS valid otomatis dianggap regex (flag `R`). Urutan: regex dulu, lalu plain. Case-sensitive → huruf kecil semua. Manual: regex "significantly slower" → ≤10–20 entri. Static dijawab langsung, tak makan kuota `cache-size`.

```
/ip dns static add regexp=".*\\.appsflyersdk\\.com$" type=NXDOMAIN comment=no-attrib
/ip dns static add regexp=".*\\.app-measurement\\.com$" type=NXDOMAIN comment=no-firebase
```

| Pola | Aksi | Risiko |
|---|---|---|
| `.*\.appsflyersdk\.com$` | NXDOMAIN | aman; atribusi install mati |
| `.*\.app-measurement\.com$`, `.*\.firebaseinstallations\.googleapis\.com$` | NXDOMAIN | analytics mati, app inti jalan |
| `.*\.ocsp.*` | **jangan** | revocation check mati (soft-fail) → keamanan turun |
| `.*\.cloudfront\.net$` | **jangan** lebar | CDN asli (gambar/update/API) ikut mati; nama spesifik saja |
| `play\.googleapis\.com` | hati-hati | dipakai Play Services inti |

Risiko lain: app retry agresif (query tetap datang) dan tiap query non-match tetap dievaluasi regex.

### 6. Verifikasi

| Tujuan | Perintah | Harapan |
|---|---|---|
| Setelan | `/ip dns print` | cache-size 4096KiB, query paralel 300, allow-remote-requests=yes |
| Entri | `/ip dns cache all print count-only`; `/ip dns cache print count-only` | A ⊂ all; bandingkan `cache-used` |
| Hit vs miss | dari klien: `dig @<IP-LAN> example.com` 2× ("Query time") | miss 20–80 ms, hit <1 ms |
| Tertutup | dari VPS: `dig @<IP-WAN> example.com +time=2 +tries=1` | timeout; counter rule naik |
| Utuh | `/ppp active print count-only`; `/ip hotspot active print count-only` | 341 / 393 tidak turun |

`/ip dns cache flush` → `cache-used` ~0KiB. Tak ada counter hit/miss native; hit rate hanya dari latency klien atau statistik upstream.

### v7-only (jangan di 6.49)

`match-subdomain=yes` di `/ip dns static`; `doh-timeout=`, `doh-max-concurrent-queries`, `doh-max-server-connections` di `/ip dns set` (v6 hanya `use-doh-server` + `verify-doh-cert`).

## Yang ditolak

- "Cache besar bikin lookup walk linear/O(n)" — tak ada dokumentasi MikroTik soal struktur cache.
- Angka pasti byte/entri (mis. 180 B) — tidak dipublikasikan; hanya dari pengukuran (§1).
- Hit rate native — 6.49 tak punya counter hit/miss DNS.
- Batas atas resmi `max-concurrent-queries` — manual hanya `integer`; 300 pilihan operasional.
- `regexp=` vs `regex=` — manual v6 tak konsisten; tanpa console tak pasti. Fallback: pola di `name=` (auto-deteksi, flag `R`).
- `type=NXDOMAIN` tanpa `address` di build 6.49.23 — tidak diuji, tak ada akses router.
- Peringkat "forwarder tercepat ID" — RTT bergantung lokasi/waktu; sah hanya metode `/ping`.
- Dampak CPU DoH di CCR1009 (tile) — tak ada benchmark publik.
- `/ppp profile address-list` — ada di keluarga v6, tak diverifikasi di 6.49.23.
