# Kasus lapangan — bukti, angka, dan yang benar

Semua angka berasal dari uji nyata di VPS ini. Yang gagal tetap ditulis supaya tidak diulang.

## 1. Cloudflare challenge biasa (coinbase.com)

```
langsung    403  5.210 B  0,1 dtk   "Just a moment"
jina        200    261 B  (pesan batas kuota, bukan isi)
wayback     200  629.370 B  13,0 dtk  arsip 13 Des 2026 — TEMBUS
browser     200 1.060.484 B  5,9 dtk  Camoufox headless+humanize — TEMBUS
```

Pelajaran: curl langsung selalu 403 dari IP ini; jangan simpulkan "diblokir permanen". Wayback cukup untuk membaca isi statis, browser untuk halaman hidup. Jina sering membalas 261 B berisi pesan limit — periksa isi, jangan hanya status.

## 2. Cloudflare error 1006 (bitkub, seluruh zona)

Hard-ban ASN: challenge pun tidak muncul. Lolos hanya lewat worker Cloudflare (403 "Attention Required" karena WAF) atau egress lain. `tembus.py` akan menandai `BLOK(challenge)`/HTTP403 berulang di semua rung — itu sinyal pindah ke jalur residensial, bukan mengulang browser.

## 3. Imunify360 di hosting sendiri (data-bot.my.id setelah pindah node)

```
curl / MCP  403 "Access denied by Imunify360 bot-protection. IPs used for automation should be whitelisted"
browser     lolos (challenge JS selesai sendiri)
FTP         lolos untuk TULIS (tak lewat PHP/Imunify)
```

Pelajaran: blokir level IP tidak bisa ditembus dengan UA. Jalur benar = browser untuk baca + FTP untuk tulis, dan minta whitelist IP untuk permanen.

## 4. Geo/ASN datacenter (Meta/Muse, Binance 451)

- Muse: 4 percobaan ditolak "You aren't able to create an account…" walau email/DOB/referral diganti; dengan SOCKS5 residensial form signup normal muncul.
- Binance: `fapi.binance.com` 451 langsung, tetapi lewat Tor 9052 tembus 200.

Pelajaran: untuk pendaftaran, proxy residensial; untuk verifikasi cepat, Tor cukup. Firefox/Camoufox tidak mendukung SOCKS5 ber-auth → relay `gost`.

## 5. Bot-wall login (Idle-Empire)

`/login` 403 Cloudflare berbulan-bulan, `/earn` justru 200. Headful, headless, Camoufox, Tor semuanya 403. Jalur yang dipakai akhirnya: wizard cookie — operator login sekali di browsernya, cookie dipakai ulang.

Pelajaran: kalau semua rung gagal pada satu PATH, coba path lain di domain yang sama; kalau tetap gagal, sesi manusia sekali lebih murah daripada 20 percobaan.

## 6. Turnstile di pendaftaran (HackerOne)

5/5 gagal dari VPS dengan Chrome/Camoufox biasa. Yang akhirnya berhasil adalah Camoufox headful di Xvfb + humanize + jeda; kalau tetap ditolak, akun dibuat operator di IP rumah lalu sesi dipakai di VPS.

## Batas yang jujur

- Proxy gratis di `socks-us-siap.txt` bisa mati semua dalam hitungan jam (uji terakhir: 5/5 gagal). Selalu saring ulang sebelum menyalahkan skrip.
- Worker `/root/egress/relay.json` adalah akun temporary 60 menit — DNS bisa mati (`Temporary failure in name resolution`); deploy ulang lewat `npx wrangler@latest deploy --temporary --name <nama>`.
- Tor lambat (1–9 dtk) dan sering diblok CF; pakai untuk verifikasi, bukan kerja bervolume.
- Captcha gambar (reCAPTCHA v2 image) tetap butuh solver/operator; Camoufox hanya menembus yang otomatis (Turnstile, managed challenge, JS challenge).
