---
name: shopify-development
description: "Build Shopify apps, themes and GraphQL calls."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [shopify, graphql, liquid, cli, extensions, themes, webhooks]
triggers:
  - membangun aplikasi atau extension Shopify (checkout, admin, POS)
  - menulis query/mutasi Admin GraphQL atau mengatur scope akses
  - mengembangkan tema Liquid atau webhook Shopify
  - menyiapkan proyek dengan Shopify CLI
dependencies:
  - Node.js 20+ dan @shopify/cli@latest
  - SHOPIFY_ACCESS_TOKEN untuk scripts/shopify_graphql.py (scope sesuai tugas)
  - Partner/Dev store untuk uji extension
metadata:
  hermes:
    category: software-development
    tags: [shopify, graphql, liquid, cli, extensions]
    related_skills: [shopify, har-derived-api-client]
---

# Shopify development — app, extension, tema, dan GraphQL

Panduan kerja untuk app/extensions, tema Liquid, dan integrasi Admin GraphQL.
Versi API contoh: **2026-10** (Admin GraphQL, Checkout UI Extensions);
gunakan versi stabil terbaru yang tersedia di toko bila berbeda.

## When to use

- Membuat app atau extension Shopify: checkout UI, admin action/block, POS UI, Shopify Function.
- Menulis query/mutasi Admin GraphQL, mengatur scope, pagination, bulk operation, atau metafield.
- Mengembangkan tema dengan Liquid, atau memasang webhook/billing.
- Menyiapkan scaffolding proyek dengan `shopify app init` dan menjalankan dev tunnel.

**Bukan untuk:** scraping toko publik atau riset kompetitor (pakai tool riset);
mengubah data toko produksi tanpa persetujuan; membuat skema GraphQL dari nol
di luar Admin API.

## Langkah kerja

1. Tentukan permukaan: app/extension, tema, atau integrasi API. Versi API ditetapkan eksplisit (mis. `2026-10`).
2. Scaffold: `shopify app init`, lalu `shopify app dev` untuk tunnel + preview. Periksa `shopify app info`.
3. Pilih scope minimum yang cukup (mulai `read_products`, tambah `write_*` hanya bila perlu).
4. Tulis query GraphQL: minta field seperlunya, pagination kursor (`first`/`after`, `pageInfo.endCursor`), variabel bertipe.
5. Untuk extension: `shopify app generate extension --type ...`; ikuti target API yang berlaku dan definisikan target di konfigurasi.
6. Rilis: `shopify app deploy` membuat app version (snapshot konfigurasi + extension); web app di-deploy terpisah ke hosting sendiri.
7. Uji di dev store: query nyata, mutation, webhook delivery, lalu periksa log.

## Contoh

```bash
npm install -g @shopify/cli@latest
shopify app init
shopify app dev
shopify app generate extension --type checkout_ui_extension
shopify app deploy
```

```graphql
query FirstProducts($after: String) {
  products(first: 50, after: $after) {
    nodes { id title handle updatedAt }
    pageInfo { hasNextPage endCursor }
  }
}
```

```bash
python3 scripts/shopify_graphql.py   # butuh SHOPIFY_ACCESS_TOKEN
python3 scripts/shopify_init.py      # scaffold proyek; butuh Shopify CLI
```

Metafield: `metafieldsSet` dengan `ownerId`, `namespace`, `key`, `type`, `value`;
baca lewat `metafields(first: 10)`. Webhook: `webhookSubscriptionCreate`
(GraphQL) atau `shopify webhook trigger` saat dev.

## Edge case

- **Rate limit**: Admin GraphQL memakai biaya kueri (cost-based). Tangani `THROTTLED` dengan backoff eksponensial; jangan retry tanpa jeda.
- **Lebih dari 250 item**: pakai `bulkOperationRunQuery` untuk ekspor, bukan pagination besar berulang.
- **Checkout extension**: API/komponen berubah antar versi; target dan `api_version` harus cocok dengan yang didukung toko (lihat referensi targets 2026-10). Contoh React lama di `references/extensions.md` bisa usang — verifikasi di dokumen resmi.
- **`app deploy`**: tidak men-deploy web app; hanya konfigurasi + extension. Web app harus di-deploy ke hosting sendiri.
- **Tema**: Liquid tidak bisa memanggil Admin GraphQL langsung; gunakan app proxy/Storefront API.
- **Scope kurang**: error `ACCESS_DENIED`; tambahkan scope lalu ulangi OAuth install.
- **Token**: `SHOPIFY_ACCESS_TOKEN` hanya untuk skrip; jangan commit.

## Guardrail

- Minta scope minimum; jangan meminta `write_*` yang tidak dipakai.
- Uji mutation di dev store dulu; jangan menjalankan mutation destruktif ke produksi tanpa persetujuan.
- Jangan menyimpan token atau data pelanggan di repo/skill.
- Jangan mengklaim API mendukung sesuatu tanpa mencocokkan versi API yang ditulis.

## Kriteria selesai

- Perintah CLI/skrip berjalan dengan exit 0 dan keluaran nyata diperiksa.
- Query/mutation tervalidasi di toko uji; pagination dan penanganan throttling ada.
- Versi API, scope, dan target extension dicatat; deploy menghasilkan app version terverifikasi.

## Sumber

- https://shopify.dev/docs/api/admin-graphql/latest/queries/products
- https://shopify.dev/docs/api/shopify-cli/app/app-deploy
- https://shopify.dev/docs/api/checkout-ui-extensions/latest/targets

## Referensi lokal

`references/app-development.md`, `references/extensions.md`, `references/themes.md`,
`references/asli.md`; skrip: `scripts/shopify_init.py`, `scripts/shopify_graphql.py`.
