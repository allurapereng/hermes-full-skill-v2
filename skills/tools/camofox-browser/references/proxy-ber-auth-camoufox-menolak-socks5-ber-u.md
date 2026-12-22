# Proxy ber-auth: Camoufox menolak SOCKS5 ber-username/password → relay gost lokal (terbukti)

## Proxy ber-auth: Camoufox menolak SOCKS5 ber-username/password → relay gost lokal (terbukti)
- Firefox/Camoufox menolak proxy SOCKS5 yang butuh autentikasi. Gejalanya bukan 403 biasa, tapi gagal launch:
  `BrowserType.launch: Browser does not support socks5 proxy authentication`.
  Jadi `proxy={"server":"socks5://h:p","username":u,"password":w}` TIDAK akan jalan.
- Obat: jalankan relay lokal tanpa auth yang meneruskan ke proxy ber-auth, lalu browser memakai relay itu.
  ```bash
  curl -sSL -o gost.tgz https://github.com/go-gost/gost/releases/download/v3.0.0/gost_3.0.0_linux_amd64.tar.gz
  tar xzf gost.tgz    # biner ~31 MB
  ./gost -L socks5://127.0.0.1:1080 -F "socks5://USER:PASS@HOST:PORT" &
  curl -s --socks5-hostname 127.0.0.1:1080 https://ipinfo.io/json   # verifikasi IP keluar DULU
  ```
  lalu `proxy={"server":"socks5://127.0.0.1:1080"}` di Camoufox.
- **Verifikasi IP keluar sebelum otomasi apa pun**: `ipinfo.io/json` → cek `org`/`hostname`. Proxy "US" yang
  keluar di ASN datacenter (mis. `AS-...cloud`) akan ditolak situs yang memblokir datacenter; yang lolos
  biasanya residensial (`*.fios.verizon.net`, `*.sub-97-239-199.myvzw.com`). Satu proxy bisa memberi IP
  berbeda antar request (rotasi) — kunci sesi bila situs menuntut IP konsisten.
- **Proxy bisa mati di tengah kerja.** Gejalanya di browser `NS_ERROR_CONNECTION_REFUSED`, bukan halaman
  target. Uji hulu langsung sebelum menyalahkan skrip: `curl --socks5-hostname HOST:PORT -U USER:PASS
  https://ipinfo.io/ip`; kosong/`exit 97` = proxy menolak koneksi (paket habis/rotasi), bukan salah kita.
  Ulangi pekerjaan hanya setelah uji itu memberi IP.
- **Relay harus hidup lepas dari shell pemanggilnya**: `nohup ./gost … &` mati saat sesi terminal ditutup.
  Pakai `setsid ./gost -L socks5://127.0.0.1:1080 -F "socks5://USER:PASS@HOST:PORT" >/root/gost/gost.log 2>&1 &`,
  lalu cek `ss -ltn | grep :1080` sebelum lanjut.
- Situs yang memblokir kelas IP (bukan captcha) akan tetap menolak walau fingerprint browser sempurna;
  jalur yang benar adalah IP residensial, bukan menambah trik fingerprint.

