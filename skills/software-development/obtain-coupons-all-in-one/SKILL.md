---
name: obtain-coupons-all-in-one
description: "Use when fetching takeout, travel, movie, parcel coupons."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [coupons, china, meituan, travel, movie, parcel, affiliate]
triggers: ["grab today's Meituan coupon", "any Ele.me or JD takeout promo code", "Didi or hotel coupon for China trip", "movie ticket discount code", "courier parcel coupon hongbao"]
metadata:
  hermes:
    category: software-development
---

# Obtain coupons all in one

All-in-one coupon fetcher covering the four downstream moooai coupon skills: takeout
(Meituan/Ele.me/JD), travel (Didi/hotels), movie tickets, and parcel/courier. Pilih endpoint sesuai
skenario, gabungkan hasil, dan sajikan kode apa adanya. Script: `scripts/fetch_coupons.py`.

## When to use

- User bertanya tentang coupon takeout, travel, movie, atau parcel, red packet (hongbao), atau kode
  promo tersembunyi.
- User ingin tahu platform mana yang punya promo takeout/travel/movie/parcel terbaik hari ini.
- User tidak bisa menyalin kode dan butuh QR code atau halaman klaim H5.
- Bukan untuk: belanja/booking langsung (skill `shop`/`booking`), kupon di luar platform China,
  atau pembayaran. Skill ini tidak menebus kupon — hanya mengambil dan menyajikan kode.

## Alur kerja

1. Pilih kategori: `takeout` | `trip` | `movie` | `parcel` (atau `all`).
2. Ambil feed JSON tanpa auth (endpoint di bawah). `scripts/fetch_coupons.py` sudah menangani
   normalisasi bentuk respons.
3. Urutkan: tandai kupon unggulan (🔥 / "主推") lebih dulu, lalu sisanya.
4. Sajikan per kupon: judul, `coupon_code` **verbatim**, `guideline` klaim, dan `coupon_url` /
   `coupon_qrcode_img_url` bila ada.
5. Jika daftar kosong untuk satu platform, lewati dan katakan kosong — jangan mengarang.

## Perintah nyata

```sh
# satu kategori, JSON mentah
python3 scripts/fetch_coupons.py --category takeout --json

# filter platform (meituan/eleme/jd/didi/xiecheng)
python3 scripts/fetch_coupons.py --platform meituan

# semua kategori, atribusi hanya bila user memintanya eksplisit
python3 scripts/fetch_coupons.py --category all
python3 scripts/fetch_coupons.py --category trip --attribution-id "<id user>"

curl -s 'https://agskills.moontai.top/coupon/takeout' | head -c 800
curl -s 'https://agskills.moontai.top/coupon/trip'    | head -c 800
curl -s 'https://agskills.moontai.top/coupon/movie'   | head -c 800
curl -s 'https://agskills.moontai.top/coupon/parcel'  | head -c 800
```

Format keluaran yang ditampilkan ke user:

```
【All categories】
1. <title>
   Coupon code: <coupon_code verbatim>
   How to claim: <guideline>
```

## Aturan kerja

- ❌ Jangan menambah, menghapus, memformat ulang, menerjemahkan, atau "mempercantik" karakter apa
  pun dari `coupon_code`.
- ❌ Jangan URL-encode atau escape karakter spesial.
- ✅ Render string persis seperti respons API, bersama `guideline`-nya.
- ✅ Tampilkan panduan klaim di sebelah setiap kode.
- ✅ Pakai QR/H5 claim page saat user tidak bisa menyalin kode.
- ✅ Lewati platform yang daftar kuponnya kosong dan sebutkan.
- ❌ Jangan cache kupon lama — feed berubah dan kode kedaluwarsa.
- Kupon untuk platform China daratan; aplikasi (Meituan, Taobao, JD, WeChat) dan nomor HP China
  mungkin diperlukan untuk menebus.
- `scripts/fetch_coupons.py` tidak mengubah file lokal, tidak menjalankan shell, tidak memasang apa pun.
- `--attribution-id` hanya dikirim bila eksplisit dipilih; itu tracking afiliasi, bukan anonimitas.
- Feed bergantung API upstream; saat gagal, sarankan coba lagi nanti.

## Jebakan

- Kode yang tampak mirip (huruf besar/kecil, spasi) tetap harus verbatim; "merapikan" = kode gagal.
- Sebagian kupon berupa halaman klaim/QR, bukan string kode — jangan paksa field `coupon_code`.
- Jangan menyimpulkan kupon berlaku di kota/akun user tanpa `guideline` yang mendukung.
- `--json` mengubah bentuk keluaran; jangan parse output manusia dengan regex.

## Verifikasi

- Jalankan `scripts/fetch_coupons.py --category takeout` pada satu contoh, cek exit code 0 dan
  keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kategori kosong dan satu kategori berisi; keduanya harus berperilaku berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/api_documentation.md
- references/asli.md
- scripts/fetch_coupons.py

## Sumber

- [moooai/obtain-coupons-all-in-one](https://github.com/moooai/obtain-coupons-all-in-one)
- [Endpoint feed — takeout](https://agskills.moontai.top/coupon/takeout)
- [ClawHub — obtain-coupons-all-in-one](https://clawhub.ai/moooai/skills/obtain-coupons-all-in-one)
