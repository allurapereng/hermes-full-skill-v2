# Akses ber-IP untuk platform penghasilan — aturan praktis

Kelas situs ini (GPT/survei/cashback/AI-training) menyaring **asal IP**, bukan hanya di ToS.

## Yang terbukti ditolak (dengan cara membuktikannya)

- IP VPS/datacenter: halaman balas **"Access Denied"** dan mencetak IP kita di badan halaman
  (`Client IP: <ip>`). Grabbing halaman itu + grep `Access Denied` = bukti keras, bukan dugaan.
- Exit **Tor**: sama — diblokir, dan IP exit node tetap tercetak di halaman.
- Proxy publik: sebagian tembus untuk HTTP client, tetapi lihat batasan di bawah.

Cara memeriksa IP keluar sebelum menyalahkan skrip:

```bash
curl -s -m 10 https://ipinfo.io/json          # ip, city, org (ASN)
curl -s -m 20 --socks5-hostname 127.0.0.1:9052 https://api.ipify.org   # lewat Tor
curl -s -m 20 --socks5-hostname 127.0.0.1:9052 https://check.torproject.org/api/ip
curl -s -m 20 --socks5-hostname <ip:port> https://api.ipify.org?format=json   # lewat SOCKS mana pun
```

Checksum IP keluar itu wajib: **`{"ip":"<ip-vps>"}` pada respons "berhasil" = proxy DILEWATI**, bukan bukti sukses.

## Urutan jalur akses (risiko rendah → tinggi)

1. Platform worldwide yang menerima Indonesia dari **IP rumah operator** (tanpa proxy). Paling sehat.
2. Payout PayPal/kripto (hindari voucher region-locked).
3. Proxy **residensial berbayar** (harga nyata 2026: DataImpulse ~$1/GB, Decodo ~$4/GB, IPRoyal ~$7,35/GB).
4. VPN komersial — ToS banyak platform melarang, poin bisa hangus.
5. Proxy SOCKS5 **gratis publik** — paling rapuh dan paling berisiko.

## Proxy SOCKS5 gratis: kenyataan yang terukur

- Hidup-hidupnya kecil dan **tidak stabil**: satu proxy bisa menjawab `HTTP 200` lalu mati beberapa menit kemudian;
  proxy yang lulus 2/2 bisa mati dalam 10 menit. Karena itu WAJIB ada rotasi + failover, bukan memakai satu proxy.
- **Menyadap TLS.** Bukti nyata: `curl` lewat proxy itu jalan, tetapi browser gagal dengan
  `SEC_ERROR_UNKNOWN_ISSUER` (sertifikat diganti di tengah jalan).
- **Chrome juga sering tidak bisa** memakainya: `--proxy-server=socks5://ip:port` → `ERR_PROXY_CONNECTION_FAILED`
  walau klien HTTP Python/curl tembus. Jadi jangan rancang alur browser di atas proxy gratis.
- **Aturan keras:** proxy gratis hanya untuk fetch read-only (tanpa cookie, tanpa kredensial, tanpa form).
  Jangan pernah login/daftar akun lewat proxy gratis. Tujuan yang sah: fetch publik, lintas-geo, uji reachability.
- Proxy publik yang butuh **user:pass hampir tidak ada** di daftar gratis; formatnya `ip:port`.
- **Kecepatan HTTP tidak menjamin tembus HTTPS/TLS**: ada proxy yang balas 66–105 ms ke HTTP tetapi SSL-nya ditolak;
  urutkan kandidat dengan uji HTTPS, bukan uji HTTP.

## Prosedur panen + verifikasi SOCKS5 (yang terbukti)

1. **Panen banyak sumber** (jangan satu): TheSpeedX/PROXY-List, monosans/proxy-list, hookzof/socks5_list,
   proxifly/free-proxy-list, zloi-user/hideip.me, proxy-list.download, proxyscrape (`?protocol=socks5&country=us`),
   spys.me/socks.txt. Dedup jadi satu himpunan `ip:port` (sumber bisa 404/kosong — catat, jangan anggap alat rusak).
2. **Satu koneksi = tiga data.** Lewat SOCKS5, `GET http://ip-api.com/line/?fields=status,countryCode,isp,proxy,hosting`
   sekaligus memberi: hidup? · negara · ISP. Jauh lebih hemat daripada uji hidup lalu geo terpisah.
3. **Tentukan ambang kelas latensi** dan tulis di laporan: cepat `<200 ms` · layak `200–500 ms` · lambat `>500 ms`.
   Proxy gratis biasanya **0 cepat · segelintir layak · sisanya lambat**.
4. **Saring ke HTTPS** sebelum dipakai: 2 percobaan TLS ke `https://api.ipify.org?format=json`, simpan `sukses :2`.
   Baru setelah itu **saring ke target kerja** (mis. endpoint publik `login.microsoftonline.com`), 2 percobaan lagi.
5. **Uji guna nyata**: pakai target yang kita tahu memblokir IP VPS, dan catat pembandingnya (mis. situs X balas 403
   dari VPS tetapi 200 dari satu proxy). Ini bukti nilai, bukan sekadar "hidup".
6. **Saring ulang tepat sebelum dipakai.** Daftar hasil panen pagi sudah basi siang — sediakan skrip saring cepat
   (`uji_ms.py`-gaya) yang menulis satu berkas "tembus target X saat ini", dan pasang loop 6 jam tanpa notif.
7. **Rotasi + penalti**: pilih acak dari 5 teratas, dan pensiunkan proxy setelah 2 kegagalan berurutan.

## JEBAKAN KODE PYTHON (yang menelan waktu)

- **TLS di atas SOCKS5: `connect()` DULU, baru `wrap_socket()`.**
  ```python
  raw = socks.socksocket(); raw.set_proxy(socks.SOCKS5, ip, int(port), rdns=True)
  raw.connect((host, 443))                                  # lewat proxy
  s = ssl.create_default_context().wrap_socket(raw, server_hostname=host)
  ```
  Kalau dibalik (`wrap_socket` dulu, `s.connect` kemudian), `SSLSocket` memakai `socket.socket.connect` biasa →
  **proxy dilewati** dan hasilnya "berhasil" palsu. Penjaga: selalu cetak IP keluar dan bandingkan dengan IP VPS.
- **PySocks menolak IPv6** (`PySocks doesn't support IPv6: ('2a06:…',443,0,0)`) dan Cloudflare punya AAAA record.
  Paksa IPv4 sebelum memasang proxy:
  ```python
  _asli = socket.getaddrinfo
  socket.getaddrinfo = lambda h,p,fam=0,*a,**k: _asli(h,p,socket.AF_INET,*a,**k)
  ```
- **Patch `socket.socket = socks.socksocket` bersifat GLOBAL.** Kalau proxy gagal lalu mau jatuh ke jalur langsung,
  pulihkan dulu socket & getaddrinfo aslinya — kalau tidak, "fallback langsung" masih ikut proxy dan ikut gagal.
- **Pasang PySocks dengan interpreter yang benar**: `python3 -m pip install pysocks` (bukan `pip` polos — di VPS
  `python3` bisa menunjuk venv lain, dan `import socks` akan gagal padahal instalasi "sukses").
- `curl --socks5-hostname ip:port` adalah jalur verifikasi tercepat satu proxy tanpa menulis kode.

## Alat rotasi (sudah ada di VPS)

```bash
python3 /root/ladang/akun/uji_socks.py 120        # panen kandidat dari daftar publik + handshake SOCKS5 + cek IP keluar
python3 /root/ladang/akun/uji_socks_us.py 400     # versi kedua: verifikasi negara lewat ip-api.com, simpan yang US saja
python3 /root/ladang/akun/rotasi.py --uji         # urut tercepat → proxy-hidup.json
python3 /root/ladang/akun/bypass.py tembus <url>  # coba satu-satu sampai halaman ASLI; simpan proxy-penang.txt
python3 /root/ladang/akun/bypass.py jaga 300      # daemon health-check (PM2 `bypass-jaga`)

# rangkaian panen → HTTPS → target kerja (di /root/ladang/proxy/)
python3 /root/ladang/proxy/socks_us.py         # panen 11 sumber → hidup → US  → socks-us.json/.txt
python3 /root/ladang/proxy/verifikasi_all.py   # saring HTTPS (2 percobaan) → socks-us-siap.json/.txt
python3 /root/ladang/proxy/uji_ms.py           # saring ke login.microsoftonline.com → socks-us-microsoft.json/.txt
python3 /root/ladang/proxy/rotasi_us.py        # pilih() round-robin + tandai() pensiun setelah 2 gagal
# PM2 `socks-us-jaga` = loop 6 jam (panen ulang + verifikasi), tanpa notif
```

Skala nyata satu putaran: ~8.200 kandidat → ~490 hidup → ~230 US → ~45 siap HTTPS → **satu** yang tembus target
keras (4.000 ms). Rencanakan alur kerja dengan asumsi hasil akhir puluhan, bukan ribuan.

Sumber daftar publik yang terbukti bisa diunduh: TheSpeedX/PROXY-List, monosans/proxy-list,
proxyscrape API (`?protocol=socks5&country=us`), proxylist.geonode.com API.

## Sumber data tambahan

- Header UA browser WAJIB untuk cek HTTP; `Python-urllib` dan UA kosong dibalas 403 oleh bot-management Cloudflare.
- Situs yang balas 403 ke curl sering tetap hidup di browser/HP — catat "perlu browser", bukan "mati".
