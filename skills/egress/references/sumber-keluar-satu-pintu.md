## Sumber keluar, satu pintu

| Profil | Jalur | Proxy |
|---|---|---|
| `off` | langsung (IP VPS) | — |
| `prio` | **SOCKS5 milik operator, paling depan** (dipakai saat IP VPS diblok target) | dari `/root/.secrets/socks-prio.txt` (`host:port:user:pass`) |
| `us`  | WireGuard ke VPS US milikmu | `socks5h://10.200.0.2:1080` |
| `pool` | SOCKS5 US hasil panen (IP keluarnya BERBEDA dari VPS) | `/run/us-egress/pool-terpilih` |
| `hma` | OpenVPN HMA (baca catatan di bawah) | `socks5h://10.201.0.2:1080` |
| `res` | proxy residensial cadangan | dari `/etc/us-egress/residential.env` |

```bash
egress-ctl use prio|us|pool|hma|res|off   # pindah sumber
egress-ctl auto                     # pilih sendiri: prio -> us -> pool -> hma -> res, ambil yang keluar US
egress-ctl status                   # keadaan SEMUA sumber sekaligus
egress-ctl rotate                   # rotasi sesuai profil aktif (pool -> host berikutnya)
egress-ctl pool-isi                 # susun /etc/us-egress/pool.txt dari hasil panen
egress-ctl pool-pilih               # uji PARALEL semua host, simpan yang tercepat
/opt/us-egress/bin/egress-test      # uji resmi: semua sumber + fail-closed + browser + TZ
```

`egress-test` adalah uji yang dipakai saat operator bertanya "VPN-nya jalan?". Ia mencetak tabel per sumber (exit
IP, negara, ASN, geo Cloudflare, latensi, unduh MB/s, ada-tidaknya IPv6), menguji fail-closed hidup-hidup (tunnel
dimatikan → permintaan WAJIB gagal sementara kontrol langsung tetap 200), menguji lapisan browser, dan membandingkan
`TZ` env dengan lokasi IP keluar. Pakai itu; jangan merangkai ulang ujinya satu per satu tiap sesi.

Catatan `us` vs `pool`: WireGuard bukti RUTE (trafik lewat tunnel, fail-closed) — kalau server WG-nya VPS ini sendiri,
IP keluarnya SAMA dengan IP VPS sehingga "beda IP" tidak bisa dibuktikan dari situ. Yang benar-benar memberi IP US lain
adalah `pool` (ratusan host hasil panen) dan `res`.

`auto` menguji tiap sumber dengan `curl -x <proxy> ipinfo.io/json` dan memilih yang
`country == US`; kalau tidak ada yang lolos, ia berhenti dengan pesan jelas (bukan diam-diam pakai IP asli).

**Catatan HMA**: OpenVPN HMA sudah dipensiunkan pihak HMA (config resmi 301 → NXDOMAIN, endpoint
`*.hma.rocks` SERVFAIL) — lihat `/opt/hma/EVIDENCE-hma-openvpn-mati.md`. Profil `hma` tetap disediakan;
begitu config baru ada, `auto` akan memakainya sendiri.

Catatan skema: **curl/python = `socks5h://`** (DNS di proxy). **Browser = `socks5://`**
(Chromium melakukan resolusi DNS di proxy). Keduanya sudah diurus otomatis.

