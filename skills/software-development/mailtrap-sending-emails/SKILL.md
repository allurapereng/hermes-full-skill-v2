---
name: mailtrap-sending-emails
description: 'Use when sending live email via Mailtrap API or SMTP.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [mailtrap, email, transactional, bulk, smtp, api, delivery]
triggers:
  - "integrasikan Mailtrap untuk kirim email live (bukan sandbox)"
  - "pilih transactional vs bulk dan Email API vs SMTP"
  - "kirim satu email atau batch hingga 500 pesan lewat HTTP"
  - "debug 401/429 atau email tidak terkirim di Mailtrap"
dependencies:
  - token Mailtrap di env MAILTRAP_API_TOKEN
  - domain pengirim terverifikasi (SPF/DKIM)
metadata:
  hermes:
    category: software-development
---

# Mailtrap sending emails

Mengirim email live lewat Mailtrap: Email API (REST) atau SMTP, pada stream
Transactional atau Bulk, single atau batch. Sandbox (capture tanpa kirim) ada di skill terpisah.

## When to Use

- Mengintegrasikan, mengonfigurasi, atau men-debug pengiriman email live Mailtrap.
- Memilih antara Email API, SDK resmi, SMTP, atau Campaigns.
- Mengirim satu pesan atau batch (hingga 500 pesan per request).
- Menangani error 401/422/429 dan memastikan email benar-benar terkirim.

- Bukan untuk: sandbox/capture email tanpa delivery (`mailtrap-testing-with-sandbox`), setup webhooks atau Campaigns UI, atau audit deliverability mendalam (SPF/DKIM/DMARC) — skill ini fokus jalur kirim.

## Pilihan jalur

Urutan preferensi: plugin/integrasi platform → SDK resmi → HTTP Email API → SMTP hanya bila terpaksa.

| Kebutuhan | Endpoint |
|---|---|
| Transactional, satu pesan | `POST https://send.api.mailtrap.io/api/send` |
| Transactional, banyak | `POST https://send.api.mailtrap.io/api/batch` |
| Bulk (promosi), satu | `POST https://bulk.api.mailtrap.io/api/send` |
| Bulk (promosi), banyak | `POST https://bulk.api.mailtrap.io/api/batch` |

SMTP: host `live.smtp.mailtrap.io` (transactional) / `bulk.smtp.mailtrap.io` (bulk),
port 587 (juga 25, 2525, 465 SSL), username `api`, password = token API.

Token yang sama berlaku untuk kedua host selama scope-nya mencakup stream tersebut.
Header: `Authorization: Bearer $MAILTRAP_API_TOKEN` (atau `Api-Token`).

Batas: **150 request per 10 detik per token**; batch maksimal **500 pesan** per request.
Paket Free punya batas harian (contoh historis: 150 email/hari) — cek angka terkini di akun.

## Alur

1. Pastikan domain pengirim sudah terverifikasi dan alamat `from` memakai domain itu.
2. Tentukan stream: transactional untuk email yang dipicu user; bulk untuk promosi/newsletter.
3. Pilih SDK bila ada; kalau tidak, HTTP API dengan JSON.
4. Untuk daftar banyak penerima: buat satu item batch per penerima (jangan menaruh semua di `to`).
5. Kirim, simpan `message_ids` dari respons, dan periksa status sebelum retry.
6. Uji 429 dengan backoff eksponensial; jangan mengulang POST yang statusnya tidak pasti tanpa cek delivery.

## Perintah nyata

```bash
# transactional, satu pesan
curl -s -X POST https://send.api.mailtrap.io/api/send \
  -H "Authorization: Bearer $MAILTRAP_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from": {"email": "hello@yourdomain.com", "name": "Your App"},
    "to": [{"email": "user@example.com"}],
    "subject": "Hello",
    "text": "Plain text body"
  }'

# bulk, html
curl -s -X POST https://bulk.api.mailtrap.io/api/send \
  -H "Authorization: Bearer $MAILTRAP_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from": {"email": "news@yourdomain.com", "name": "Your App"},
    "to": [{"email": "user@example.com"}],
    "subject": "Promotional",
    "html": "<p>HTML body</p>"
  }'

# batch: satu item per penerima (maks 500)
curl -s -X POST https://send.api.mailtrap.io/api/batch \
  -H "Authorization: Bearer $MAILTRAP_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"messages":[
    {"from":{"email":"a@yourdomain.com"},"to":[{"email":"b@example.com"}],"subject":"One","text":"..."},
    {"from":{"email":"a@yourdomain.com"},"to":[{"email":"c@example.com"}],"subject":"Two","text":"..."}
  ]}'

# cek status HTTP saja
curl -s -o /dev/null -w "%{http_code}\n" -X POST https://send.api.mailtrap.io/api/send \
  -H "Authorization: Bearer $MAILTRAP_API_TOKEN" -H "Content-Type: application/json" -d '{}'
```

## Jebakan

- **Promosi lewat stream transactional.** Mailtrap mewajibkan Bulk untuk email marketing;
  mengirim promo lewat transactional bisa ditolak/di-throttle.
- **Semua penerima di satu `to`.** Itu memperlihatkan alamat satu sama lain dan bukan batch;
  buat satu item per penerima.
- **Retry setelah timeout.** POST yang tidak pasti bisa sudah terkirim; cek Email Logs/status
  sebelum mengirim ulang untuk menghindari duplikat.
- **Token di argumen/log.** Simpan di env atau secret manager; jangan `curl -v` dengan header
  atau echo token ke log.
- **401 karena token salah stream.** Token dengan scope terbatas bisa bekerja di send tetapi
  ditolak di bulk (atau sebaliknya); cek scope.
- **Domain belum terverifikasi.** `from` di luar domain terverifikasi ditolak atau masuk spam;
  verifikasi SPF/DKIM dulu.
- **`text` dan `html` dua-duanya kosong / template tanpa `template_uuid`.** Respons 4xx;
  isi minimal satu body.
- **429 diabaikan.** Batas 150 request/10 detik; batch dan backoff, jangan loop cepat.
- **Batch >500.** Request ditolak; pecah daftar per 500 dan pertahankan urutan.
- **Sandbox vs live.** Endpoint live mengirim sungguhan; jangan pakai alamat contoh sebagai target.

## Verifikasi

- Respons sukses memuat `success: true` dan `message_ids`; simpan ID untuk penelusuran.
- Email uji benar-benar tiba di inbox (bukan hanya 200 OK) dan header `from` sesuai domain.
- Kasus salah: tanpa token → 401; token salah → 401; body kosong → 4xx.
- Uji batch kecil (2 penerima) dan pastikan dua `to` terpisah.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- https://mailtrap.io/email-api/ — ikhtisar Email API: host transactional vs bulk, /api/send dan /api/batch.
- https://docs.mailtrap.io/developers/email-sending/transactional — dokumentasi pengiriman transactional.
- https://docs.mailtrap.io/developers/email-sending/bulk — dokumentasi pengiriman bulk.
- https://github.com/mailtrap/mailtrap-nodejs — SDK Node.js resmi (contoh method terbaru).
