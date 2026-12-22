---
name: browser-signup
description: 'Use when daftar atau akses web kena captcha/blokir.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [tools, browser, cdp, signup, captcha]
triggers:
  - daftarkan saya di
  - buatkan akun
  - browserd.py
  - browse.py snapshot
dependencies:
  - python>=3.10
  - playwright
  - chrome
metadata:
  hermes:
    category: tools
---

# Browser Signup — browser sungguhan lewat CDP, ref-based, tahan blokir

## When to use

- "daftarkan saya di X", "buatkan akun Y", "isi form ini", atau "akses web ini".
- Alur butuh klik, JS, captcha, atau verifikasi email — bukan endpoint statis.
- Halaman menolak `curl`/HTTP client (Cloudflare/Turnstile) dan butuh browser sungguhan.
- Sudah ada API resmi? Jangan pakai skill ini; pakai API.

Bukan untuk: scraping teks halaman statis (pakai `curl`/`scrapling`), otomasi yang cukup dengan
`requests` + token, atau menembus pembayaran/verifikasi identitas (berhenti dan tanya pengguna).

Model tidak pernah menerima HTML mentah. Yang dibaca hanya snapshot elemen berlabel (`e12`) —
~800 token per langkah. Semua aksi lewat ref. Satu proses browser persisten (cookie/login tersimpan),
agent mengirim perintah pendek lewat CDP (~200 ms per aksi).

## Prasyarat (VPS ini)

```bash
PY=/root/hermes3d/venv/bin/python        # venv yang punya playwright
S=/root/.hermes/skills/tools/browser-signup/scripts

$PY $S/browserd.py                        # headless biasa
HERMES_PROXY=1 $PY $S/browserd.py          # lewat proxy utama (baca /root/.secrets/proxy-utama.txt)
HERMES_HEADLESS=0 xvfb-run -a $PY $S/browserd.py   # headful di Xvfb (paling tahan Cloudflare)
```

Browser: Chrome sistem (`channel=chrome`), profil persisten `~/.hermes/browser-profile`, stealth init
script. Port CDP default `9455` (`HERMES_CDP_PORT`), bisa dioverride `HERMES_CDP`.

## Proxy & blokir IP

- Proxy utama disimpan di `/root/.secrets/proxy-utama.txt` (format `host:port:user:pass`, mode 600).
  Terbukti keluar sebagai IP proxy (US, Patriot Broadband) saat diuji lewat `curl --socks5-hostname`.
- `HERMES_PROXY=1` → browserd memakai proxy itu untuk SEMUA lalu lintas.
- Rung lanjutan bila masih diblokir (dari skill `captcha-blokir-bypass`): Camoufox headful,
  rotation SOCKS `socks-us-siap.txt`, egress residensial `/opt/us-egress/bin/egress-ctl use res`.

## Loop wajib (jangan menyimpang)

1. `browse.py open <url>` → `snapshot`
2. Baca snapshot. Tentukan SATU aksi berikutnya saja.
3. `click e12` / `fill e13 "..."` → `snapshot` lagi
4. Ref hanya valid sampai snapshot berikutnya — selalu snapshot setelah aksi.
5. Snapshot mencetak `CHALLENGE terdeteksi …` bila ada Cloudflare/captcha:
   jalankan `browse.py bypass` (klik Turnstile / tunggu) → kalau masih diblokir:
   `browse.py bypass --auto` (restart browserd dengan proxy utama lalu buka ulang URL).
6. Field password + email → ikuti `references/signup-playbook.md`.
7. Verifikasi: `otp --sender <pengirim>` atau klik tautan email.
8. Simpan kredensial: `vault-add --site <domain> --email <email> --password <pass>`.
9. Konfirmasi ke user: status akhir + apa yang perlu mereka ubah.

## Aturan ref

- `e12` frame utama, `f2:e12` iframe ke-2 (tombol OAuth / Turnstile).
- `REQUIRED` wajib diisi, `DISABLED` belum bisa diklik, `CHECKED` jangan diklik lagi.
- Snapshot >120 elemen dipotong: `snapshot --offset 120`.
- Ref basi setelah navigasi → snapshot ulang, jangan ulangi ref lama.

## Pitfalls

- **Port CDP bisa sudah dipakai layanan lain.** `9333` di VPS ini milik SeaweedFS (`weed`), jadi
  Chrome hanya bisa bind IPv6 atau gagal; `connect_over_cdp` lalu membalas `404 page not found`
  (bukan pesan "port terpakai"). Default aman: `9455`. Buktikan dulu
  `curl -s http://127.0.0.1:<port>/json/version` mengembalikan JSON `Browser`.
- **Chromium/Playwright tidak mendukung SOCKS5 ber-auth** (`Browser does not support socks5 proxy
  authentication`). browserd membaca `host:port:user:pass` dari `/root/.secrets/proxy-utama.txt`,
  menyalakan relay `gost` lokal tanpa auth
  (`gost -L=socks5://127.0.0.1:1081 -F=socks5://user:pass@host:port`, sudah terpasang di
  `/root/gost/gost`) bila port 1081 belum hidup, lalu memberitahu Playwright
  `socks5://127.0.0.1:1081`. Uji proxy = buka `https://api.ipify.org` dan baca teksnya harus sama
  dengan IP proxy (89.42.82.181), bukan IP VPS.
- **Form Clerk berlapis dan gampang gagal senyap.** Alur 3 langkah (email → password → OTP)
  menyembunyikan penghalang: checkbox ToS tidak dicentang membuat tombol Continue hanya memunculkan
  galat merah walau password valid, dan step OTP tidak pernah tampil. Baca snapshot setelah tiap
  klik, centang `#agree` sebelum menekan Continue. Instance Clerk dev bisa membalas
  `Development monthly email limit exceeded` sehingga OTP tak terkirim sama sekali — jalur cadangan:
  OAuth Google/GitHub di halaman yang sama (tidak memakai kuota email). Memanggil FAPI
  `/v1/client/sign_ups` langsung butuh cookie `__clerk_db_jwt`; tanpa itu balas
  `Browser unauthenticated`, jadi lebih andal lewat browser.
- **Proxy auth jangan di URL/argv yang tercetak.** Cukup di berkas 0600; log browserd hanya
  melaporkan `proxy=True`.

## Anggaran token

- Snapshot saja; `text --limit 500` kalau ambigu; `shot` hanya bila snapshot tidak menjelaskan.
- Satu aksi per langkah, tanpa narasi panjang.

## Pagar

- Domain di luar `HERMES_ALLOWED_DOMAINS` (bila diisi): lapor, jangan lanjut.
- Paket berbayar / kartu / KTP: berhenti, minta user.
- Password: `genpass` 20 char, jangan pernah pakai ulang password user.
- Jangan tampilkan password di chat kecuali diminta.
- CAPTCHA gambar / SMS OTP / 2FA: `pause --reason "<alasan>"`, beri tahu user persis, lanjut setelah "lanjut".

## Gagal

- Elemen hilang → snapshot ulang (ref lama basi).
- "email sudah terdaftar" → beralih ke login (`vault-get`), jangan buat akun kedua.
- 3 kegagalan berturut pada langkah sama → `pause`, lapor, jangan retry buta.
- Timeout 30 dtk per perintah, lalu lanjut.

## Verifikasi

- `curl -s http://127.0.0.1:9455/json/version` mengembalikan JSON `Browser` sebelum perintah pertama.
- `$PY $S/browse.py open https://example.com` lalu `snapshot` mencetak elemen ber-ref (bukan HTML mentah).
- Kasus salah: `open` ke domain di luar `HERMES_ALLOWED_DOMAINS` harus ditolak dengan pesan, bukan diam.
- Satu alur pendek (buka → snapshot → klik → snapshot) menunjukkan ref berubah setelah aksi.

## Kriteria selesai

- [ ] browserd hidup dan `/json/version` menjawab.
- [ ] Semua aksi lewat ref; tidak ada HTML mentah di konteks.
- [ ] Status akhir dilaporkan ke user; password tidak pernah dicetak.
- [ ] Kredensial (bila diminta simpan) masuk vault, bukan file teks.

## Sumber

- https://playwright.dev/python/docs/api/class-browsertype — `connect_over_cdp`, `connect`.
- https://chromedevtools.github.io/devtools-protocol/tot/Page/ — domain `Page` (navigate, snapshot-related).
- https://github.com/daijro/camoufox/blob/main/python/README.md — Camoufox + Playwright, `geoip=True` untuk konsistensi IP.
- `scripts/browse.py` — implementasi `snapshot`, `click`, `fill`, `bypass`, `genpass`, `vault-add` di VPS ini.

## Referensi

- `references/signup-playbook.md`, `references/captcha-and-antibot.md`, `references/selectors.md`
