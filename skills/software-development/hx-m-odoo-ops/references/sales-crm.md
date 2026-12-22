# Sales & CRM

Konfirmasi versi/edisi: fitur dan menu berbeda; prosentase di bawah contoh bisnis, bukan ramalan.

## Pipeline

CRM → Configuration → Stages → New. Urutan lazim: New Lead (10%), Qualified (25%), Proposal (50%),
Negotiation (75%), Won (`is_won`), Lost (tombol Mark as Lost). Stage percentage hanya ilustrasi —
Odoo 19 selalu menilai prediktif; mengedit probabilitas manual mematikan pembaruan otomatis untuk
oportunitas itu, ikon AI mengembalikannya.

## Quotation template

Sales → Configuration → Quotation Templates → New (butuh modul Sales Management): masa berlaku,
baris wajib/opsional, tanda tangan online, deposit. Template menstandarkan penawaran dan memangkas
waktu quoting.

## Pricelist bertingkat

Aktifkan Pricelists di Sales Settings, lalu Sales → Configuration → Pricelists → New: mata uang,
kebijakan diskon, aturan (semua produk, diskon 15%, min qty 1). Pasang di tab Sales & Purchase
pelanggan. Jangan menambal harga di baris quotation.

## Penetapan lead

Pakai Sales Teams dengan target pendapatan; aturan berbasis tim/anggota. Uji aturan yang tumpang
tindih sebelum mengaktifkan penetapan berulang, dan konfirmasi field geografis yang tersedia.

## Praktik

- Lost Reasons untuk data coaching.
- Expected Revenue + Closing Date di setiap oportunitas agar forecast bermakna.
- Jangan lewati oportunitas langsung ke invoice; analitik pipeline putus.
- Sequence email bukan bawaan CRM — pakai Email Marketing/Marketing Automation.
- Komisi ada di Odoo 19; cek edisi/modul sebelum menyebut pengembangan khusus.

## Jebakan

- Mengedit harga baris quotation = data kotor; perbaiki pricelist.
- Quotation template opsional butuh `sale_management`, tidak ada di `sale` dasar.
- Kirim quotation/konfirmasi order hanya dengan wewenang user.
