---
name: shopify
description: "Use when querying Shopify Admin or Storefront APIs."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
tags: [shopify, graphql, ecommerce, admin-api, storefront]
triggers:
  - "list Shopify products"
  - "update Shopify inventory"
  - "Shopify GraphQL query"
dependencies: [curl, jq]
---

# Shopify — Admin & Storefront GraphQL

Kerja langsung ke toko lewat `curl`: produk, inventori, order, pelanggan, metafield. REST Admin
legacy sejak 2024-04 (hanya security fix) — **pakai GraphQL Admin** untuk semua operasi admin,
**Storefront GraphQL** untuk baca katalog publik.

## When to use

- Menarik produk/order/pelanggan dari toko Shopify via API.
- Mengubah stok, harga, metafield, atau membuat produk.
- Mengekspor katalog besar (bulk operation) atau berlangganan webhook.
- Membaca katalog publik lewat Storefront API.

Bukan untuk: checkout/katalog generik non-Shopify (`shop`), atau otomasi akun marketplace lain.

## Langkah kerja

1. **Siapkan kredensial**: custom app di admin → Admin API access token (`shpat_...`), scope
   minimal (`read_products`, `write_products`, `read_orders`, …). Simpan di env, bukan di repo.
2. **Cek versi & toko**: `{ shop { name myshopifyDomain currencyCode plan { displayName } } }`
   dan `{ publicApiVersions { handle supported } }`; pakai handle yang `supported`.
3. **Query** lewat helper `shop_gql` (curl + `X-Shopify-Access-Token` + `Content-Type: application/json`).
4. **Bangun mutasi** dengan `userErrors { field message }` — selalu periksa, jangan hanya `data`.
5. **Batch besar**: `bulkOperationRunQuery` → poll `currentBulkOperation` sampai `COMPLETED` →
   unduh JSONL; nested connection muncul sebagai baris terpisah dengan `__parentId`.
6. **Hitung biaya query**: baca `extensions.cost` (`requestedQueryCost`, `actualQueryCost`,
   `throttleStatus`). Kurangi `first:` dan field yang tidak perlu kalau mendekati batas.
7. **Webhook**: `webhookSubscriptionCreate`, verifikasi HMAC SHA-256 base64 dari **client secret**
   (bukan access token), balas 200 cepat, andalkan `X-Shopify-Webhook-Id` untuk dedupe.
8. **Verifikasi**: query balik objek yang diubah, bandingkan field; untuk mutasi destruktif minta
   konfirmasi user lebih dulu.

## Contoh

```bash
shop_gql() {
  curl -sS -X POST "https://$SHOP/admin/api/$API_VERSION/graphql.json" \
    -H "X-Shopify-Access-Token: $SHOP_TOKEN" -H 'Content-Type: application/json' \
    -d "$(jq -n --arg q "$1" --argjson v "${2:-null}" '{query:$q, variables:$v}')"
}

shop_gql '{ shop { name myshopifyDomain currencyCode } }' | jq
shop_gql '{ products(first: 5) { edges { node { id title handle totalInventory } } } }' | jq
```

```bash
# biaya query & sisa kuota
shop_gql '{ products(first: 100) { edges { node { id } } } }' | jq '.extensions.cost'
# verifikasi HMAC webhook
echo -n "$REQUEST_BODY" | openssl dgst -sha256 -hmac "$APP_SECRET" -binary | base64
```

## Edge case

- **429 / THROTTLED**: baca `throttleStatus.currentlyAvailable`; tunggu sesuai `Retry-After`
  atau kurangi biaya. Bucket per app+store (Standard 100 poin/detik, bucket 2.000; Advanced
  200/4.000; Plus 1.000/20.000; enterprise 2.000/40.000).
- **`userErrors` kosong tapi data null**: cek `data.<mutation>` dan `__typename`.
- **Webhook HMAC gagal**: pastikan body mentah (bukan JSON re-serialized) dan secret app yang benar.
- **Order lama tidak muncul**: order >60 hari butuh `read_all_orders` scope.
- **Bulk operation gagal**: cek `errorCode`; satu bulk operation per toko pada satu waktu.
- **Storefront token**: public token hanya untuk baca; jangan pakai Admin token di browser.
- **Rate limit Storefront**: punya bucket sendiri; jangan campur dengan Admin.

## Guardrail

- Mutasi itu nyata: `productDelete`, `orderCancel`, `refundCreate`, bulk mutation — sebut toko,
  objek, dan dampak, lalu minta konfirmasi user sebelum eksekusi.
- Jangan pernah mencetak access token/app secret ke output atau laporan.
- Jangan pakai API version yang sudah unsupported; jangan hardcode tanpa cek `publicApiVersions`.
- Jangan membaca data pelanggan di luar kebutuhan tugas.

## Kriteria selesai

- [ ] Versi API dan toko terkonfirmasi.
- [ ] `userErrors` diperiksa dan kosong untuk tiap mutasi.
- [ ] Objek hasil dibaca balik untuk memastikan perubahan.
- [ ] Tidak ada token di log; operasi destruktif dikonfirmasi user.
- [ ] Untuk bulk: status `COMPLETED` dan jumlah baris dicek.

## Sumber

- https://shopify.dev/docs/apps/build/apis/graphql-admin/rate-limits — bucket biaya per plan, leaky bucket, `extensions.cost`.
- https://shopify.dev/docs/api/admin-graphql/latest/mutations/bulkOperationRunQuery — bulk JSONL dan `__parentId`.
- https://shopify.dev/apps/build/webhooks/verify-deliveries — verifikasi HMAC dan dedupe pengiriman.

## Referensi

- `references/api-basics.md`, `references/products.md`, `references/orders.md`, `references/inventory.md`
- `references/prerequisites.md`, `references/pitfalls.md`, `references/storefront-api-public-read-only.md`
