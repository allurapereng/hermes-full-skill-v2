---
name: captcha-blokir-bypass
description: 'Use when a captcha or 403 blocks the target page.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [tools, browser, cloudflare, captcha, scraping]
triggers:
  - captcha
  - "Just a moment"
  - 403 blocked
  - turnstile
dependencies:
  - python3
  - camoufox
  - xvfb
metadata:
  hermes:
    category: tools
---

# Tembus blokir: captcha, Cloudflare, 403, geo-block

Aturan dasar: **halalkan cara, jangan halalkan hasil**. Setiap tangga yang dicoba harus
punya bukti (status + byte + isi), dan yang dilaporkan hanya tangga yang benar-benar tembus.
Blokir Cloudflare yang dikonfigurasi pemilik situs tidak "dibobol" — yang bisa dilakukan
adalah memenuhi challenge dengan browser yang wajar atau memakai jalur yang diizinkan.

## When to use

- Halaman selalu memunculkan captcha / "Just a moment" / "Performing security verification".
- Balasan 403, 429, 451, 503, "Attention Required", atau bot-wall lain.
- Situs menolak IP datacenter, negara tertentu, atau UA non-browser.
- Login/pendaftaran berhenti di Turnstile/reCAPTCHA/hCaptcha dan butuh browser sungguhan.

Bukan untuk: menyerang/men-DoS situs, melewati autentikasi atau paywall berbayar,
mengakses data yang tidak diizinkan, atau membuat akun massal (pakai `browser-signup`
hanya bila diizinkan pemilik layanan).

## Langkah kerja

Jalankan berurutan, BERHENTI di rung pertama yang tembus. `scripts/tembus.py <url>`
melakukan ini otomatis dan mencatat verdict per tangga:

1. **langsung** — UA browser + `Accept-Language`; banyak blokir hanya soal header.
2. **jina** — `https://r.jina.ai/<url>` (pembaca pihak ketiga, teks bersih).
3. **wayback** — arsip terakhir lewat memento; bagus untuk halaman statis.
4. **worker** — relay Cloudflare Worker sendiri (`/root/egress/relay.json`).
5. **proxy** — SOCKS5 dari pool (`/root/ladang/proxy/socks-us-siap.txt`), rotasi 5 kandidat.
6. **browser** — Camoufox headless + humanize (menembus Turnstile/reCAPTCHA yang gagal di Chrome headless).
7. **tor** — SOCKS 9052/9050 untuk geo-block ringan.

Rung lanjutan bila 1–7 habis: profil Camoufox **headful** di Xvfb
(`xvfb-run -a -s "-screen 0 1280x800x24"`), egress residensial
(`/opt/us-egress/bin/egress-ctl use res|hma|pool`), login manual sekali lalu simpan cookie
(profil persisten), atau API internal situs (XHR/JSON lebih jarang diblokir daripada HTML).

```bash
python3 scripts/tembus.py "https://contoh-situs.example/halaman" --json
# verdict per tangga: {"langsung": {"status": 403}, "jina": {"status": 200, "bytes": 48213}}
# verifikasi isi, bukan hanya status
curl -s "$URL" | head -c 300   # harus konten nyata, bukan halaman challenge
```

## Edge case

- **Cloudflare challenge (Turnstile/managed)**: Camoufox WAJIB headless+humanize dan tunggu
  judul berubah (skrip 6×2 dtk); Chrome headless biasa gagal.
- **Cloudflare error 1006 / hard ban ASN**: worker CF atau egress residensial; browser dari IP
  ini tidak akan menembus.
- **Imunify360** (403 "IPs used for automation should be whitelisted", "One moment, please"):
  Camoufox untuk baca, FTP untuk tulis; minta whitelist IP sebagai jalur permanen.
- **Geo-block (Binance 451, Meta 403)**: egress US (`egress-ctl use us|hma|res`), Tor untuk
  verifikasi; pendaftaran pakai proxy residensial.
- **Rate limit 429**: backoff 60–90 dtk, satu koneksi, UA jujur; jangan tambah IP sebelum backoff dicoba.
- **Login wall**: pakai sesi/cookie yang sudah ada (profil Camoufox), bukan login ulang.
- **Bot-wall JS (PerimeterX/DataDome)**: headful + gerak mouse (humanize), turunkan rate, jangan paralel.
- **Soft-404 / halaman challenge berstatus 200**: selalu cek penanda ("Just a moment",
  "Enable JavaScript", ukuran < 5 KB) sebelum menyebut berhasil.
- **Proxy gratis mati dalam jam; worker temporary kedaluwarsa 60 menit**: catat tanggal & ulang uji.

## Guardrail

- Hormati robots.txt dan rate; "halalkan cara" bukan berarti membanjiri.
- Tembus ≠ boleh menulis: baca dulu, verifikasi hasil, baru aksi; tulis hanya bila diizinkan.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan pernah menganggap 200 = sukses tanpa memeriksa isi.
- Jangan menyimpan kredensial ke dalam skrip tangga atau log; cookie sesi tetap 0600.

## Kriteria selesai

- [ ] `scripts/tembus.py` pada satu contoh ber-exit 0 dan mencatat tangga yang menembus.
- [ ] Isi respons diverifikasi nyata (bukan halaman challenge), bukan hanya status 200.
- [ ] Satu kasus negatif diuji (URL yang memang diblokir) dan tetap gagal — gerbang tidak longgar.
- [ ] Tangga yang berhasil dicatat per situs beserta waktu pengujian.

## Sumber

- https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/resolve-challenge
- https://developers.cloudflare.com/cloudflare-challenges/concepts/how-challenges-work
- https://github.com/CircuitSavage/camoufox-turnstile
- https://nslsolver.com/blog/curl-cffi-cloudflare-403

Referensi lokal: `references/kasus.md`, `scripts/tembus.py`.
