---
name: hx-m-odoo-ops
description: "Use when configuring Odoo inventory, MRP, or CRM."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: skillforge
tags: [odoo, erp, inventory, mrp, sales, crm]
triggers: ["set up Odoo inventory valuation", "fix Odoo reorder rule", "Odoo MRP BoM and work center", "Odoo sales pricelist and quotation", "which Odoo menu do I use"]
metadata:
  hermes:
    category: software-development
  hermes_meta:
    kind: router
supersedes: [odoo-inventory-optimizer, odoo-manufacturing-advisor, odoo-sales-crm-expert]
---

# Odoo ops — inventori, manufaktur, sales/CRM

Odoo berubah antar versi: menu, nama field, dan ketersediaan edisi berbeda. Pastikan versi, edisi,
modul terpasang, dan perusahaan target **sebelum** menyebut satu menu. Jalur per area ada di
`references/`.

## When to use

- Menyiapkan atau membetulkan Odoo Inventory (valuasi FIFO/AVCO, reorder, putaway, rute gudang).
- Menyiapkan Manufacturing (BoM, work center, work order, MRP scheduler) atau Sales/CRM
  (pipeline, quotation, pricelist, penetapan lead).
- Butuh jalur menu persis dan urutan langkah yang aman untuk versi yang terpasang.
- Bukan untuk: menulis modul/kode ORM Odoo, pembukuan akuntansi umum, atau ERP non-Odoo
  (SAP, NetSuite). Untuk sekadar membaca data lewat API, pakai klien XML-RPC/JSON-RPC, bukan skill ini.

## Cek dasar (versi · edisi · modul)

```sh
odoo-bin --version 2>/dev/null || python3 -c "import odoo; print(odoo.release.version)" 2>/dev/null || echo "bin odoo tidak ada"
ls /etc/odoo*.conf 2>/dev/null; ls -d /opt/odoo* 2>/dev/null
psql -d odoo -c "select name,state from ir_module_module where name in ('stock','mrp','sale_management','purchase') and state='installed';"
```

Tanpa biner/DB: versi tak terbukti — tanya user versi/edisi dan jangan mengarang menu. Rujukan versi
tinggi diverifikasi hidup (`/documentation/19.0/…` → 200) tetapi belum tentu sama dengan instance.

## Pilih jalur

| Kebutuhan | Berkas |
|---|---|
| Valuasi FIFO/AVCO, reorder, putaway, rute, akurasi stok | `references/inventori.md` |
| BoM, work center, work order, MRP scheduler, scrap | `references/manufaktur.md` |
| Pipeline, quotation template, pricelist, penetapan lead | `references/sales-crm.md` |
| Uji perubahan & bukti | `references/verifikasi.md` |

## Alur kerja

1. Kumpulkan versi + edisi + modul. Modul `stock`/`mrp`/`sale_management` menentukan seluruh langkah.
2. Ubah di **database uji** lebih dulu untuk harga, penetapan, dan quotation.
3. Ikuti jalur menu berkas; satu perubahan, satu verifikasi.
4. Buktikan dari data: buka record hasil, bandingkan field, bukan dari pesan "tersimpan".
5. Operasi keluar (kirim quotation, konfirmasi order, ambil pembayaran) hanya dengan wewenang user.

## Perintah nyata

```sh
# siapkan DB uji dengan modul yang relevan (tanpa demo)
odoo-bin -c /etc/odoo/odoo.conf -d odoo_uji -i stock,mrp,sale_management \
  --without-demo=all --stop-after-init

# periksa record lewat shell, bukan lewat UI saja
odoo-bin shell -c /etc/odoo/odoo.conf -d odoo_uji --no-http <<'PY'
prod = env['product.product'].search([('default_code','=','SKU-001')], limit=1)
print(prod.display_name, prod.qty_available, prod.standard_price)
print(env['stock.warehouse.orderpoint'].search_read([('product_id','=',prod.id)], ['product_min_qty','product_max_qty','qty_multiple']))
print(env['mrp.bom'].search_count([('product_tmpl_id','=',prod.product_tmpl_id.id)]))
PY

# cek jejak stok & valuasi satu produk
psql -d odoo_uji -c "select m.reference, l.quantity, l.unit_cost from stock_move_line l join stock_move m on m.id=l.move_id where l.product_id=(select id from product_product where default_code='SKU-001') order by l.id desc limit 10;"
```

## Jebakan

- Ganti metode valuasi setelah ada transaksi → biaya historis salah; putuskan di awal.
- "Update Quantity" untuk membetulkan stok → jejak audit hilang; pakai Inventory Adjustment.
- BoM tipe Kit tidak membuat Manufacturing Order; salah tipe = tidak ada produksi.
- MRP hanya seakurat demand, lead time, dan stok; jangan janjikan angka pasti.
- Serial number per unit membebani UI; uji volume sebelum mengaktifkan.
- Multi-perusahaan: record tanpa `company_id` yang benar tidak terlihat di perusahaan target.

## Verifikasi

- Satu kasus sah + satu kasus salah (mis. reorder dengan Min > Max), status harus berbeda.
- Baca ulang record setelah simpan; bandingkan field yang diubah.
- Perubahan harga/penetapan: bandingkan quotation atau forecast sebelum vs sesudah.
- Laporkan versi, menu, dan keluaran alat; jangan ringkasan tanpa bukti.

## Rujukan

- `references/*`, `parity.csv`, `provenance.md`, `verification.md`, `tembak-out.txt`.

## Sumber

- [Odoo 18 — Inventory](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/inventory.html)
- [Odoo 18 — Manufacturing](https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/manufacturing.html)
- [Odoo 18 — Sales](https://www.odoo.com/documentation/18.0/applications/sales/sales.html)
- [Odoo 18 — CLI reference](https://www.odoo.com/documentation/18.0/developer/reference/cli.html)
