---
name: vnc-remote-screen
description: 'Use when a headless VPS needs browser noVNC screen.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [vnc, novnc, x11vnc, tailscale, xtigervnc, headless]
triggers:
  - "noVNC empty reply atau layar kosong"
  - "butuh akses layar VPS lewat browser tanpa port publik"
  - "tailscale serve menunjuk backend mati"
dependencies:
  - xvfb, x11vnc, websockify, novnc, xterm
  - tailscale (opsional, serve --tailnet-only)
  - scripts/vnc_stack.sh, scripts/vnc_jaga.sh, scripts/uji_novnc.py
metadata:
  hermes:
    category: devops
---

# Layar VPS yang bisa dibuka dari browser (noVNC)

Memberi GUI/terminal jarak jauh ke VPS tanpa desktop manager dan tanpa membuka port ke internet:
rantai `Xvfb → x11vnc → websockify → noVNC`, dipublikasikan lewat Tailscale (`serve`, tailnet-only secara default)
atau SSH tunnel. Dipakai untuk "cek isi VPS", menjalankan sesi agen di layar, atau mendampingi orang lain.

## When to Use
- Seseorang melaporkan halaman VNC/noVNC "empty reply", "connection unexpectedly closed", atau layar kosong.
- Butuh memberi akses layar ke agen/VM lain atau ke operator di perangkat lain, tanpa membuka port publik.
- Port proxy sudah dikonfigurasi (mis. `8443 → 127.0.0.1:6080`) tetapi tidak ada yang menjawab.

Bukan untuk: SSH biasa ke VPS (`devops/vps-onboarding`), akses tailnet tanpa layar (`devops/tailnet-remote-access`), atau desktop penuh dengan window manager — rantai ini hanya Xvfb + satu jendela.

## Langkah kerja
1. **Periksa apa yang sebenarnya listen, bukan apa yang dikonfigurasi.** `ss -tlnp | grep -E ':6080|:5900'`
   dan `tailscale serve status`. Konfigurasi `serve` yang menunjuk backend mati adalah penyebab paling umum:
   Tailscale menerima TCP (terasa "connected") lalu menutup koneksi tanpa data karena upstreamnya kosong.
2. Pastikan paket ada: `dpkg -l novnc websockify x11vnc xvfb` (semua empat). `xterm` berguna agar layar tidak hitam.
3. Nyalakan rantai lewat satu skrip idempoten (`scripts/vnc_stack.sh`): Xvfb `:99` 1440x900 → x11vnc
   `127.0.0.1:5900` (`-localhost`, tanpa sandi bila akses sudah dibatasi tailnet) → websockify
   `127.0.0.1:6080` dengan `--web=/usr/share/novnc`. Tambahkan xterm sekali agar ada isi layar.
4. Jalankan penjaga berkala (`scripts/vnc_jaga.sh`, tiap 60 detik) — di mesin yang memblokir `pm2`, pakai
   `setsid`/background terminal, bukan PM2.
5. Buktikan di tiga lapis: HTTP noVNC (`/vnc.html` → 200), handshake VNC nyata (klien websocket mengirim
   `RFB 003.008\n` dan server membalas banner yang sama), lalu halaman di browser sungguhan dengan
   `?autoconnect=true&resize=scale` (status harus `Connected (encrypted) to <host>:<display>`).
6. Uji pemulihan: matikan `websockify`, tunggu >1 siklus penjaga, pastikan listener kembali dan URL proxy 200.
7. Laporkan URL **dengan parameter autoconnect**, bukan `/vnc.html` polos — tanpa itu pengguna melihat
   tombol Connect dan mengira sudah rusak.

## Perintah

```bash
ss -tlnp | grep -E ':6080|:5900'
tailscale serve status
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:6080/vnc.html
bash scripts/vnc_stack.sh
```

## Pitfalls
- **"Empty reply" = backend proxy mati, bukan Tailscale/ACL.** Jangan mengutak-atik tailnet sebelum menghitung
  listener di port tujuan; `tailscale serve status` memperlihatkan target (`→ 127.0.0.1:6080`) dan itulah yang dicek.
- **Tailscale userspace (tanpa TUN) tidak punya rute ke MagicDNS dari host itu sendiri.** `curl https://<node>.ts.net:8443/...`
  dari VPS bisa `http=000` walau layanan sehat; uji lewat SOCKS milik tailscaled
  (`curl --socks5-hostname 127.0.0.1:1055 https://…`). Ini juga sebabnya uji "dari dalam" dan "dari perangkat tailnet"
  memberi hasil berbeda — sebut jalur mana yang dipakai saat melapor.
- **MagicDNS bisa menjawab AAAA publik** (`2607:…`) sehingga koneksi langsung gagal; jangan simpulkan sertifikat salah.
- **`GET /websockify` tanpa Upgrade menjawab 404/405** — itu normal. Bukti websocket harus lewat klien WS sungguhan,
  bukan curl biasa.
- **noVNC tanpa `autoconnect` tidak menyambung sendiri.** Selalu sertakan `?autoconnect=true&resize=scale`
  (parameter `autoconnect` dan `resize` ada di docs EMBEDDING noVNC), dan sebutkan tombol **Connect** untuk URL polos.
- **Penjaga wajib memakai pola proses yang spesifik** (`Xvfb :99`, `x11vnc -display :99`, `websockify`, `xterm -display :99`),
  bukan `pkill`/`grep` longgar. Dan **jangan pernah menjalankan kill-berbasis-pola di perintah yang cmdline-nya sendiri memuat
  pola itu**: shell induknya ikut terbunuh (gejala: perintah keluar `-9` tanpa keluaran). Urutan aman: panggilan pertama
  cetak PID yang cocok dari pemindaian `/proc`, panggilan kedua `kill <PID>` dengan angka eksplisit.
- **Sandi VNC vs batas tailnet.** `serve` (tanpa `funnel`) berarti hanya perangkat yang sudah disetujui pemilik tailnet
  yang bisa membuka; tetap katakan itu eksplisit saat melapor, dan tawarkan `-rfbauth` bila ingin lapis kedua.
- **Layar hitam bukan bukti rusak.** Xvfb kosong tampak "black canvas"; ukur isi kanvas (jumlah piksel non-hitam)
  atau jalankan satu jendela (xterm) sebelum menyimpulkan gagal.
- **Jangan jadikan clipboard VNC kanal penyerahan rahasia.** Menaruh private key di clipboard X (agar bisa di-paste dari
  panel Clipboard noVNC) berarti rahasia itu menempel di sesi dan bisa terambil perangkat lain di tailnet. Untuk memberi
  orang/agen lain akses, minta **public key** mereka lalu daftarkan — tidak ada materi privat yang berpindah. Kalau
  clipboard terlanjur dipakai untuk itu, kosongkan sesudahnya dan tutup jendela yang menampilkan isinya.
- **Clipboard X tidak otomatis sampai ke browser.** Butuh `xclip` (set/isi) dan `autocutsel` agar isi clipboard X
  tercermin di panel Clipboard noVNC; tanpa keduanya panel tampak kosong walau X sudah diisi.
- **`--tailnet-only` bukan flag `serve` di CLI 1.52+.** Docs hanya mendaftar `--http`, `--https`, `--tcp`, `--tls-terminated-tcp`, `--bg`, `--set-path`, `--service`; `serve` memang tailnet-only dan `funnel` yang mempublikasikan ke internet. Menulis `--tailnet-only` berisiko error; cukup `tailscale serve --bg <port>` dan sebutkan bahwa tanpa `funnel` akses terbatas tailnet.
- **x11vnc tidak lagi dirawat** (repo LibVNC/x11vnc memberi peringatan "currently unmaintained"). Untuk pemasangan baru tetap boleh dipakai, tapi catat status ini dan siapkan jalur `tigervnc`/`Xvnc` bila kebutuhan keamanan menuntut.

## Guardrail
- Jangan membuka port 5900/6080 ke internet; publikasi hanya lewat `tailscale serve` (bukan `funnel`) atau SSH tunnel.
- Jangan memakai `pkill`/`pkill -f` di dalam perintah yang memuat pola yang sama, dan jangan `kill -9` PID tanpa mencetaknya dulu.
- Jangan menaruh kredensial di clipboard X atau di dalam skrip yang dibagikan.
- Setiap laporan akses menyebut: tailnet-only atau tidak, apakah ada sandi VNC, dan jalur uji (dari dalam/lewat SOCKS/dari perangkat).

## Verifikasi
- `ss -tln | grep -c ':6080'` → 1 · `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:6080/vnc.html` → 200.
- Klien WS: banner `RFB 003.008` diterima balik (skrip `scripts/uji_novnc.py` mencetak `Connected (encrypted) to …`).
- Uji mati-hidup: matikan websockify → listener 0 → penjaga memulihkan → listener 1 dan URL proxy 200.
- Jalankan `scripts/uji_novnc.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai
- [ ] `ss` menunjukkan 6080 dan 5900 listen di 127.0.0.1.
- [ ] `/vnc.html` 200, dan klien WS menerima banner `RFB 003.008`.
- [ ] URL yang dikirim memuat `?autoconnect=true&resize=scale`.
- [ ] Uji mati-hidup penjaga terbukti (listener kembali ≤ 60 s).
- [ ] Sumber akses dinyatakan: tailnet-only atau tunnel, ada/tidak sandi VNC.

## Sumber
- https://tailscale.com/docs/reference/tailscale-cli/serve — `tailscale serve`, perubahan CLI di 1.52; flag `--http/--https/--tcp`, `serve` default tailnet-only.
- https://novnc.com/noVNC/docs/EMBEDDING.html — `vnc.html`, parameter `autoconnect`, `reconnect`, `resize`, query vs fragment.
- https://github.com/LibVNC/x11vnc — peringatan proyek tidak dirawat, opsi `-localhost`, `-rfbauth`.
- https://freecodecamp.org/news/run-python-gui-in-github-codespaces — contoh rantai Xvfb + x11vnc + noVNC (pola umum).

## Files
- `scripts/vnc_stack.sh` — menyalakan/menjaga Xvfb + x11vnc + websockify + xterm (idempoten).
- `scripts/vnc_jaga.sh` — loop 60 detik yang memanggil `vnc_stack.sh`.
- `scripts/uji_novnc.py` — buka noVNC lewat browser (proxy SOCKS opsional), cetak status + simpan tangkapan layar.
