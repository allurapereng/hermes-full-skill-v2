# Verifikasi

Uji di database uji, lalu buktikan dari record, bukan dari pesan sukses.

## Gerbang minimum

1. Versi/edisi/modul tercatat; menu yang disebut benar-benar ada di layar user.
2. Kasus sah jalan; kasus salah memberi status berbeda (mis. `Min Qty` > `Max Qty` → tak ada
   reorder; BoM `Kit` → tak ada MO; produk tanpa stok → MRP `Replenish`).
3. Baca ulang record dan bandingkan field yang diubah (valuasi, lokasi putaway, stage, pricelist).
4. Perubahan harga/discount: bandingkan quotation atau forecast sebelum vs sesudah.
5. Hapus/arsip: pastikan record benar-benar hilang atau berpindah status.

## Bukti yang dikutip

Sebut versi, jalur menu, dan keluaran alat (record id boleh). Jangan menutup dengan ringkasan tanpa
angka atau tanpa record yang dibaca ulang.

## Batas

- MRP dan forecast adalah saran; akurasinya bergantung demand, lead time, dan stok nyata.
- Fitur Enterprise bervariasi; jangan menyimpulkan dari nama menu di dokumentasi saja.
