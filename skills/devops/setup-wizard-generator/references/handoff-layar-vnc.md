# Handoff layar: langkah manusia yang VISUAL (captcha / QR / consent)

Dipakai saat satu langkah tidak bisa diselesaikan agen — tantangan captcha gambar,
pairing QR, layar consent — tapi semua langkah LAIN di sekitarnya bisa. Tujuannya:
manusia hanya mengklik satu hal, sisanya sudah terisi.

Batas: agen **tidak menembus captcha** dan tidak mengulang kirim form. Kalau percobaan
otomatis selalu berakhir dengan tantangan gambar, itu tandanya handoff layar, bukan retry.

## Komponen

| Bagian | Perintah inti | Catatan |
|---|---|---|
| Layar virtual | `Xvfb :78 -screen 0 1366x950x24 -nolisten tcp` | hidupkan sekali, tahan lama |
| VNC server | `x11vnc -display :78 -rfbport 5900 -forever -shared -noxdamage -nopw -localhost` | **`-localhost`**: hanya loopback |
| noVNC/websockify | `websockify --web /usr/share/novnc 127.0.0.1:6080 127.0.0.1:5900` | `http://127.0.0.1:6080/vnc.html` |
| Publikasi ke satu penonton | `tailscale serve --bg --https=8443 http://127.0.0.1:6080` | URL hanya ada di tailnet user |

Paket: `apt-get install -y x11vnc novnc websockify scrot`. Kalau deployment ini punya
skrip `lib/vnc.sh` (pola: `start|stop|status` + PID file di `/run/<app>/`), pakai itu
ketimbang mengetik perintah mentah.

## Cara menjalankan daemon

- Guard sesi agen sering **memblokir `setsid`/`nohup`/`&`** di perintah foreground. Jalankan
daemon lewat jalur background resmi (proses terkelola), atau letakkan `nohup … &` **di dalam
skrip** yang dijalankan (`bash lib/vnc.sh start`).
- Satu proses = satu PID file. Matikan lewat `kill $(cat pidfile)`; **jangan** `pkill -f`
(pola teks ikut membunuh shell lain) dan jangan `pkill` nama biner yang mungkin sedang dipakai
tunnel/daemon lain.
- Verifikasi: `ss -lnt | grep -E ':(6080|5900)'` harus menunjukkan `127.0.0.1`, bukan `0.0.0.0`.

## Wisaya pengisi form

Playwright, mode terlihat, profil persisten, tanpa TTY:

```python
ctx = pw.chromium.launch_persistent_context(profil, executable_path=CHROME, headless=False,
        args=["--no-sandbox","--ignore-certificate-errors","--start-maximized"],
        locale="en-US", timezone_id="America/New_York", viewport=None,
        ignore_https_errors=True)
p.goto(URL, wait_until="domcontentloaded")
p.fill("#email", email); p.fill("#password", pw_); p.fill("#confirm", pw_); p.fill("#activationKey", kode)
```

Kredensial dibaca dari berkas 0600 (`/etc/<app>/auth`), **bukan** dari chat/argv. Sediakan
`--tanya` (getpass) hanya untuk pemakaian interaktif — wisaya latar tidak punya TTY.

Setelah prefill, masuk loop pantau dan tulis status JSON tiap putaran:

```json
{"tahap":"menunggu captcha + Continue","url":"…","captcha":true,"tautan_config":[…],"config_terunduh":0,"ts":1797437699}
```

Deteksi hasil: daftar kata SUKSES (`thank you`, `my account`, `subscription`, `download`,
`sign out`) vs GAGAL (`invalid`, `already registered`, `expired`, `password must`). Keluar dari
loop saat salah satu cocok atau saat batas waktu habis; **biarkan jendela terbuka** supaya manusia
bisa menyelesaikan sendiri, dan catat tautan unduhan yang terlihat untuk diambil agen setelahnya.

## Bukti & laporan ke user

```bash
DISPLAY=:78 scrot -o /root/layar.png     # bukti visual keadaan layar
cat /run/<app>/aktivasi.json             # bukti status yang dipantau
```

Kirim screenshot sebagai lampiran dan sebutkan URL handoff + field mana saja yang sudah terisi.
Jangan menulis nilai rahasia di laporan — sebut bentuknya (`email her***@…`, `sandi 20 char`).

## Kalau handoff gagal

| Gejala | Sebab | Aksi |
|---|---|---|
| Halaman noVNC kosong | klien WebSocket tidak dapat kejutan auth | gerbang HTTP perlu cookie, BUKAN header `Authorization` (browser tidak mengirimnya saat WS) |
| `curl` ke URL tailnet dari VPS sendiri = `000` | nama tailnet tidak resolve di dalam VPS | uji dari perangkat user; itu normal |
| Tailnet user tidak aktif | URL tidak bisa dibuka | fallback: bind noVNC ke port publik + sandi VNC yang **user** set sendiri di terminal — jangan pernah mengirim sandi itu lewat chat |
| Wisaya selesai tapi form belum terkirim | exit code bukan bukti | baca status JSON + screenshot; form terisi ≠ form terkirim |

## Setelah selesai

`bash lib/vnc.sh stop` (matikan x11vnc + websockify), dan cabut publikasi tailnet
(`tailscale serve --https=8443 off`) supaya layar tidak tertinggal terbuka.
