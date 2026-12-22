# Raise — playground publik & jalur order

## Kredensial playground (publik, dari docs.raise.com)

```
Client ID     fff75433-ffff-4fff-b625-c54e684dffff
Client Secret sandbox-client-secret-string
Base          https://playground-api.raise.com/business/v2
```

Basic auth (id:secret) ke `POST /tokens` → 201 BEARER. Token membuka `/brands`, `/balance`, `/transactions`, `POST /transactions` tanpa akun. Playground = kartu mock, tanpa uang, tetapi bentuk payload & respons sama dengan produksi.

## Payload order minimal (validasi berurutan)

```json
{"data":{"type":"transactions","attributes":{
  "total":5000,"currency":"USD","client_order_id":"<uuid>",
  "customer":{"id":"<uuid>","email":"...","first_name":"Anas","last_name":"Rifai"},
  "cards":[{"brand_id":"<dari /brands>","value":5000,"quantity":1}]}}}
```

Gerbang yang muncul sebagai galat: `customer.id cannot be blank` → isi UUID bebas; `card.quantity cannot be blank` → isi 1. Lalu 201 COMPLETED.

## Ciri kode mock

- Nomor berupa base32 32 karakter = SHA-1 20 byte (bisa didekode, tidak bisa dibalik).
- String **identik** untuk semua order & semua brand → kartu mock global.
- Tidak lolos pengecekan balance merchant (WBI GameStop, Target).

## Jalur produksi anonim (baca katalog, bukan order)

`POST https://commerce-api.raise.com/raise/v1/clients` (tanpa auth) → 201 + `x-client`.
Body butuh `platform WEB`, `idfv`, `installation{installation_id, app_name "Raise Web", app_version "3.4.2"}`, `locked true`.
Header `x-client` + `x-country: US` membuka `/raise/v2/brands` (527 brand), `/raise/v2/brands/{id}` (termasuk `transaction_configs`), `/raise/v2/lists/*`.
Tidak ada endpoint stok publik: stok dihitung server saat checkout.

## Checkout produksi (butuh akun + kartu)

1. Signup memakai nomor US + kode SMS (3/4 langkah), lalu pilih `Sign up with Email`, isi nama/email/password. Langkah terakhir passkey — boleh ditinggal.
2. Halaman brand → isi nominal dalam **sen** (`1000` = $10.00) → Continue → `/gift-cards/checkout?brand=...&amount=1000`.
3. Payment: Apple Pay atau kartu (Stripe Payment Element + hCaptcha invisible). RaiseCash $0 pada akun baru; promo $10-off butuh belanja $50+.
4. Live mode menolak kartu uji; kartu asli diperlukan sebelum kode keluar.
