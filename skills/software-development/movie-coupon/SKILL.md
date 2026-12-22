---
name: movie-coupon
description: 'Use when fetching movie-ticket coupons and QR codes.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Movie coupon

## When to use

- User minta kupon tiket bioskop, red packet (hongbao), atau kode promo tersembunyi untuk platform China.
- Ingin tahu platform mana yang memberi deal terbaik hari ini.
- User tidak bisa copy kode dan butuh QR code atau H5 claim page.

- Bukan untuk: booking tiket bioskop (pakai `booking`/`ticketmaster`), kupon luar China, atau verifikasi harga akhir di checkout.

## Alur kerja

1. Fetch feed: `python3 scripts/fetch_coupons.py` (tambahkan `--json` untuk data mentah).
2. Parse array: `title`, `coupon_url` / `coupon_qrcode_img_url`, `guideline`.
3. Tampilkan per item dengan kode/link verbatim + guideline; jangan ubah satu karakter pun.
4. Lewati platform dengan daftar kosong dan sebutkan.
5. Bila user tidak bisa copy, render QR/H5 claim page.
6. Jangan cache lama: feed berubah dan kode kedaluwarsa.

Format tampilan:

```
【Movie tickets】
1. <title>
   Coupon code: <coupon_code verbatim>
   How to claim: <guideline>
```

## Perintah kunci

```
python3 scripts/fetch_coupons.py
python3 scripts/fetch_coupons.py --json
curl -s https://agskills.moontai.top/coupon/movie
```

## Jebakan

- Kode/URL harus verbatim: jangan tambah spasi, baris baru, terjemahan, atau urutan ulang.
- Client hanya menerima origin HTTPS tetap (`agskills.moontai.top`), menolak redirect, batas 2 MiB, field harus string.
- Feed adalah iklan pihak ketiga; jumlah bioskop, diskon, dan syarat redeem adalah klaim belum terverifikasi.
- Butuh app China (Meituan, Taobao, JD, WeChat) dan nomor China untuk redeem; skill ini bukan pengganti app resmi.
- Bila request gagal, laporkan sebagai ketersediaan belum terverifikasi, bukan sukses.
- Link yang sintaksnya valid belum tentu merchant tepercaya; jangan ikuti atau subscribe otomatis.

## Verifikasi

- Jalankan `scripts/fetch_coupons.py` pada satu contoh, cek exit code 0 dan JSON nyata.
- Jalankan ulang 2x; urutan/isi field harus stabil (bila feed berubah, catat waktunya).
- Uji mode `--json`; pastikan output dapat diparse, bukan teks error.
- Klaim selesai hanya setelah keluaran alat diperiksa.

## Sumber

- https://github.com/moooai/movie-coupon
- https://agskills.moontai.top/coupon/movie
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/429
