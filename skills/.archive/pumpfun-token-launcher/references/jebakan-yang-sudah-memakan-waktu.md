## Jebakan yang sudah memakan waktu

- **`AccountMeta(pubkey, is_signer, is_writable)` — SIGNER dulu, baru WRITABLE.**
  Tertukar (mis. `AccountMeta(kurva, True, False)` untuk akun writable non-signer)
  membuat pesan meminta 5 tanda tangan dan `Transaction.sign([payer, mint])` gagal
  `SignerError: not enough signers`. Cek `msg.header.num_required_signatures == 2`
  sebelum menandatangani.
- **`simulateTransaction` dengan dompet kosong selalu `AccountNotFound`** — bukan
  tanda instruksi salah. Buktikan dengan kontrol: transfer 1 lamport dari dompet
  kosong juga `AccountNotFound`, sedangkan dari dompet berisi programnya benar-benar
  jalan. Untuk membuktikan instruksi `create` sah tanpa membelanjakan SOL, simulasi
  memakai dompet berisi sebagai PAYER (hanya simulasi, tidak dikirim); hasil yang
  diharapkan berhenti di `insufficient lamports` saat Metaplex menagih sewa.
- **Sewa metadata = 13.733.800 lamports** (+ sewa mint ±1,5 juta). Saldo 0,007 SOL
  tidak cukup; jangan menjanjikan deploy berhasil tanpa mengecek saldo.
- **API pump.fun menolak IP datacenter** (`frontend-api.pump.fun` → 403 untuk
  `/api/ipfs` dan `/coins/latest`). Jangan bangun alur yang bergantung pada API itu.
  Unggah gambar ke penyimpanan sementara (litterbox/uguu) memang jalan tapi
  kedaluwarsa (72 jam / 3 jam) — token akan kehilangan logo. Yang permanen: host
  sendiri di panel (`/img/<berkas>`), dengan catatan URL-nya `http` sehingga
  frontend pump.fun bisa menolak menampilkannya (on-chain tetap sah). Sediakan
  kolom “URL logo (https)” untuk operator yang ingin logo tampil di pump.fun.
- **Jupiter butuh 10–60 detik untuk mengindeks mint baru.** Tombol dev-beli yang
  ditekan langsung setelah deploy bisa gagal `no route`. Beri tahu operator, dan
  ulangi quote beberapa kali sebelum menyatakan gagal.
- **Jangan pakai `pkill -f <pola>`** untuk mematikan panel (bisa membunuh shell
  sendiri); pakai `pm2 restart <nama>` atau PID dari `ss -ltnp`.

