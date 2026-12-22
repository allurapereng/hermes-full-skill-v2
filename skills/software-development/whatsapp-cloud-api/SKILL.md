---
name: whatsapp-cloud-api
description: "Send and receive WhatsApp Cloud API messages."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [whatsapp, cloud-api, meta, webhook, templates]
triggers:
  - mengirim pesan teks, media, atau template lewat WhatsApp Cloud API
  - menerima pesan lewat webhook dan memverifikasi signature Meta
  - menyiapkan nomor, token System User, atau template WhatsApp Business
dependencies:
  - Meta Business Suite + app di Meta for Developers dengan produk WhatsApp
  - Nomor telepon terverifikasi dan Phone Number ID
  - System User token permanen (atau token sementara untuk uji)
  - Endpoint HTTPS publik untuk webhook (bila menerima pesan)
metadata:
  hermes:
    category: software-development
    tags: [whatsapp, cloud-api, meta, webhook]
    related_skills: [telegram-bot-messaging]
---

# WhatsApp Cloud API — kirim, terima, dan webhook

Semua panggilan lewat Graph API: `https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages`
dengan header `Authorization: Bearer {ACCESS_TOKEN}`. Contoh di sini menargetkan
versi Graph yang lebih lama — **verifikasi versi, pricing, dan batas** di dokumentasi
Meta sebelum produksi.

## When to use

- Mengirim pesan teks, media (image/document/audio/video), tombol, atau template ke nomor WhatsApp.
- Menerima pesan/status lewat webhook: verifikasi `hub.challenge`, cek `X-Hub-Signature-256`, tangani `statuses` dan `errors`.
- Menyiapkan project/boilerplate: `scripts/setup_project.py`, `scripts/validate_config.py`, `scripts/send_test_message.py`.
- Mendiagnosis error pengiriman (jendela 24 jam, template ditolak, nomor tidak terdaftar, rate limit).

**Bukan untuk:** WhatsApp Web/Personal (bukan Cloud API); bot Telegram/SMS (pakai skill masing-masing);
membuat konten kampanye atau strategi marketing; mengirim pesan tanpa consent penerima.

## Alur kerja

1. **Siapkan kredensial** di env (jangan pernah ditulis ke kode):
   `WHATSAPP_TOKEN`, `PHONE_NUMBER_ID`, `WABA_ID`, `APP_SECRET`, `VERIFY_TOKEN`.
2. **Validasi konfigurasi**: `python scripts/validate_config.py` (cek env & koneksi).
3. **Kirim teks** dalam jendela layanan 24 jam; di luar jendela gunakan **template** yang sudah disetujui.
4. **Terima webhook**:
   - `GET` verifikasi: balas `hub.challenge` bila `hub.mode=subscribe` dan `hub.verify_token` cocok.
   - `POST` event: verifikasi HMAC `X-Hub-Signature-256` dengan `APP_SECRET`, balas `200 OK` < 5 detik.
   - Enqueue ke antrean durable sebelum memproses; Meta bisa mengirim ulang event (dedupe dengan `message.id`).
5. **Balas & eskalasi**: klasifikasikan `messages[]` (pertanyaan, media, button) → jawab otomatis atau teruskan ke agen manusia.
6. **Pantau `statuses`**: `sent → delivered → read → failed`, plus `errors` untuk alasan kegagalan.

## Perintah nyata

```bash
# 1) Kirim teks sederhana (dalam 24h service window)
curl -X POST "https://graph.facebook.com/v21.0/${PHONE_NUMBER_ID}/messages" \
  -H "Authorization: Bearer ${WHATSAPP_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "messaging_product": "whatsapp",
    "recipient_type": "individual",
    "to": "628123456789",
    "type": "text",
    "text": {"preview_url": false, "body": "Halo dari Cloud API"}
  }'
```

```bash
# 2) Kirim template (wajib di luar jendela 24 jam)
curl -X POST "https://graph.facebook.com/v21.0/${PHONE_NUMBER_ID}/messages" \
  -H "Authorization: Bearer ${WHATSAPP_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "messaging_product": "whatsapp",
    "to": "628123456789",
    "type": "template",
    "template": {
      "name": "hello_world",
      "language": {"code": "en_US"},
      "components": [{"type": "body", "parameters": [{"type": "text", "text": "Budi"}]}]
    }
  }'
```

```bash
# 3) Kirim media dengan link (image)
curl -X POST "https://graph.facebook.com/v21.0/${PHONE_NUMBER_ID}/messages" \
  -H "Authorization: Bearer ${WHATSAPP_TOKEN}" -H "Content-Type: application/json" \
  -d '{"messaging_product":"whatsapp","to":"628123456789","type":"image",
       "image":{"link":"https://example.com/img.png","caption":"Contoh"}}'

# 4) Tandai pesan masuk sudah dibaca
curl -X POST "https://graph.facebook.com/v21.0/${PHONE_NUMBER_ID}/messages" \
  -H "Authorization: Bearer ${WHATSAPP_TOKEN}" -H "Content-Type: application/json" \
  -d '{"messaging_product":"whatsapp","status":"read","message_id":"wamid.XXX"}'
```

```bash
# 5) Verifikasi webhook secara lokal (Meta mengirim GET dengan hub.*)
#    Endpoint harus membalas hub.challenge apa adanya:
#    curl "https://domain/webhook?hub.mode=subscribe&hub.verify_token=$VERIFY_TOKEN&hub.challenge=12345"
#    -> 12345

# 6) Cek daftar nomor & kualitas
curl -s "https://graph.facebook.com/v21.0/${WABA_ID}/phone_numbers" \
  -H "Authorization: Bearer ${WHATSAPP_TOKEN}" | jq '.data[] | {id, display_phone_number, quality_rating}'
```

```bash
# 7) Boilerplate lokal (opsional)
python scripts/setup_project.py --language nodejs --path ./meu-projeto
python scripts/setup_project.py --language python --path ./meu-projeto
python scripts/validate_config.py
python scripts/send_test_message.py
```

Verifikasi signature di server (Python, konsep):

```python
import hmac, hashlib
expected = "sha256=" + hmac.new(APP_SECRET.encode(), raw_body, hashlib.sha256).hexdigest()
assert hmac.compare_digest(expected, request.headers.get("X-Hub-Signature-256", ""))
```

## Jenis pesan & webhook

- `text`, `image`, `document`, `audio`, `video`, `sticker`, `location`, `contacts`, `interactive` (button/list), `template`, `reaction`.
- Webhook `messages` (teks/midia/button/lokasi dari pelanggan), `statuses` (sent → delivered → read), `errors`.
- Balasan otomatis: simpan konteks percakapan di luar payload; balas dalam jendela 24 jam atau pakai template.

## Kode error umum

- `131047` — re-engagement message: jendela 24 jam habis, kirim template.
- `131026` — pesan tidak terkirim (nomor tidak di WhatsApp / media tidak didukung).
- `132000` — jumlah parameter template tidak cocok dengan definisi.
- `130429` — rate limit nomor; backoff eksponensial.
- `131051` — tipe pesan tidak didukung (cek versi API/format).

## Jebakan

- **Nomor harus format internasional** tanpa `+` (mis. `628123...`), bukan format lokal `08...`.
- **Jendela 24 jam**: teks bebas hanya untuk balasan dalam 24 jam sejak pesan terakhir pelanggan; di luar itu template wajib.
- **Template harus disetujui** dan parameternya harus cocok (`{{1}}`); perubahan template yang sudah aktif butuh review.
- **Token sementara kedaluwarsa 24 jam**; produksi pakai System User token yang permanen.
- **Jangan log token, isi pesan, atau error API mentah** — bisa bocor data pribadi.
- **Webhook harus HTTPS valid**, balas 200 < 5 detik; proses berat (LLM, DB lambat) harus di worker setelah enqueue.
- **HMAC saja bukan anti-replay**: cek `message.id` dan idempotensi.
- **Consent/opt-out**: simpan status persetujuan; jangan kirim ke nomor yang sudah berhenti/langganan.
- **Boilerplate lokal bukan produksi**: butuh antrean durable, routing akun terautentikasi, replay protection, dan worker.
- **Versi Graph berubah**: parameter/endpoint bisa berubah; pin versi di config dan verifikasi di docs Meta.
- **Rate limit per nomor/akun**: kirim berurutan dengan backoff; pantau `quality_rating`.

## Verifikasi

- `python scripts/validate_config.py` exit 0 dan semua env terisi (mask token di output).
- `curl` kirim pesan mengembalikan `messages[0].id` (`wamid...`); cek status `delivered` lewat webhook.
- Uji webhook `GET` mengembalikan `hub.challenge` dan `POST` dengan signature salah ditolak 401/403.
- Uji satu kasus sah dan satu kasus salah (token salah / nomor tidak valid) — respons berbeda.

## Sumber

- https://developers.facebook.com/docs/whatsapp/cloud-api
- https://developers.facebook.com/docs/whatsapp/cloud-api/reference/messages
- https://developers.facebook.com/docs/whatsapp/cloud-api/guides/send-message-templates
- https://developers.facebook.com/docs/whatsapp/cloud-api/webhooks

## Referensi lokal

- `references/setup-guide.md`, `references/api-reference.md`, `references/message-types.md`
- `references/template-management.md`, `references/webhook-setup.md`, `references/automation-patterns.md`
- `references/compliance.md`, `references/advanced-features.md`, `references/asli.md`
- `scripts/setup_project.py`, `scripts/send_test_message.py`, `scripts/validate_config.py`
