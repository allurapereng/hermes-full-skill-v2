## Halaman status pembeli harus membaca hasil NYATA

Jangan pernah menampilkan "Pembayaran berhasil" statis di halaman kembali — itu bohong kalau
transaksinya ditolak. Pola yang dipakai `/root/edu`:

1. Sisipkan kode link ke token: `transactionRequest.order.invoiceNumber = <kode>`.
   **`order` DITERIMA di `getHostedPaymentPageRequest`** walau ditolak di
   `createTransactionRequest` — sudah diuji (token terbit, `I00001`).
2. Authorize.Net mengirim **Silent Post** (POST form-urlencoded `x_*`) setiap transaksi selesai;
   `x_invoice_num` membawa kode link tadi.
3. `GET /bayar/<kode>` → token → auto-POST ke hosted page.
   `GET /selesai/<kode>` → JS polling `/api/status/<kode>` → tampilkan label sebenarnya
   (DISETUJUI / DITOLAK bank / AVS / CVV / DITAHAN) + nominal, 4 digit kartu, trans id.

**Silent Post adalah satu-satunya jalur** yang membawa kode tolakan + AVS/CVV ke merchant;
email Authorize.Net hanya struk untuk transaksi yang disetujui. Tanpa Silent Post, halaman
status harus jujur menulis "menunggu konfirmasi" (jangan mengarang sukses).

`getTransactionListRequest` TIDAK bisa dipakai untuk ini: wajib `batchId` (E00013) dan
menolak `searchCriteria` (E00003). Jadi jangan andalkan polling API untuk status.

