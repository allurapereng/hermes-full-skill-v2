---
name: egress
description: 'Use when IP US needed; fail-closed egress tunnel.'
version: 3.1.0
author: Hermes Agent
license: private
category: infra
tags: [egress, wireguard, netns, proxy, fail-closed, us-ip]
triggers: [butuh IP US, 403 geo-block, tunnel gagal-tertutup, rotate IP US]
dependencies: [wireguard, systemd, iproute2]
metadata:
  hermes:
    category: infra
    tags: [egress, wireguard, netns, proxy, fail-closed, us-ip]
    related_skills: [hma, egress, tailnet-remote-access]
---
# Egress US (tunnel namespace + rotator + browser)

## When to Use

Pakai saat request dari VPS kena **403/429/geo-block**, hasil berbeda antar-region, atau butuh
identitas keluar **IP US** yang konsisten (TZ/locale US) — dan terutama saat **tidak boleh bocor**:
kalau tunnel mati, trafik harus GAGAL, bukan diam-diam keluar lewat IP asli VPS.

- Bukan untuk: proxy HTTP komersial tanpa WireGuard (pakai `hma`), atau menembus captcha/gerbang manusia — di situ berhenti dan lapor.

## Sebelum kerja (wajib, 3 perintah)

```bash
sudo /opt/us-egress/bin/egress-ctl status     # profil apa yang aktif?
sudo /opt/us-egress/bin/egress-ctl use us     # off | us | res
sudo /opt/us-egress/bin/egress-ctl doctor     # harus semua PASS sebelum request sungguhan
```

`doctor` memeriksa: namespace hidup · **default route HANYA lewat wg-us** · handshake < 180 s ·
exit IP terjangkau · `country == US` · bukan ASN datacenter · IPv6 mati di namespace.
Kalau FAIL: `rotate` (maks 3×) lalu `doctor` lagi. Kalau tetap gagal, **laporkan apa adanya** —
jangan retry buta dan jangan matikan tunnel demi "biar jalan".

## Memakai proxy

```bash
# shell / curl  (socks5h = DNS ikut di dalam tunnel)
source <(sudo /opt/us-egress/bin/egress-ctl env)
curl -s https://ipinfo.io/json

# python
import sys; sys.path.insert(0, "/opt/us-egress/lib")
from egress import session; s = session()          # proxies + UA + Accept-Language US
s.get("https://ipinfo.io/json").json()

# browser (Playwright + profil persist + rotasi otomatis)
sudo /opt/us-egress/bin/egress-browser ip
sudo /opt/us-egress/bin/egress-browser shot https://site.com /tmp/s.png --full
sudo /opt/us-egress/bin/egress-browser cat  https://site.com
sudo /opt/us-egress/bin/egress-browser run /root/skrip.py --profile kerja1
```

## Tangga eskalasi

| Gejala | Aksi |
|---|---|
| 403 / 429 / captcha | `egress-ctl rotate` lalu ulangi (browser melakukannya otomatis, maks 3×) |
| Captcha MUNCUL LAGI setiap kali walau IP sudah diganti | itu gerbang manusia, bukan gerbang IP — berhenti rotate |
| Halaman kosong, `doctor` FAIL | `egress-ctl restart`, lalu `rotate` |
| IP US datacenter tetap diblokir | `egress-ctl use res` (jalur residential) |
| Unduhan besar (>50 MB) | `egress-ctl use off` dulu — hemat kuota residential |
| Catatan penolakan | `cat /run/us-egress/browser-rotate.json` (sebab + hasil rotate terakhir) |

## Lapisan browser

`lib/browser.py` + `bin/egress-browser`:
- **Profil persisten** per nama di `/var/lib/us-egress/browser/<nama>` (0700) — login/cookie bertahan.
- **UA + locale + timezone** konsisten US (`en-US`, `America/New_York`).
- **Deteksi blokir**: kode 401/403/406/429/503 + teks Cloudflare/DataDome/captcha/rate-limit.
- **Rotasi otomatis** saat terblokir (maks 3 putaran), lalu memuat ulang halaman.
- `profiles` untuk melihat daftar, `rm <nama>` untuk membersihkan.
- Kalau satu langkah butuh **manusia** (captcha gambar, QR/pairing, layar consent): berhenti retry —
  prefili formnya lalu beri pemilik sebuah layar untuk diklik. Resep: skill
  `devops/setup-wizard-generator` → `references/handoff-layar-vnc.md`. Rahasia tetap dari berkas 0600,
  bukan dari chat.

## Berkas penting

`/opt/us-egress/active.conf` (symlink ke pool) · `/etc/us-egress/profile` · `/etc/us-egress/residential.env`
(0600) · `/run/us-egress/` (state) · `/var/lib/us-egress/browser/` (profil) · unit: `us-egress.service`,
`us-egress-watchdog.{service,timer}`.

Kedalaman & baterai uji: `references/fail-closed-namespace-egress.md` (tabel gejala→sebab→tambalan,
bentuk unit systemd yang benar, batas) dan `scripts/uji-failclosed.sh` (namespace percobaan: conf gaya
wg-quick + peer mati → trafik WAJIB gagal, rute host WAJIB tidak berubah).

## Rujukan lanjutan

- `references/aturan.md`
- `references/sumber-keluar-satu-pintu.md`

## Verifikasi

- `sudo /opt/us-egress/bin/egress-ctl doctor` semua PASS: namespace hidup, default route hanya `wg-us`, handshake < 180 s, `country == US`, IPv6 mati.
- `source <(sudo /opt/us-egress/bin/egress-ctl env)` lalu `curl -s https://ipinfo.io/json` → `country` US dan IP ≠ IP VPS.
- Kontrol negatif: matikan peer/`wg-us` lalu ulangi curl → wajib gagal atau timeout; tidak boleh jatuh ke IP asli.
- `scripts/uji-failclosed.sh` exit 0: peer mati membuat trafik gagal dan rute host tidak berubah.
- Ulangi `doctor` 2× berturut-turut; hasilnya harus sama.

## Sumber diperiksa

- `https://procustodibus.com/blog/2023/04/wireguard-netns-for-specific-apps` — pola network namespace per-aplikasi untuk WireGuard (dibuka 2026-12-21).
- `https://rootzero.eu/en/research/vpn-kill-switch-prove-no-ip-leak` — desain fail-closed dan uji kebocoran IP (hasil pencarian 2026-12-21).
