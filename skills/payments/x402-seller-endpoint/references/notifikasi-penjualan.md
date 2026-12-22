# Notifikasi penjualan (setiap pembelian)

Tujuan: setiap pembelian sekecil apa pun masuk Telegram dengan produk, harga, wallet pembeli, dan tautan tx.

## Sumber data

Endpoint corong sisi-server yang mengembalikan N baris terakhir `jenis=bayar` (dilindungi header kunci internal).
Baris memuat `ts`, `rute`, `payer`, `tx`. Jika endpoint dibatasi, jangan membaca berkas log mentah lewat MCP yang
memotong isi — pakai endpoint rekap atau endpoint baris-terakhir.

## Aturan yang wajib

1. **Dedup per hash tx** disimpan di state; aman walau proses restart.
2. **Simpan state setiap transaksi**, bukan sekali per putaran. Kalau state hilang, notifier mengirim ulang
   seluruh backlog (ratusan pesan) ke chat.
3. **Backlog besar = satu ringkasan**: bila transaksi baru > 12, kirim satu pesan "N pembelian tercatat" lalu
   tandai semuanya; jangan kirim ratusan pesan.
4. **Mode benih** (`--benih`): tandai semua transaksi lama tanpa mengirim — dipakai setiap kali state baru/terhapus.
5. **Label dompet**: masukkan SEMUA dompet milik penjual (penjual, uji, penyemai) ke daftar MILIK KITA; tanpa itu
   pembayaran uji sendiri tampil sebagai pembeli asli dan merusak statistik.
6. Kunci internal dibaca dari lokasi yang benar (mis. `/etc/x402/inside.key`) dengan fallback ke lokasi lama.
   Kunci usang = balasan HTML 403 → `JSONDecodeError` setiap putaran tanpa pesan jelas.
7. Ringkasan berkala (mis. 6 jam): jumlah pembelian luar, nilai USDC, produk aktif.

## Pitfall

- Jangan mematikan notifier lewat pola nama di shell yang cmdline-nya memuat pola itu — shell ikut terbunuh.
  Matikan lewat PID eksplisit atau pemindaian `/proc` di Python.
- Status "online" PM2 bukan bukti kerja; buktinya baris log baru dan pesan `kirim=True`.
