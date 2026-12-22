---
name: mikrotik-monitoring-panel
description: 'Use when building a MikroTik RouterOS monitoring panel.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: devops
---

# Panel Monitoring MikroTik

## When to use

- Bangun atau ubah panel monitoring RouterOS (KPI trafik, PPPoE, hotspot, resource).
- Perlu membaca redaman ONT/OLT per pelanggan, atau menguji panel tanpa router.
- Panel perlu dibungkus APK Android / WebClip iPhone.

- Bukan untuk: konfigurasi router satu perintah (queue, firewall, hotspot) — pakai `mikrotik-netops` atau `mikrotik-isp-tuning`.

## Arsitektur yang terbukti

```
/root/mikrotik/
  server.py          ThreadingHTTPServer, port 8101, cookie mkt_sesi (Path=/)
  app/routeros.py    klien API stdlib: enc_len(), login 6.43+ & tantangan MD5
  app/kumpul.py      thread pengumpul + riwayat 100 titik per antarmuka
  app/simpan.py      data/setelan.json (600), admin PBKDF2, sesi 8 jam
  web/index.html     satu berkas HTML+CSS+JS, tanpa CDN
  uji/mock_routeros.py  server API tiruan untuk uji tanpa router
```

Sajikan lewat panel induk dengan proksi `/mikrotik` → `127.0.0.1:8101` (GET dan POST).

## Tampilan live `/mikrotik/` (ediisi modern, sumber + build)

- Yang dilayani di `http://<host>:8080/mikrotik/` sekarang: `/root/solscan/web/panel.py` (rute `/mikrotik`),
  berkasnya `/root/mikrotik/web/{index.html,gaya-baru.css,aset/panel.js}` — `index.html` sudah berisi CSS inline.
- Ubah di `_build/` dulu: `index.template.html` + `gaya.css` + `aset/panel.js`, jalankan
  `python3 /root/mikrotik/web/_build/tools/build.py` (mengganti `<link gaya.css>` jadi `<style>`), lalu salin
  `index.html`, `gaya.css`→`gaya-baru.css`, `aset/panel.js` ke `/root/mikrotik/web/`. Backup ke `_backup/<stamp>/`
  sebelum menimpa; tanpa restart server (berkas statis dibaca langsung).
- **Total RX / TX = laju saat ini dalam Mbps, bukan byte kumulatif.** Operator menolak angka "paket/byte" di baris
  itu: tampilkan `angkaBps(rx_bps) / angkaBps(tx_bps) Mbps` di `#totalTrafik`, dan byte kumulatif tetap ada di baris
  kecil `#totalKum` (`kumulatif …`) supaya tidak ada info hilang. Kolom tabel "Total RX / TX" ikut: Mbps dulu,
  byte kecil di bawahnya.
- **Warna: latar tetap putih, aksen tiap kartu KPI berbeda** — set `--accent/--accent-ink/--accent-soft`
  per `.kpi-card:nth-child(n)` (cyan/ungu/hijau/oranye), garis TX pakai `--tx` ungu putus-putus (bukan abu-abu).
- Verifikasi: Playwright + Chrome (`/root/hermes3d/venv/bin/python`), cek `scrollWidth-clientWidth ≤ 0` di 1440 &
  390, baca `#totalTrafik`/`#totalKum`, screenshot ke `_build/shots/`.

## Jebakan

- **Encoding kata**: panjang + isi, kalimat ditutup byte `0x00`; `len<0x80` satu byte, `<0x4000` dua byte, lebih besar `0xF0` + 4 byte.
- **Login beda versi**: 6.43+ kirim `=name=`/`=password=`; router lama balas `=ret=<challenge>` → balas `=response=00` + `md5(\x00+sandi+challenge)`.
- **Total RX/TX harus Mbps** (laju saat ini), bukan byte kumulatif; byte kumulatif hanya di baris kecil `#totalKum`.
- **Jangan baca redaman dari router klien**: ONT hampir selalu bridge tanpa IP manajemen — baca dari OLT; VPS butuh CCR jump/VPN untuk mencapai 192.168.x.
- **Sumber build**: ubah di `_build/` lalu jalankan `build.py`; salin ke `web/`; tanpa restart server. Backup `_backup/<stamp>/` sebelum menimpa.
- **Proksi induk membuang `Content-Disposition`**: sajikan APK/profil dari rute khusus panel 8080.
- **Uji tampilan**: Playwright/Chrome, cek `scrollWidth-clientWidth ≤ 0` di 1440 dan 390, baca `#totalTrafik`/`#totalKum`.

## Protokol API RouterOS (ringkas)

- Kata dikodekan panjang + isi: `len<0x80` satu byte; `len<0x4000` dua byte
  (`0x80|len>>8`, `len&0xFF`); lebih besar pakai `0xF0` + 4 byte. Kalimat diakhiri
  byte `0x00`.
- Login modern (6.43+): `/login` + `=name=` + `=password=`. RouterOS lama membalas
  `=ret=<challenge>` → kirim ulang `=response=00` + `md5(\x00+sandi+challenge)`.
- Perintah baca: `/interface/print`, `/ppp/active/print`, `/ppp/secret/print`,
  `/ip/hotspot/active/print`, `/system/resource/print`, `/system/identity/print`.
- Jawaban `!re` untuk tiap baris, `!done` penutup, `!trap` = galat.

## Uji tanpa router

`uji/mock_routeros.py` meniru `/login`, resource, interface, PPPoE aktif + secret,
dan hotspot. Isi setelan `127.0.0.1:8799 / admin / admin`, jalankan `uji/uji_auth.py`:
harus 401 tanpa login, 401 sandi salah, 200 setelah login, `/api/setelan` tidak
memuat sandi, logout mengembalikan 401.

## Membaca redaman NYATA per pelanggan (bukan kalkulator)

Angka sebenarnya diukur di **ONT**, dan ONT hampir selalu bridge tanpa IP manajemen — jadi **tidak bisa dibaca
dari router klien**. Yang benar: baca dari **OLT** (satu titik, semua pelanggan), dengan ONT ber-IP atau router
klien ber-SFP sebagai jalur cadangan. Jangan bangun parser sebelum punya: merek/tipe OLT, IP+port manajemen,
kredensial **read-only**, jalur dari VPS ke OLT (CCR sebagai jump / VPN — VPS tidak punya rute ke 192.168.x),
dan peta ONU ↔ pelanggan (termurah: deskripsi ONU = username PPPoE). Uji satu pelanggan dan bandingkan dengan
bacaan manual sebelum menyapu semua. Perintah per vendor, pola wizard `setup_olt.py` (0600), tampilan 5 kelas
yang sama dengan kalkulator, riwayat CSV, dan jebakan: `references/redaman-olt.md`.

## Aplikasi HP (APK Android / iPhone)

Panel ini bisa dibungkus jadi aplikasi tanpa menulis UI native — prosedur lengkap di
skill `mobile-app-packaging`.

- **Android**: WebView wrapper ±17 KB memuat `http://<host>:8080/mikrotik/`;
  `AndroidManifest.xml` wajib `android:usesCleartextTraffic="true"` selama panel
  masih `http://`.
- **iPhone**: sajikan `manifest.json`, `apple-touch-icon.png` (180px), dan
  `icon-192/512.png` lewat rute aset di `server.py`, lalu tambahkan
  `<link rel="manifest">` + meta `apple-mobile-web-app-*` di `<head>`
  `web/index.html`. Opsional: profil `.mobileconfig` WebClip untuk pemasangan
  satu ketukan.
- Proksi induk membuang `Content-Disposition`, jadi unduhan APK/profil disajikan
  dari rute khusus di panel 8080 (baca berkas + header sendiri), bukan lewat
  proksi `/mikrotik/`.

## Detail references
- `references/when-to-use.md` — When to Use
- `references/kalkulator-redaman-ftth-mikrotik-ffth.md` — Kalkulator redaman FTTH (`/mikrotik/ffth`)
- `references/batasi-pengumpulan-ke-satu-antarmuka-mis-han.md` — Batasi pengumpulan ke SATU antarmuka (mis. hanya OLT)
- `references/browsing-berat-periksa-lima-hal-ini-bukan-cp.md` — Browsing berat: periksa lima hal ini, bukan CPU
- `references/detail-references.md` — Detail references

## Rujukan lanjutan

- `references/panel-ringan-responsif-gerbang-tetap.md`
- `references/tab-aktif-mati-tombol-refresh-real-time-pola.md`
- `references/kartu-ping-real-time-mutu-jalur-di-paling-at.md`
- `references/ux-yang-dipakai.md`
- `references/verifikasi-tampilan.md`
- `references/pitfall-pembacaan-saat-audit-selain-socket-t.md`

## Sumber

- https://help.mikrotik.com/docs/spaces/ROS/pages/47579160/API — protokol API biner RouterOS (word encoding, login, `!re`/`!done`/`!trap`).
- https://help.mikrotik.com/docs/ — dokumentasi RouterOS (PPP, hotspot, interface, system resource).
- https://mikrotik.com/download — versi RouterOS dan changelog untuk cek dukungan login 6.43+.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
