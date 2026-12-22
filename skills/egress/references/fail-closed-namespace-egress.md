# Egress namespace fail-closed — deploy, gejala, batas

## Topologi

```
agent (host ns) → 10.200.0.2:1080 → [netns usegress] → wg-us → VPS US → internet
                 (veth internal)     IPv6 mati,
                                     hanya SATU default route
```

Profil ditukar lewat `/etc/us-egress/profile` (`off` | `us` | `hma` | `res`); agen hanya perlu satu
perintah `egress-ctl use <profil>` (atau `auto` untuk memilih sumber US yang hidup).
Veth host `10.200.0.1/30` ↔ ns `10.200.0.2/30`.

## Urutan deploy (dua sisi)

Sisi server (VPS US, satu kali per VPS):

```bash
PORT=51831 PEERS=2 bash server/setup-us-server.sh      # wg0 + NAT + simpan iptables
scp root@<ip-us>:/root/us-*.conf /opt/us-egress/pool/  # dijalankan dari VPS agent
```

Sisi agent:

```bash
bash install.sh
ln -sfn /opt/us-egress/pool/us-01.conf /opt/us-egress/active.conf
egress-ctl use us && systemctl restart us-egress
egress-ctl doctor          # wajib PASS (kecuali 'bukan ASN datacenter' bila server = datacenter)
```

Menguji tanpa VPS US kedua: VPS agent yang IP-nya sudah di region tujuannya bisa dipakai sebagai *server*
uJI — arahkan `Endpoint` peer ke veth host (`10.200.0.1:PORT`) supaya seluruh rantai terbukti tanpa lewat
internet. Yang diuji tetap sah (ns → veth → wg → forwarding → NAT → internet); yang tidak terbukti hanyalah
"IP keluar berbeda".

## Gejala → sebab → tambalan

| Gejala | Sebab | Tambalan |
|---|---|---|
| `Line unrecognized: 'Address=…'` / `Configuration parsing error` | conf gaya wg-quick dipakai `wg setconf` | saring ke kunci setconf murni sebelum `wg setconf` |
| `Object "sysctl" is unknown` | `ip -n NS sysctl` tidak ada | `ip netns exec NS sysctl` |
| Semua trafik mati walau handshake OK; `ping` → `connect: Invalid argument`; wg hanya keepalive | rute `blackhole 0.0.0.0/1` menang longest-prefix atas `default` | buang blackhole; sisakan satu default via wg |
| `http=000` padahal tunnel handshake | resolver kosong di namespace | buat `/etc/netns/<ns>/resolv.conf` |
| Service gagal start: `Cannot assign requested address` | microsocks di host, bind IP milik namespace | `ip netns exec <ns> microsocks -i <ip-ns> -p 1080` |
| "namespace DOWN" padahal hidup | `ip netns list` menulis `usegress (id: 0)` | `awk '{print $1}'` sebelum `grep -qx` |
| `eval: syntax error near 'Oracle'` + PASS jadi FAIL | JSON multi-baris di-inject ke `eval` | ambil nilai skalar dulu (`ipx/cc/org`) |
| Setelah `ip link set wg-us down` → up, tak pulih | rute ikut tercabut saat link down | restart service (watchdog) |
| Rotate gagal berulang | pool satu endpoint (satu VPS) | perlu VPS US kedua; lewati rotate dengan pesan |
| Unit macet `activating` walau service tampak jalan | proses panjang (proxy) ditaruh di `ExecStartPost` | proxy jadi unit SENDIRI, `BindsTo=` tunnel |
| `install: '…' and '…' are the same file` lalu skrip berhenti separuh jalan | installer dijalankan dari dalam direktori target | lewati salinan bila `readlink -f $SRC == readlink -f $TARGET` |
| CLI `command not found` walau README memakainya | bin tidak ada di PATH | `ln -sfn <bin> /usr/local/bin/<nama>` (ikut langkah install) |
| Selftest ikut mematikan tunnel hidup | `pkill openvpn` / pola teks | jalankan uji di latar + PID file, matikan PID itu saja |

## Bentuk unit yang benar

- **Satu unit = satu proses panjang.** Tunnel (`ExecStartPre=lib/prep.sh` bikin namespace,
  `ExecStart=… openvpn/wg` atau `ip netns exec <ns> microsocks`) dan proxy dipisah; proxy punya
  `BindsTo=`/`After=` tunnel supaya ikut mati kalau tunnel mati.
- `ExecStopPost=lib/prep.sh --teardown` supaya namespace + veth + aturan NAT tidak tertinggal.
- Jangan pakai `ip link set <wg> down` sebagai cara "menguji": saat link down, rute perangkat ikut
  tercabut; pakai namespace percobaan (skrip uji) untuk eksperimen yang merusak.

## Skema proxy

- curl/python: `socks5h://10.200.0.2:1080` — DNS di dalam tunnel.
- browser/Chromium: `socks5://10.200.0.2:1080` — Chromium melakukan resolusi DNS di proxy.
- microsocks hanya listen di veth internal; kalau perlu auth, isi `/etc/us-egress/proxy.env`
  (`PROXY_USER`/`PROXY_PASS`, unit otomatis memakai `-u/-P`). Jangan pernah expose port 1080.

## Baterai verifikasi

```bash
bash scripts/uji-failclosed.sh          # namespace terbuang + peer mati → trafik WAJIB gagal
egress-ctl doctor                       # cek profil aktif
egress-ctl test https://example.com     # http + 120 byte pertama
curl -s -x socks5h://10.200.0.2:1080 https://ipinfo.io/json   # ip/country/org jalur nyata
egress-browser ip                       # bukti jalur browser (bukan cuma curl, bukan cuma 200)
```

Fail-closed hidup-hidup: matikan `wg-us` (namespace tetap jalan) → curl lewat proxy harus `000` dan
`ipinfo.io/ip` lewat proxy kosong, sementara IP asli VPS masih terlihat saat diakses langsung.

## Batas & teardown

- Rotasi nyata butuh **≥2 VPS US**; satu server = satu IP publik untuk semua peer.
- Server tunnel di VPS agent hanya cocok untuk *uji*: exit IP = ASN datacenter VPS itu sendiri.
- Jalur `res` = SOCKS/HTTP residensial pihak ketiga; proxy gratis biasanya mati dalam hitungan jam, jadi
  verifikasi exit IP sebelum menyalahkan target. Isi: `PROXY=socks5://host:port` di
  `/etc/us-egress/residential.env` (0600).
- Matikan server uji di VPS agent: `systemctl disable --now wg-quick@wg0 && wg-quick down wg0`.
- Matikan tunnel: `egress-ctl use off` (profil), `systemctl stop us-egress` (proxy + namespace).
