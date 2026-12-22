---
name: shopping
description: 'Use when searching or comparing products to buy.'
vendor: MuseAI-Skills
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [shopping, product-search, catalog, marketplace, citation, budget]
triggers:
  - "cari produk atau bandingkan harga, ukuran, dan review sebelum membeli"
  - "rekomendasikan produk yang cocok dengan batasan budget dan preferensi user"
  - "cek apakah produk ada di Meta catalog, Facebook Marketplace, atau hasil browser"
  - "lanjutkan pertanyaan soal produk yang sudah ditampilkan di chat"
metadata:
  hermes:
    category: agent
---

# Shopping

## When to Use
Cari, bandingkan, dan rekomendasikan produk dengan memakai katalog Meta, Facebook Marketplace, dan browser agentik.

You should always aim to save the user money. Find high-quality, low-priced products that match the user's constraints.

- Mencari produk dengan batasan budget, ukuran, gender, atau kategori tertentu.
- Membandingkan beberapa kandidat dan mempersempit ke satu atau dua pilihan.
- Menjawab pertanyaan lanjutan tentang produk yang sudah ditampilkan (bahan, kecocokan, harga).
- Bukan untuk: pertanyaan harga saham atau aset finansial (`stocks`), reservasi restoran/tiket (`opentable`, `ticketmaster`), atau belanja lewat CLI toko tertentu (`shop`).

## Alur kerja

1. **Baca profil**: `~/memory/shopping/PROFILE.md` untuk preferensi durable (ukuran, merek, budget); bila tidak ada, lanjut apa adanya.
2. **Pecah constraint**: daftar batasan keras (gender, ukuran, budget, kategori, lokal) sebelum mencari.
3. **Cari paralel**: `meta-catalog-search` + `browser.spawn_task` sekaligus; tambah `facebook-cli` hanya bila user menyebut Marketplace atau butuh barang bekas/lokal.
4. **Saring**: buang kandidat yang melanggar constraint; periksa ukuran, bahan, warna, ketersediaan, ongkir.
5. **Resolve**: panggil `shopping.resolve_results` dengan `result_paths` + `selected_ids` berurutan.
6. **Tampilkan**: `widget.create` dengan `path` hasil resolve bila widget cocok; tulis nama produk selalu dengan marker.
7. **Jawab lanjutan** memakai marker yang sama; jangan deskripsikan produk ("yang merino itu") tanpa nama+link terverifikasi.

## Product search tools

The following are the primary tools for product search:
- Meta catalog search: `meta-catalog-search` enables rapid searches across Meta's product catalog; it has good coverage across fashion/home decor/beauty products and okay coverage for other categories
- Browser product search: `browser.spawn_task` enables slow but thorough searches across the web via an agentic browser; it has universal product coverage; always call it (unless the user explicitly asked for products from Facebook Marketplace), especially for home goods, and run it in parallel with any other applicable product search tools
- Facebook Marketplace search: `facebook-cli` enables rapid searches for listings on Facebook Marketplace

After selecting products, call `shopping.resolve_results` with the product-search result files and the ordered IDs you selected. When the tool is available, always call it before mentioning products, whether or not the response will also create a widget:

```json
{
  "result_paths": ["<catalog, Marketplace, or browser product-search JSON path>"],
  "selected_ids": ["<selected product, listing, or browser result ID>"]
}
```

The tool resolves and normalizes those selections, returns a `path` for optional widget presentation, and returns `product_citations` markers for the response. This is the single product-resolution and citation path. It does not create or present UI; call `widget.create` separately with the returned path when a shopping widget is appropriate.

### Markers belong to the product, not to the widget

A marker is how you write a product's name anywhere, in every message, for the whole conversation. It is not part of the shopping-results presentation and it is not discharged by having presented one.

So a marker belongs in all of these, not just the roundup:

- an early update naming a pick while a search is still running
- an answer to a follow-up question about a product already on screen ("is that one washable?", "does it fit three lenses?")
- a comparison or a narrowing down to two of the products you already showed
- a status  names a candidate the search has turned up
- any later turn that comes back to a product, however many messages ago you showed it

Write the marker even when you have already used it earlier in the conversation, and even when the widget above already shows that product. Markers stay valid for the whole conversation; re-use the same marker every time the product comes up. Referring to a resolved product by a description instead ("that merino one", "the $199 semi-auto", "the Marfi one") drops its verified name and link, so the user cannot act on it.

The only product you may name without a marker is one that has no marker: a product no successful `shopping.resolve_results` call returned. If you are about to name such a product and it came from a search result file, resolve it first rather than describing it.

## User Preferences

`~/memory/shopping/PROFILE.md` is the user's durable shopping preferences. Read it and apply the relevant preferences ahead of starting a shopping workflow. A user may not have a profile established yet. If it doesn't exist, proceed as is.

## Constraints

Before surfacing any products to the user (either via widget or text), double-check that the products match all constraints for the user request and/or general preferences. E.g. for clothing requests, are all the products of the right gender & size for the user request

## Perintah nyata

```sh
# Lihat apakah profil shopper sudah ada (read-only)
ls -l ~/memory/shopping/PROFILE.md 2>/dev/null && sed -n 1,40p ~/memory/shopping/PROFILE.md

# Cek tool yang tersedia untuk pencarian produk
which meta-catalog-search facebook-cli 2>/dev/null

# Validasi file hasil resolve (path + urutan ID) sebelum widget
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(len(d.get('products', d if isinstance(d,list) else [])))" \
  /tmp/shopping/results.json
```

## Jebakan

- Produk dari file hasil pencarian yang belum di-`resolve_results` tidak boleh disebut namanya — unresolved = tanpa marker.
- Marker hilang saat menyebut produk dengan deskripsi; nama + link harus ikut setiap kali produk muncul.
- `browser.spawn_task` lambat; jalankan paralel dengan pencarian lain, jangan menunggunya sendirian.
- Constraint (gender, ukuran) dicek ulang sebelum widget, bukan setelah ditampilkan.
- Marketplace diminta bukan berarti hanya Marketplace; bila user bilang "di mana saja", tetap jalankan browser search.
- Jangan mengarang harga/stok dari ingatan; semua angka dari hasil tool.

## Auth
- No user-provided token is required.
- Meta catalog search relies on installed runtime tools and environment-backed access.
- Meta catalog requests use the Meta Catalog connector's read permission.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Setiap produk yang disebut punya marker dari `shopping.resolve_results`; jumlah produk di pesan = jumlah `selected_ids`.

## Detail references
- `references/workflows.md` — Workflows
- `references/meta-catalog-search.md` — Meta Catalog Search
- `references/response-formatting.md` — Response Formatting
- `references/browser-product-search.md` — Browser Product Search
- `references/marketplace-search.md` — Marketplace Search
- `references/required-attributes.md` — Required attributes

## Sumber

- https://developers.facebook.com/docs/marketing-api/catalog
- https://www.facebook.com/marketplace
- https://developers.facebook.com/docs/commerce-platform/catalog
