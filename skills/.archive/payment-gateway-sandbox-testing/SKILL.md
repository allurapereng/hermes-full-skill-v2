---
name: payment-gateway-sandbox-testing
description: Use when testing a payment gateway in sandbox.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [payments, authorize-net, stripe, sandbox, test-cards, avs, cvv, hosted-checkout]
    related_skills: [stripe-projects, stripe-link-cli, mpp-agent]
---

# Uji integrasi payment gateway (sandbox milik operator)

## When to Use

- Operator minta panel/alat untuk menguji alur pembayaran: form checkout, otorisasi kartu,
  response code, AVS/CVV, atau hosted payment page.
- Operator minta "cek kartu saya hidup atau mati", atau minta link checkout seperti milik merchant lain.
- Butuh memastikan integrasi Authorize.Net / Stripe benar sebelum dipakai dagang.

## Batas keras (baca sebelum menulis kode)

- `references/batas-keras-baca-sebelum-menulis-kode.md`
## Pendaftaran sandbox (dikerjakan manusia, agen menyiapkan)

- `references/pendaftaran-sandbox-dikerjakan-manusia-a.md`
## Dua jebakan Authorize.Net yang bikin hasil uji menyesatkan

- `references/dua-jebakan-authorize-net-yang-bikin-has.md`
## Authorize.Net — jalur yang bekerja (JSON, tanpa SDK)

- `references/authorize-net-jalur-yang-bekerja-json-ta.md`
## Tombol Continue di halaman hosted "diam saja"

Gejala: pembeli mengisi kartu, klik Pay, muncul "Thank you for your payment", lalu tombol
**Continue tidak bereaksi**. Penyebabnya bukan pembayaran gagal — transaksinya justru
berhasil (terlihat `Paid By Visa XXXX0027`, `Authorization Code`, `Transaction ID`). Penyebab
sebenarnya: `hostedPaymentReturnOptions` **tidak punya `url`**, jadi Continue tidak punya
tujuan.

Wajib kirim:
```json
{"showReceipt": true, "url": "https://toko/selesai/<kode>", "urlText": "Kembali ke toko",
 "cancelUrl": "https://toko/batal/<kode>", "cancelUrlText": "Batalkan pembayaran"}
```
Sediakan juga halaman `/selesai/<kode>` dan `/batal/<kode>` supaya pembeli mendarat di
halaman yang jelas. Sudah diuji penuh: Pay → receipt → Continue → `…/edu/selesai/<kode>`
menampilkan "Pembayaran diterima".

## Accept Hosted: token WAJIB lewat POST (bukan ?token=)

`getHostedPaymentPageRequest` mengembalikan token base64, tapi membuka
`https://test.authorize.net/payment/payment?token=…` **selalu** dijawab
**"Missing or invalid token"** — walau token di-URL-encode rapi. Yang benar: kirim
**POST** (form-urlencoded) dengan field `token` ke URL yang sama; server menjawab
halaman "Secure Information" berisi Order Summary + kolom kartu.

Karena itu link permanen harus berupa halaman sendiri yang membuat token segar lalu
auto-submit POST. Implementasi di `/root/edu`: `GET /bayar/<kode>` → token dari
`token_hosted()` (berlaku 15 menit) → HTML berisi `<form method="post" action="…"><input
name="token" …>` + `form.submit()`. Token tidak pernah dibagikan ke luar.

Catatan: `CatalogPayment.aspx?LinkId=` (Simple Checkout) adalah produk berbeda dan
**hanya dibuat di Merchant Interface** (Tools → Simple Checkout); tidak ada API untuk
membuat LinkId. Jangan menyapu LinkId merchant lain.

## Halaman status pembeli harus membaca hasil NYATA

- `references/halaman-status-pembeli-harus-membaca-has.md`
## Pitfalls yang bikin "gagal padahal jalan"

- `references/pitfalls-yang-bikin-gagal-padahal-jalan.md`
## Bentuk panel yang dipakai operator ini

Folder terpisah (`/root/<nama>/`), satu `server.py` tanpa dependency (urllib + http.server),
HTML di `web/index.html`, PM2 satu proses, lalu satu blok proxy di `solscan/web/panel.py`
untuk GET **dan** POST (`/edu/` → `127.0.0.1:8110`). Isi panel:

- Kartu kredensial (API Login ID, Transaction Key, LinkId opsional, pilihan sandbox/produksi;
  default sandbox) + status "belum ada kredensial" yang jelas.
- Form kartu + nominal (default $2) + generator data penagihan US acak (nama/alamat/kota/state/ZIP/
  telepon/email) supaya AVS bisa diuji tanpa mengarang satu per satu.
- Tombol isi kartu uji, tombol uji otorisasi, tombol buat link checkout sendiri.
- Kotak hasil: kode respons + arti, AVS + arti, CVV + arti, auth code, trans id.
- Riwayat uji (kartu •••• 4 digit).

## Verifikasi sebelum bilang "sudah jadi"

1. `POST /api/uji` tanpa kredensial → 400 dengan pesan yang menyuruh isi kredensial.
2. Simpan kredensial dummy → `POST /api/uji` → harus dapat `E00003/E00007` yang sudah diterjemahkan
   (bukan stack trace, bukan body kosong).
3. `POST /api/hosted` dengan kredensial dummy → galat yang sama → jalur hosted tersambung.
4. Hapus kredensial dummy setelah uji supaya operator mulai dari keadaan bersih.
5. Uji UI di browser: tombol isi-acak dan isi-kartu-uji benar-benar mengisi field.
