# Zinc — sandbox tanpa akun, order uji, batasnya

API fulfilment Zinc punya sandbox yang membuka kunci **tanpa akun**; berguna untuk membuktikan alur order
(exact-shape payload, status, polling), bukan untuk memperoleh kode gift card.

## Kunci

```
POST https://api.zinc.com/sandbox/keys   body {}
→ 201 {"api_key":"zn_test_…"}
```
Kunci berlaku selama masih dipakai (kedaluwarsa 7 hari tanpa pemakaian). Pembuatan dibatasi beberapa kunci
per hari — kalau `429 "Sandbox keys are limited to a few per day — reuse the key"`, ambil kunci dari
berkas bukti yang tersimpan, jangan mint ulang.

## Order

```
GET  /products/search?query=gift%20card&retailer=amazon   (200, katalog sandbox)
POST /orders   Authorization: Bearer <zn_test_…>
  {"products":[{"url":"https://zinc.com/shop/products/<product_id>","quantity":1}],
   "shipping_address":{"first_name":"…","last_name":"…","address_line1":"…","city":"…",
   "state":"CA","postal_code":"94105","phone_number":"<10 digit>","country":"US"},
   "is_gift":true,"max_price":2500,
   "customer_notifications":{"email":"<tujuan>"}}
→ 201 {"id":"…","status":"pending"}
```
Poll `GET /orders/{id}` beberapa detik: `status` naik ke `order_placed`, item `delivered`, tracking Zinc
tampil (`ZPYSB…`), `merchant_order_ids` terisi.

## Batas yang harus disebut di laporan

- Katalog sandbox **fiktif**: Fabrikam/Globex/Initech/Northwind/Acme/Contoso, "Sample gift card — Model A/B/C".
- Produk "gift card" tetap disimulasikan sebagai pengiriman: respons **tidak** memuat `code`/`pin`/
  `gift_card` (sudah diperiksa sampai seluruh pohon JSON).
- `customer_notifications.email` diterima dan tersimpan di order, tetapi tidak mengubah bentuk delivery.
- Pencarian butuh **GET** dengan `query` + `retailer`; POST ke `/products/search` dibalas 405. Tanpa `retailer`
  dibalas 422 `validation_error`.

## Nilai praktis

Cocok untuk: membuktikan klien order jalan (201 + state `delivered`) tanpa uang, uji skema pengiriman,
uji notifikasi email. Tidak cocok untuk: verifikasi kode di merchant.
