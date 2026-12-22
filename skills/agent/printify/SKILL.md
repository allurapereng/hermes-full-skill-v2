---
name: printify
description: 'Use when managing Printify shops, products or orders.'
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
    tags: [printify, print-on-demand, ecommerce, catalog, orders]
    triggers: [printify shop, print on demand product, printify order]
    related_skills: [shopify, shopping]
---

# Printify (Print on Demand)

Manage Printify shops, catalog lookups, products, uploads, and orders through the `printify` CLI.

## When to Use

- Browsing Printify catalog: blueprints, print providers, variants, shipping costs.
- Listing shops or products; creating, updating, publishing, or deleting a product.
- Reviewing or creating orders for a connected shop; uploading artwork.
- Bukan untuk: general storefront work on Shopify/Printify integrations outside the CLI
  (`shopify`), or shopping for consumer goods (`shopping`).

## Purpose

Use the `printify` CLI to manage shops, products, uploads, orders, and catalog lookups.

## Tooling

Use the installed CLI directly from `PATH`:

```sh
printify <subcommand> [options]
```

Global flags:
- `--timeout-secs <seconds>` (optional, default 30): HTTP timeout.

Core commands:
- `status`
- `authorize-url`
- `verify`
- `set-token` (reads token from stdin)
- `disconnect`
- `shops`
- `products --shop-id <id> [--product-id <id>]`
- `create-product --shop-id <id> --json '<json>'`
- `update-product --shop-id <id> --product-id <id> --json '<json>'`
- `delete-product --shop-id <id> --product-id <id>`
- `publish-product --shop-id <id> --product-id <id>`
- `orders --shop-id <id> [--order-id <id>]`
- `create-order --shop-id <id> --json '<json>'`
- `upload --file <path>`
- `blueprints [--blueprint-id <id>]`
- `print-providers --blueprint-id <id>`
- `variants --blueprint-id <id> --provider-id <id>`
- `shipping --blueprint-id <id> --provider-id <id>`

JSON output contract:
- `status`: parse `ok`, `status`, `connect_url`, `disconnect_url`, and `reason`
- `authorize-url`: parse `ok`, `authorize_url`, and `connect_url`
- `verify`: parse `ok`, `action`, and `error`
- `set-token`: parse `ok`, `status`, and `reason`
- `disconnect`: parse `ok`, `action`, `config_path`, `removed`
- Read calls: parse `ok`, `status`, `body`, and `error`
- Read results retain Printify's raw timestamps and add semantic UTC and
  user-local forms for record creation/update and order production,
  fulfillment, delivery, or cancellation times.

## Auth

First-use setup:
1. Run `printify status` to check connection state.
2. If not connected and `connect_url` is present, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Printify](<connect_url>)`; do not paste the raw URL separately.
3. If `connect_url` is missing, run `printify authorize-url` and share the returned `connect_url` the same way.
4. The user can generate a token at `https://printify.com/app/account/api`.
5. If the user provides a token through the CLI flow, store it only through `printify set-token`; do not write auth files directly.
6. Run `printify verify` after setup when you need to confirm the token works.
7. Never print the access token in chat output.

## Operating Rules

1. Always check `printify status` before API calls. If not connected, guide the user through the auth setup above.
2. List shops before performing shop-specific operations to get the correct `shop_id`.
3. Confirm with the user before creating, updating, or publishing products. Product deletion may proceed from a clear, unambiguous request without an additional confirmation.
4. Confirm with the user before creating orders (orders may trigger charges).
5. When browsing the catalog, start with `blueprints` then drill into `print-providers` and `variants`.
6. On HTTP 401, tell the user their token may be expired and to generate a new one at `https://printify.com/app/account/api`.

## Alur

1. `printify status` → connect if needed (link as Markdown, never raw URL).
2. `printify shops` → pick the `shop_id`.
3. Catalog chain: `blueprints` → `print-providers --blueprint-id` → `variants` → `shipping`.
4. `upload --file art.png` → use the returned image id in the product JSON.
5. `create-product --shop-id ... --json '{...}'` after user confirmation.
6. `publish-product` (confirm), then `orders --shop-id` to verify; create orders only on request.
7. Read `ok` first; on failure read `error`/`reason`, never assume success from exit code alone.

## Perintah nyata

```sh
printify status
printify shops
printify blueprints --blueprint-id 12
printify print-providers --blueprint-id 12
printify variants --blueprint-id 12 --provider-id 1
printify shipping --blueprint-id 12 --provider-id 1
printify upload --file ./art.png
printify products --shop-id 123456
printify products --shop-id 123456 --product-id 789
printify orders --shop-id 123456
```

Product payload sketch (read the schema you need from catalog output before sending):

```sh
printify create-product --shop-id 123456 --json '{
  "title": "Mug",
  "description": "...",
  "blueprint_id": 12,
  "print_provider_id": 1,
  "variants": [{"id": 1001, "price": 1999, "is_enabled": true}],
  "print_areas": [{"variant_ids": [1001], "placeholders": [{"position": "front", "images": [{"id": "<upload-id>", "x": 0.5, "y": 0.5, "scale": 1}]}]}]
}'
```

## Jebakan

- Exit code 0 does not mean the API succeeded; check `"ok"` and `body`/`error` in the JSON.
- Never write auth/config files directly; token entry only via `printify set-token` (stdin).
- Publish does not upload artwork; `upload` first and reuse the returned image id.
- Variant ids are provider-specific: a variant from provider A is invalid for provider B.
- Creating an order can charge the user's payment method — confirm before calling.
- `connect_url`/token must never be echoed raw; share the Markdown link only.
- Orders for a shop you did not list may belong to another account; always pass the verified `shop_id`.

## Verifikasi

- Re-run `printify status` after auth; `ok` must be true.
- After create/update, read the product back with `products --product-id` and compare fields.
- After publish, confirm the returned status; do not claim live until the read-back shows it.
- Claim done only after reading the JSON response.

## Sumber

- https://printify.com/app/account/api
- https://developers.printify.com/
- https://printify.com/terms-of-service/
- https://printify.com/privacy-policy/
