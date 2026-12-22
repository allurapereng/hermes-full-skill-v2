---
name: proxy-residential-us
description: 'Use when butuh proxy US residential atau static ISP.'
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [proxy, residential, isp, us, egress]
    related_skills: [egress, hma, browser-signup]
---

## When to use
- Butuh exit IP **US** yang lolos cek "bukan datacenter" (signup, verifikasi wilayah, scraping ringan).
- Punya daftar proxy dan harus memilah mana ISP asli, mana hosting, mana MITM.
- Memilih provider berbayar vs memanen daftar gratis sebelum keluar uang.

Bukan untuk: memutuskan rute egress VPS (itu `egress`), tunnel WireGuard/HMA (`hma`), atau login otomatis (`browser-signup`).

## Alur kerja
1. Tetapkan kelas yang dibutuhkan: rotating residential (per GB) atau static ISP (sesi panjang). Datacenter hanya untuk target ringan.
2. Panen daftar (proxifly `countries/US`, ProxyScrape) atau ambil kredensial vendor.
3. Saring protokol (`grep '^socks5://'`), dedup, lalu uji 4 lapis: IP keluar → ASN/tipe → RDAP/BGP/rDNS → SOCKS5 UDP.
4. Buang MITM (curl exit 60) dan timeout; tandai `hosting=true` sebagai datacenter.
5. Ukur latensi **ke target**, bukan hanya ke `api.ipify.org`; pilih jalur per target.
6. Untuk browser, arahkan lewat hub HTTP lokal (`hub.py`) atau pin satu upstream; jangan beri `socks5://` mentah ke Chromium.
7. Catat jalur hidup di `upstream.json`/`status.json`, lalu pakai `rot.py get <url>` untuk failover.


## Kelas IP (urutan kualitas)
1. **Residential / rotating** — IP rumah ISP, diputar; mahal, per GB.
2. **Static ISP** ("static residential") — IP tetap milik ISP asli; cocok untuk sesi lama.
3. **Datacenter** — murah/gratis, `hosting=true`; ditolak target ketat.
4. **Publik gratis** — 95% datacenter atau sudah mati; hanya pelengkap.

## Sumber gratis (terukur 20 Des 2026)
```
proxifly/free-proxy-list via jsDelivr (diperbarui tiap 5 menit, tanpa auth):
  /proxies/all/data.txt             364 KB · 13.362 entri (socks5 212 KB)
  /proxies/countries/US/data.txt     83 KB · 2.997 entri  ← pakai ini untuk US
  /proxies/protocols/socks5/data.txt
base: https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main
```
Lain: ProxyScrape, proxmint, hproxy-com, MuhammadUsamaMX/Free-Proxy-Hunter (revalidasi per jam). Ambil `.txt` lalu saring `socks5://`.

## Uji 4 lapis sebelum percaya (resep)
1. **IP keluar** — `curl -s https://api.ipify.org` lewat proxy; harus beda dari IP VPS.
2. **ASN & tipe** — `http://ip-api.com/json/<ip>?fields=country,as,isp,proxy,hosting` (gratis, ~45 req/mnt). `hosting:false` dan `isp` nama ISP = kandidat residential. `proxy:true` = ditandai sebagai proxy (sering ditolak target ketat).
3. **RDAP/BGP** — `https://rdap.org/ip/<ip>` (country + netblock) dan `https://api.bgpview.io/ip/<ip>` (origin ASN, prefix); rDNS `dig +short -x <ip>` — ISP asli punya PTR `*.dsl.t-isp.com` dsb.
4. **SOCKS5 UDP** — banyak "static ISP" murah hanya TCP; `UDP ASSOCIATE` diam-diam drop (merusak QUIC/WebRTC).

Skrip cepat: `scripts/uji_proxy.py` (arg: file daftar proxy atau satu proxy).

## Provider (kelas, bukan harga — cek sendiri)
- **Static ISP US**: Webshare, NanoIP, IPRoyal static, NetNut, SOAX, Bright Data (mahal, enterprise).
- **Rotating residential**: Bright Data, Oxylabs, Smartproxy/Decodo, SOAX, IPRoyal.
- Kunci API biasanya `host:port:user:pass`; uji dulu 5 menit sebelum beli volume.
- Trial resmi: Webshare memberi kuota proxy gratis (klaim di akun), ProxyScrape uji 7 hari.

## Failover egress otomatis (rot.py) — kalau IP utama kena blokir, pindah IP
`/root/rot/rot.py` (semudah `rot.py get <url>`) mencoba jalur berurutan: **direct → upstream #1 → #2 → #3 …**
Ambil daftar jalur dari `/root/proxyhub/status.json` (health hub tiap 2 menit). Balasan dianggap BLOKIR bila
kode 403/429/451/503 **atau** badan memuat penanda (just a moment, access denied, captcha, verify you are human,
blocked, you can't create, too many requests). Log: `/root/rot.log`.

```bash
python3 /root/rot/rot.py ip                 # IP keluar tiap jalur
python3 /root/rot/rot.py get https://target # failover otomatis, cetak {"jalur","kode","ok"}
python3 /root/rot/rot.py sapu 200           # panen ulang daftar US → uji → tambah ke upstream.json
bash /root/rot/muse_failover.sh J43BBB 50   # akun Muse: coba tiap jalur sampai sukses (saklar FAILOVER-STOP)
```
Jebakan: proxy publik **timeout ke situs besar** (quora/zillow 403 direct → semua upstream timeout), jadi failover
hanya menolong kalau upstream-nya memang lolos. Chrome menerima `socks5://` (bukan `socks5h://`), tetapi
proxy publik mentah sering putus di tengah sesi (ERR_NETWORK_CHANGED / ERR_TUNNEL_CONNECTION_FAILED)
→ untuk browser pakai hub HTTP di bawah.

**Urutan jalur ditentukan per target, bukan sekali untuk semua.** IP yang lebih "bagus" secara ASN bisa lebih buruk
di target tertentu: halaman Cloudflare yang sama membalas blokir untuk IP residential hasil panen tetapi lolos dari IP
VPS. Jadi uji target itu sendiri lewat direct **dan** satu proxy sebelum menyimpulkan; deteksi halaman blokir dari
badan (`Sorry, you have been blocked`, `Just a moment`, `Access denied`) dan pindah jalur — status 200 halaman
blokir bukan keberhasilan.

## Hub HTTP lokal (proxyhub) — pintu untuk browser
`/root/proxyhub/hub.py` = HTTP-CONNECT proxy `127.0.0.1:8899` (systemd `proxyhub`, Restart=always):
health upstream tiap 2 menit (HTTPS tanpa fallback → MITM dibuang), rotasi di antara upstream lat ≤ 2 dtk,
fallback 3 kandidat per CONNECT, fail-closed 503. Env: `HUB_PORT`, `HUB_UPS`, `HUB_STATUS`, `HUB_LOG`.

Instance "pinned" satu upstream — dipakai saat aplikasi butuh IP tertentu:
```bash
HUB_PORT=8898 HUB_UPS=/root/rot/ups-alibaba.json HUB_STATUS=/root/rot/status-alibaba.json \
  HUB_LOG=/root/rot/hub-alibaba.log python3 /root/proxyhub/hub.py
curl -x http://127.0.0.1:8898 https://api.ipify.org    # cek IP keluar = upstream pinned
MUSE_PROXY_URL=http://127.0.0.1:8898 ...                # browser: HTTP proxy, bukan socks5 mentah
```
Pitfall: **lolos health-check ≠ cepat ke target** — upstream terukur 0,24 dtk ke `api.ipify.org` tapi 15 dtk
ke target lain. Ukur per target sebelum memilih jalur; jangan andalkan kolom `lat` di status.json.
Kalau hub dijalankan dari terminal foreground/background, proses anak bisa tetap memegang port setelah
induknya mati (bind `Address already in use`) → jalankan sebagai unit systemd atau matikan PID pemegang port.

## Jebakan yang sudah menggigit
- **Hasil ukur daftar gratis (dari VPS)**: 12 proxy `socks5://` acak dari `countries/US` → **0 lolos**: 10 MITM (curl exit 60), 2 timeout. Sapuan 300 kandidat: 247 MITM · 46 timeout · 7 lolos (6 residential `hosting=false`: TDS, Cox, Charter, eSited, WNET, Spectrum; 1 datacenter Alibaba). Jangan buang waktu menyapu daftar gratis untuk target ketat; pakai hanya sebagai pelengkap atau sumber rotasi cepat.
- **MITM TLS**: banyak proxy publik mengganti sertifikat (self-signed in chain). Uji `curl -sS -x socks5h://... https://example.com` — exit 60 = MITM, buang. Di daftar kita, 142.54.x:4145 MITM.
- **IPv6**: kebanyakan proxy tanpa IPv6 — wajib matikan preferensi IPv6 di browser/klien.
- **Proxy mati palsu**: uji harus HTTPS tanpa fallback HTTP; fallback `http://` menyembunyikan MITM.
- **ip-api gratis**: kuota per menit; batch dengan jeda, jangan paralel 50.
- **SOCKS5 ber-auth**: Chromium tak terima SOCKS5 ber-auth → jangan beri browser `socks5://user:pass@…`; jalankan hub/relay HTTP lokal (`hub.py` di atas) dan arahkan browser ke `http://127.0.0.1:<port>`.
- **Upstream ber-auth ditolak** dengan `curl: (97) User was rejected by the SOCKS5 server (1 1)` = kredensial di sisi penyedia sudah tidak berlaku (bukan host mati); minta kredensial baru, jangan ulangi percobaan yang sama.
- Klaim "US residential" dari vendor: verifikasi lewat lapis 2 & 3; banyak blok ternyata hosting ASN (M247, Choopa, Leaseweb, OVH, DigitalOcean).

## Perintah kunci
```bash
# panen daftar US lalu saring socks5
curl -s https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/countries/US/data.txt | grep '^socks5://' | sort -u > /tmp/us.txt
wc -l /tmp/us.txt
# uji satu
curl -sS --max-time 8 -x socks5h://1.2.3.4:1080 https://api.ipify.org
# tipe ASN
curl -s "http://ip-api.com/json/1.2.3.4?fields=country,as,isp,proxy,hosting"
# RDAP + BGP
dig +short -x 1.2.3.4; curl -s https://rdap.org/ip/1.2.3.4 | head -c 300; curl -s https://api.bgpview.io/ip/1.2.3.4 | head -c 300
```

## Verifikasi
- `python3 scripts/uji_proxy.py /tmp/us.txt 50` harus melaporkan MITM/timeout terpisah dan minimal satu `ok:true` bila daftar memang hidup.
- Cek `curl -sS -x socks5h://<px> https://api.ipify.org` menghasilkan IP ≠ IP VPS dan exit 0.
- `curl -s "http://ip-api.com/json/<ip>?fields=country,hosting,proxy"` harus `country:US`, `hosting:false` untuk kandidat residential.
- Uji yang sama 2× pada satu proxy; hasil tidak stabil = buang.

## Sumber
- https://github.com/proxifly/free-proxy-list — daftar gratis per negara/protokol lewat jsDelivr, diperbarui tiap 5 menit.
- https://ip-api.com/docs/api:json — field `country,as,isp,proxy,hosting` dan kuota per menit.
- https://rdap.org — RDAP untuk netblock dan country pemilik IP.
- https://www.team-cymru.com/ip-asn-mapping — origin ASN / prefix BGP sebagai pembanding `api.bgpview.io` (yang bisa tak terjangkau dari VPS).

## Rujukan
- proxifly/free-proxy-list (GPLv3) · ProxyScrape free-proxy-list
- NanoIP: 4-layer verification (RDAP, BGP origin, rDNS, SOCKS5 UDP) — dev.to/nanoipnet
- IPinfo ASN API: field `type` ∈ isp|hosting|business|education|government
