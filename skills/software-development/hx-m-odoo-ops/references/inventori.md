# Inventori

Aktifkan dulu `Storage Locations` dan `Multi-Step Routes`
(Inventory → Configuration → Settings). Metode biaya diset **per kategori produk**, bukan global.

## Valuasi FIFO

Inventory → Configuration → Product Categories → Edit: `Costing Method: FIFO`,
`Inventory Valuation: Automated`, lalu isi akun stok/input/output. Otomatis butuh modul Accounting;
edisi Community tanpa itu tidak memposting jurnal.

## Reorder

Inventory → Operations → Replenishment → New: produk, lokasi `WH/Stock`, `Min Qty`, `Max Qty`,
`Multiple Qty`, rute (`Buy` bisa membuat RFQ; `Manufacture` membuat MO). Min ≥ Max = tidak ada
reorder; itu kasus salah yang mudah diuji.

## Putaway

Inventory → Configuration → Putaway Rules → New: kategori/produk → lokasi tujuan. Kosongkan produk
untuk berlaku per kategori. Saat receipt divalidasi Odoo hanya **menyarankan** tujuan; periksa
saran dan pengecualiannya.

## Rute bertahap

Warehouse → Outgoing Shipments: `Pick + Pack + Ship` membuat operasi PICK/PACK/OUT. Resepsi 2–3
langkah analog di sisi masuk (`Input` → `Quality` → `Stock`).

## Akurasi

- Lot/serial untuk barang mahal/regulasi.
- Physical Inventory tiap kuartal (Operations → Physical Inventory) untuk mengoreksi drift.
- Scrap Order untuk barang rusak, bukan adjustment.

## Jebakan
- Ganti FIFO ↔ AVCO setelah transaksi = biaya historis salah.
- "Update Quantity" tidak berjejak; adjustment berjejak.
- Campur kategori beda metode di satu bin tanpa paham dampak valuasi.
- Transfer antar gudang punya transit dan tagihan antarperseroan yang tak tercakup.
- Putaway tidak menghapus salah taruh; verifikasi manual tetap.
