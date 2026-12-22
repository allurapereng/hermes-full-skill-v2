---
name: hma
description: 'Use when IP US needed via HMA; fail-closed tunnel.'
version: 3.1.0
author: Hermes Agent
license: private
category: networking
tags: [vpn, openvpn, egress, hide-my-ass, namespace, fail-closed]
triggers: ["butuh IP US lewat akun HMA", "tunnel HMA bocor atau tidak naik", "rotate exit HMA untuk 403/429"]
dependencies: [openvpn, iproute2, openssl, curl, socat]
metadata:
  hermes:
    category: networking
    tags: [vpn, openvpn, egress, hide-my-ass, namespace, fail-closed]
    related_skills: [egress, vps-housekeeping-and-resource-audit]
---
# Egress HMA (OpenVPN di namespace, fail-closed)

## When to Use

Pakai saat provider memblokir IP VPS (403/429/geo-block) dan butuh **IP US milik akun HMA**,
dengan jaminan **tidak bocor**: sebelum tunnel naik, namespace hanya punya rute /32 ke server HMA —
tujuan lain GAGAL, bukan keluar lewat IP VPS.

Bukan untuk: egress residential atau VPN negara lain (pakai `egress` untuk jalur itu); HMA tetap ASN datacenter, dan captcha aktivasi tetap milik manusia.

## Sebelum kerja (wajib)

```bash
sudo hma-ctl status     # profil on|off, tun0, exit IP
sudo hma-ctl use on     # nyalakan (kalau off)
sudo hma-ctl doctor     # semua PASS sebelum request bernilai
```

`doctor` memeriksa: namespace hidup · `tun0` ada di ns · **host TIDAK memakai tun0** (bukan VPN
host-wide) · default route hanya di tun0 · exit IP terjangkau · `country == US` · IPv6 mati.
Gagal? `sudo hma-ctl rotate` (maks 3×), lalu `doctor` lagi.

## Memakai proxy

```bash
source <(sudo hma-ctl env)      # ALL_PROXY=socks5h://10.201.0.2:1080
curl -s https://ipinfo.io/json

# python
import sys; sys.path.insert(0, "/opt/hma/lib")
from egress import session; s = session(); s.get("https://ipinfo.io/json").json()

# playwright (DNS di-resolve proxy: pakai socks5:// bukan socks5h://)
# proxy={"server":"socks5://10.201.0.2:1080"}, locale="en-US", timezone_id="America/New_York"
```

## Tangga eskalasi

| Gejala | Aksi |
|---|---|
| 403 / 429 / captcha | `hma-ctl rotate` lalu ulangi |
| exit tak terjangkau | `hma-ctl restart`, lalu `rotate` |
| log memuat `AUTH_FAILED` | kredensial salah ATAU kode belum di-redeem; **uji endpoint dulu** — endpoint pensiun memberi gejala mirip |
| unduhan > 50 MB | `hma-ctl down` dulu (satu akun = satu slot) |
| semua config US gagal | ambil config lain: `JUMLAH=20 bash /opt/hma/lib/ambil-config.sh` |

## Aturan

1. Satu akun HMA = satu koneksi aktif. Jangan `rotate` bersamaan dengan sesi lain.
2. Jangan retry buta >3×; laporkan keluaran `doctor` apa adanya.
3. TZ/Accept-Language US sudah di-set oleh `env`.
4. `rotate` butuh ≥2 config di `pool/` (default 12 config US).
5. HMA = **ASN datacenter**; kalau target memblokir ASN hosting, pakai jalur residential
   (`egress-ctl use res`) — HMA tidak menyelesaikan kasus itu.

## Sebelum memakai pool: validasi config (wajib)

Config OpenVPN HMA yang beredar di mirror/arsip sering **basi**: lengkap secara berkas, tapi tidak bisa
dipakai. Gerbang sebelum percaya:

1. **Berkas lengkap**: ada `<ca>`, `<cert>`, `<key>` inline + baris `remote`.
2. **Sertifikat**: `openssl x509 -noout -dates` pada blok `<ca>`. SHA1 + OpenSSL 3 ⇒
   `OpenSSL: error:0A00018E: ca md too weak` / `Cannot load inline certificate file` ⇒ butuh
   `--tls-cipher DEFAULT:@SECLEVEL=0` (sudah terpasang di unit + selftest). Not After yang sudah lewat
   ⇒ config itu memang mati.
3. **Remote hidup**: hostname ⇒ cek resolusi lewat DoH Cloudflare (`status=3` NXDOMAIN, `status=2`
   SERVFAIL = zona rusak); IP ⇒ uji **TCP dan UDP** ke `ip:port`. Remote senyap = config mati.
4. Baru setelah lolos ketiganya: `hma-ctl selftest` = satu-satunya bukti objektif akun+config sah.

Jangan menyimpulkan "kode belum di-redeem" sebelum endpoint diuji — endpoint yang dipensiunkan memberi
gejala sama (tidak ada balasan) dengan kredensial salah. Resep lengkap + perintah cek ulang:
`references/validasi-pool-ovpn.md`.

## Aktivasi: captcha tetap milik manusia, sisanya agen

Halaman `#activate` HMA = **daftar + redeem dalam SATU form** (email, password, retype, activation key)
dan digerbang reCAPTCHA; percobaan otomatis dari VPS selalu berakhir dengan tantangan gambar. Jangan
menembusnya dan jangan mengulang kirim form — beri pemilik **sebuah layar** berisi form yang sudah terisi,
dia hanya mengklik captcha + Continue:

```bash
sudo hma-ctl vnc start          # Xvfb :78 + x11vnc + noVNC; diteruskan ke tailnet, bukan publik
sudo hma-ctl aktivasi           # prefill dari /etc/hma/auth + /etc/hma/code, lalu memantau
sudo hma-ctl aktivasi-status    # JSON: tahap, url, captcha, tautan_config, config_terunduh
sudo hma-ctl info               # ringkasan alur ini + URL layar
```

Wisaya menulis `/run/hma/aktivasi.json` tiap 5 detik, jadi agen bisa melaporkan progres tanpa memegang
terminal; kalau sukses dan tautan config langsung terlihat, config diunduh ke `pool/` → lanjut `selftest`.

Aturan:
1. **Rahasia tidak lewat chat.** Prefill dibaca dari `/etc/hma/auth` (0600). Kalau pemilik mau mengganti
   kredensial/password, dia mengetiknya di jendela VNC atau lewat `hma-ctl kredensial` — bukan di chat.
2. Satu wisaya, satu layar, satu klik manusia. Retry otomatis berkali-kali hanya menambah tantangan.
3. Wisaya latar tidak punya TTY ⇒ wajib jalan tanpa prompt (default: baca berkas); `--tanya` hanya
   untuk pemakaian interaktif.
4. Bukti = screenshot layar (`scrot -o` di `DISPLAY=:78`) + status JSON; jangan klaim sukses dari exit code.
5. Uji endpoint dulu sebelum menyalahkan kode aktivasi (bagian validasi pool di atas).

Resep jembatan layar lengkap (dan cara membongkarnya): skill `devops/setup-wizard-generator` →
`references/handoff-layar-vnc.md`.

## Berkas penting

`/opt/hma/pool/*.ovpn` · `active.ovpn` · `/etc/hma/auth` (0600, email+sandi) · `/etc/hma/code` (0600,
kode aktivasi) · `/run/hma/openvpn.log` · unit `hma-tunnel`, `hma-proxy`, `hma-watchdog.timer`.
Terhubung dengan `egress-ctl` (satu pintu): `egress-ctl use hma` · `egress-ctl auto`.

## Jebakan

- `ca md too weak` muncul karena OpenSSL 3 menolak CA bersignature SHA1; solusi yang terbukti `--tls-cipher DEFAULT:@SECLEVEL=0` (sudah di unit), bukan mengganti CA sembarangan. Konfirmasi di utas OpenSSL 1.1.1 vs 3.
- Pola fail-closed yang dipakai (namespaced-openvpn): namespace hanya punya rute ke server VPN, proses di dalamnya dijalankan lewat `ip netns exec`. Tanpa namespace, `route` default bocor ke NIC host.
- Cek exit IP **dari dalam namespace** (`ip netns exec <ns> curl …`), bukan dari shell host — curl di host selalu menunjukkan IP VPS dan membuat "tunnel aktif" terlihat benar.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber diperiksa

- `https://superuser.com/questions/1737052/openssl-error0a00018essl-routinesca-md-too-weak/1826843` — `ca md too weak` pada OpenSSL 3 dan jalan keluar SECLEVEL=0 (dibuka 2026-12-21).
- `https://github.com/slingamn/namespaced-openvpn` — pola namespace + `ip netns exec` untuk isolasi tunnel (dibuka 2026-12-21).
- `https://security.stackexchange.com/questions/261780/what-is-the-impact-of-openvpn-seclevel-0` — dampak menurunkan SECLEVEL (hasil pencarian 2026-12-21).
