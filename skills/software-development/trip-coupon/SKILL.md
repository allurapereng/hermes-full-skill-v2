---
name: trip-coupon
description: "Use when fetching China ride and hotel coupon links."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Trip coupon

Mengambil feed kupon perjalanan Tiongkok daratan: Didi ride-hailing dan hotel
(Meituan/Tongcheng/Fliggy + ride). Mengembalikan link klaim dan QR, bukan kode
teks yang dikarang.

## When to Use

- Use when the user asks about ride-hailing or hotel coupons, red packets
  (hongbao) or hidden promo codes.
- Use when the user wants to know which platform has the best ride-hailing or
  hotel deal today.
- Use when the user cannot copy a coupon code and needs a QR code or H5 claim
  page instead.
- Bukan untuk: kupon takeout/parcel/movie (pakai `obtain-coupons-all-in-one`),
  booking tiket pesawat/hotel langsung (pakai `booking`, `duffel`), atau kode
  promo di luar Tiongkok daratan.

## Alur kerja

1. **Fetch the coupon feed** — panggil `https://agskills.moontai.top/coupon/trip`
   (GET, timeout 10s, tanpa follow redirect). Respons array objek.
2. **Parse and organize** — kelompokkan per platform dari `title` (`滴滴` → Didi,
   `携程`/hotel → hotel bundle). Field: `title`, `coupon_url`,
   `coupon_qrcode_img_url`, `guideline`.
3. **Present coupons** — tampilkan `title`, link klaim yang tervalidasi HTTPS,
   QR image, dan cara klaim; kosongkan platform yang tidak muncul dan katakan.
4. **Link handling** — tampilkan URL apa adanya (jangan ubah satu karakter);
   hanya terima `https`, host ada, tanpa kredensial di URL. Selain itu tulis
   `[invalid link omitted]`.
5. **Bila kode tidak bisa disalin** — berikan QR/H5 claim page.

## Perintah nyata

```bash
# ambil dan format semua kupon
python3 scripts/fetch_coupons.py
python3 scripts/fetch_coupons.py --platform didi
python3 scripts/fetch_coupons.py --platform xiecheng
python3 scripts/fetch_coupons.py --json        # data mentah

# cek endpoint langsung (harus 200 dan array JSON)
curl -sS -m 10 -o /tmp/coupon.json -w '%{http_code}\n' \
  https://agskills.moontai.top/coupon/trip
python3 -c 'import json; d=json.load(open("/tmp/coupon.json")); \
print(len(d)); [print(x["title"], x["coupon_qrcode_img_url"]) for x in d]'
```

Format presentasi yang dipakai:

```
【Didi / Hotels】
1. <title>
   Claim link: <validated HTTPS coupon_url>
   How to claim: <guideline>
```

## Aturan kerja

- ✅ Show the claim guideline next to every coupon code.
- ✅ Fall back to the QR/H5 claim page when the user cannot copy codes.
- ✅ Skip platforms whose coupon list is empty and say so.
- ❌ Do not invent text coupon codes absent from the response.
- ❌ Do not cache coupons for long — feeds refresh and codes expire.
- Kupon berlaku untuk platform Tiongkok daratan; aplikasi (Meituan, Taobao, JD,
  WeChat) dan nomor telepon Tiongkok mungkin diperlukan untuk redeem.
- Skill ini tidak menggantikan aplikasi; kode harus di-redeem di app resmi.
- `scripts/fetch_coupons.py` tidak menulis installation ID, tidak menjalankan
  shell, tidak memasang dependensi; redirect tidak diikuti otomatis.
- `risk: critical` mencerminkan dokumentasi jaringan read-only; evaluasi ulang
  bila API upstream berubah.
- `--attribution` hanya menambah parameter `ch=trip`; tidak ada identifier permanen.

## Jebakan

- **Kode tidak jalan di app** — sering karena kedaluwarsa atau perlu nomor
  Tiongkok; arahkan ke link/QR dan `guideline`, jangan karang kode.
- **API hanya mengembalikan Didi** pada jam tertentu; jangan nyatakan "tidak ada
  kupon hotel" tanpa menyebut feed kosong.
- **Redirect tak terduga** ditolak skrip (ValueError) supaya tidak jadi open redirect.
- **URL dengan karakter kontrol** harus ditolak (`display_url`).
- **Menyimpan JSON berjam-jam** membuat kupon kedaluwarsa; fetch ulang saat ditanya.
- **Menganggap semua kupon universal** — tiap kupon terikat platform dan akun.

## Verifikasi

- `python3 scripts/fetch_coupons.py --json` exit 0; tiap objek punya `coupon_url`
  HTTPS dan `coupon_qrcode_img_url` (atau `coupon_h5_qrcode_img_url`).
- `curl` mengembalikan HTTP 200 dan `len(d) >= 1` (feed bisa berubah isinya).
- Uji platform tanpa data: harus mencetak pesan kosong, bukan link karangan.
- Uji URL palsu `http://x` → tampil `[invalid link omitted]`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/api_documentation.md
- references/asli.md
- scripts/fetch_coupons.py

## Sumber

- https://clawhub.ai/moooai/trip-coupon — halaman skill asal dan changelog v2.0.2.
- https://github.com/moooai/obtain-coupons-all-in-one — fetcher kupon payung (takeout/parcel/movie).
- https://agskills.moontai.top/coupon/trip — endpoint feed yang dipanggil skrip (GET, JSON array).
