# Manufaktur

Aktifkan `Work Orders` di Manufacturing Settings bila butuh routing dan pencatatan waktu.
BoM tipe: `Manufacture This Product` (membuat MO), `Kit` (dikirim terpisah, tanpa MO),
`Subcontracting` (komponen ke pihak ketiga).

## BoM

Manufacturing → Products → Bills of Materials → New: produk, tipe, kuantitas per BoM, komponen
(kuantitas + unit), operasi (operasi + work center + durasi, butuh Work Orders).

## Work center

Manufacturing → Configuration → Work Centers → New: jam kerja, `Time Efficiency` (faktor durasi —
periksa cara hitungnya di versi terpasang), `Capacity`, target OEE, biaya/jam.

## MRP

Scheduler berjalan harian lewat cron; picu manual di Inventory → Operations → Replenishment →
Run Scheduler (sebagian versi: Manufacturing → Planning → Replenishment). Pesan yang muncul:
`Replenish` (di bawah minimum), `Reschedule` (tanggal bentrok), `Cancel` (demand hilang).

MRP hanya menyusun kebutuhan dari demand + lead time + stok; hasilnya saran, bukan jaminan
ketersediaan.

## Praktik

- Lead time vendor + security lead time di komponen agar PO dijadwalkan lebih awal.
- BoM varian lewat atribut produk (warna/ukuran/tegangan), bukan BoM ganda.
- Scrap Order untuk komponen cacat saat produksi.
- Jangan buat PO manual untuk item yang dikelola MRP; timpa saran hanya dengan alasan.

## Jebakan
- Kit disangka Manufacture → tidak ada MO.
- Operasi tanpa Work Orders aktif → tab Operations hilang.
- Subcontracting punya langkah receipt dan valuasi tambahan.
- Maintenance/PLM/Quality aplikasi terpisah; jangan janjikan fiturnya.
