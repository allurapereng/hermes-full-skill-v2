---
name: wp-acf-to-blocks
description: "Use when migrating ACF fields to native blocks."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [wordpress, acf, block-bindings, inner-blocks, migration]
triggers:
  - "replace ACF get_field with block bindings"
  - "convert ACF repeater to native blocks"
  - "inventory ACF usage in theme"
dependencies: [node, php]
metadata:
  hermes:
    category: software-development
---

# WP ACF to blocks

## When to use

- Mengganti template tag PHP klasik (`get_field()`, `the_field()`, `have_rows()`) dengan Block Bindings (`core/post-meta`) dan blok native (`block.json` v3).
- Mengonversi ACF Repeater dan Flexible Content ke blok bersarang (`InnerBlocks`).
- Memindai tema lama untuk inventaris pemakaian field ACF sebelum migrasi.

**Bukan untuk:** migrasi data antar-plugin, membangun blok dari nol tanpa ACF, atau mengubah skema database produksi secara langsung.

## Langkah kerja

1. Inventaris: jalankan `node scripts/scan-acf.mjs <theme-dir> [--json]`; catat setiap field, tipe, dan lokasi template.
2. Pilih strategi per komponen:
   - Skalar publik → bind ke atribut blok inti via `core/post-meta`.
   - Repeater/Flexible → blok dinamis yang membaca record lama; untuk baris yang bisa diedit, beri template `InnerBlocks` dengan struktur internal terkunci.
   - Setiap layout Flexible Content → blok anak native; pertahankan urutan dan nesting. Jika ada layout tak dikenal, pertahankan renderer lama komponen itu sampai terpetakan.
3. Hasilkan dan daftarkan blok (`block.json` v3, `apiVersion: 3`), pertahankan meta kunci `_field_name` dan nilai `post_meta` yang ada — nol kehilangan data.
4. Kirim fallback dan verifikasi cutover: pastikan konten lama tetap tampil, editor memuat blok baru, dan tidak ada pemanggilan ACF tanpa guard.

## Contoh

```html
<!-- wp:paragraph {"metadata":{"bindings":{"content":{"source":"core/post-meta","args":{"key":"subtitle"}}}}} -->
<p>Fallback untuk editor</p>
<!-- /wp:paragraph -->
```

```json
{
  "apiVersion": 3,
  "name": "acme/faq-list",
  "title": "FAQ List",
  "supports": { "html": false },
  "attributes": { "items": { "type": "array", "default": [] } },
  "editorScript": "file:./index.js"
}
```

```php
if ( function_exists( 'get_field' ) ) {
    $rows = get_field( 'faq_items' );
}
```

## Edge case

- Block Bindings API memerlukan WordPress 6.5+; `core/post-data` baru sejak 6.9.
- Blok inti yang didukung antara lain `core/image` (id, url, title, alt, caption), `core/paragraph`/`core/heading` (content), `core/button` (url, text, linkTarget, rel), `core/post-date` (datetime).
- Satu blok hanya boleh memiliki satu komponen `InnerBlocks`; gunakan `allowedBlocks` dan template untuk mengunci struktur.
- Jangan menjalankan migrasi database atau menulis konten blok saat request halaman front-end.
- Jangan menghapus/menimpa `post_meta` ACF atau referensi kunci berawalan garis bawah (`_field_name`).
- Jangan memanggil `get_field()`/`the_field()`/`have_rows()` tanpa `function_exists()`; jangan memakai `query_posts()` atau query sekunder tanpa `no_found_rows => true` bila paginasi tidak perlu.
- Output PHP harus di-escape; template ACF dan blok native bisa hidup berdampingan selama transisi.

## Guardrail

- Pertahankan data lama; migrasi hanya menambah representasi baru.
- Uji di salinan database lebih dulu; jangan menjalankan skrip migrasi dari halaman publik.
- Jangan mencampur layout tak dikenal ke blok baru; tetap di renderer legacy.

## Kriteria selesai

- `scan-acf.mjs` selesai exit 0 dan daftar field terdokumentasi.
- Setiap komponen punya strategi (binding/blok/legacy) dan konten lama tampil identik.
- Tidak ada pemanggilan ACF tanpa guard; cutover terverifikasi di editor dan front-end.

## Sumber

- https://developer.wordpress.org/block-editor/reference-guides/block-api/block-bindings/ — kompatibel WP 6.5+, daftar blok/atribut, `core/post-meta`.
- https://developer.wordpress.org/block-editor/how-to-guides/block-tutorial/nested-blocks-inner-blocks/ — `InnerBlocks`, `allowedBlocks`, template.
- https://www.advancedcustomfields.com/blog/acf-blocks-vs-native-blocks/ — perbedaan ACF Blocks (PHP) vs blok native (JS).
- Skrip lokal: `scripts/scan-acf.mjs` (usage: `node scan-acf.mjs [theme-dir|file.php] [--json]`).
