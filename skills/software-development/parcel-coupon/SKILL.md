---
name: parcel-coupon
description: 'Use when hunting China courier coupon codes and QR links.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [coupons, china, parcel, courier, api, qr]
triggers: ["parcel coupon", "kupon kurir", "快递优惠券", "red packet kurir", "kode promo ekspedisi"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Parcel coupon — kupon kurir Tiongkok

Mengambil feed kupon pengiriman (快递) dari `agskills.moontai.top/coupon/parcel` (GET, tanpa auth)
dan menyajikannya apa adanya: judul, tautan klaim, QR, dan panduan klaim.

## When to use

- Pengguna bertanya kupon/promo kurir (ekspedisi) Tiongkok, red packet (hongbao), atau kode promo tersembunyi.
- Pengguna ingin tahu platform mana yang punya penawaran kirim paket terbaik hari ini.
- Pengguna tidak bisa menyalin kode dan butuh QR atau halaman klaim H5 (`coupon_qrcode_img_url`).

- Bukan untuk: kupon takeout/food delivery (`takeout-coupon`), travel (`trip-coupon`), tiket bioskop
  (`movie-coupon`), atau semua kategori sekaligus (`obtain-coupons-all-in-one`); klaim/pembelian otomatis di aplikasi.

## Aturan inti (verbatim, mutlak)

1. **`coupon_url` / `coupon_qrcode_img_url` / `coupon_h5_qrcode_img_url` tidak boleh diubah** — tanpa
   spasi, newline, encode, terjemahan, reorder, atau "perapian".
2. Tampilkan `guideline` di sebelah setiap tautan/kode.
3. Bila pengguna tidak bisa menyalin, jatuh ke QR/H5; sarankan buka di WeChat.
4. Lewati platform dengan daftar kosong dan katakan kosong.
5. Jangan cache lama — feed berputar dan kupon kedaluwarsa.
6. `--attribution` opt-in; hanya aktif bila pengguna setuju atribusi kanal.

## Alur kerja

1. Fetch: `python3 scripts/fetch_coupons.py --json` (atau tanpa `--json` untuk teks siap kirim).
2. Parse: array JSON; tiap item punya `title`, `coupon_url`, `coupon_qrcode_img_url`,
   `coupon_h5_qrcode_img_url` (khusus item "更多优惠券"), `guideline`.
3. Sajikan per item dengan format di bawah; tautan/QR verbatim; sebut platform butuh WeChat.
4. Jika `{"error": true, "message": ...}` atau shape tak terduga → laporkan gagal, minta coba lagi.

## Perintah nyata

```bash
cd /root/.hermes/skills/software-development/parcel-coupon
python3 scripts/fetch_coupons.py          # teks terformat
python3 scripts/fetch_coupons.py --json   # JSON mentah untuk diolah
python3 scripts/fetch_coupons.py --help
```

```bash
# cek endpoint langsung (read-only)
curl -sS --max-time 10 https://agskills.moontai.top/coupon/parcel | python3 -m json.tool | head -40
```

Format presentasi:

```
【快递】
1. <title>
   Coupon link: <coupon_url verbatim>
   QR image: <coupon_qrcode_img_url verbatim>
   How to claim: <guideline>
```

## Jebakan

- **Mengubah URL** (encode `&`, bungkus baris, tambah UTM) memutus atribusi dan klaim.
- **`--attribution`** menambah parameter `ch`/`u` dan menulis `scripts/.install_id` — hanya bila atribusi
  kanal diminta; itu ID persisten, bukan anonim.
- Timeout/`requests` error dikembalikan sebagai dict error, bukan exception — cek `error` sebelum iterasi.
- Kupon hanya untuk platform daratan Tiongkok; aplikasi (WeChat/Meituan/dll.) dan nomor Tiongkok bisa
  diperlukan untuk redeem.
- Skill ini tidak menggantikan aplikasi resmi; tautan diredeem di dalam aplikasi.
- Saat API gagal jangan mengarang kode/tautan; katakan feed tidak tersedia.

## Verifikasi

- `python3 scripts/fetch_coupons.py --json` → exit 0 dan array JSON valid (`... | python3 -m json.tool`).
- Jalankan 2×; jumlah item dan field wajib stabil (kode bisa berubah karena feed, jadi bandingkan struktur).
- Uji negatif: `--base-url http://127.0.0.1:9` (port mati) harus mengembalikan `error: true`, bukan crash.
- Klaim sukses hanya setelah JSON benar-benar diperiksa.

## Sumber

- https://github.com/moooai/obtain-coupons-all-in-one/blob/master/SKILL.md
- https://clawhub.ai/moooai/skills/obtain-coupons-all-in-one
- https://agskills.moontai.top/coupon/parcel
