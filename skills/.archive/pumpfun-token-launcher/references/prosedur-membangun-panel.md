## Prosedur membangun panel

1. **Proyek mandiri**: `/root/<nama>/` + venv sendiri + `run.sh` + PM2 + proksi
   `/nama/` di panel induk 8080 (lihat `live-web-dashboard`). Jangan gabung ke
   panel/bot lain kecuali diminta.
2. **Dompet**: `solders.Keypair()` asli, simpan base58 + alamat + label, mode 0600.
   Tampilkan saldo dari RPC (`getBalance`). Hapus dompet hanya kalau saldo ~0.
3. **Metadata**: tulis JSON `{name, symbol, description, image, twitter, website,
   telegram, createdOn, showName}` ke berkas publik `meta/<mint>.json`, dan pakai
   URL itu sebagai `uri` di transaksi. **Nama berkas harus mint yang benar** — buat
   `Keypair` mint DULU, tulis metadata, baru bangun transaksi; kalau URI menunjuk
   berkas lain, indexer membaca metadata kosong.
4. **Deploy**: `Message.new_with_blockhash([ix_prioritas, ix_create], payer, bh)` →
   `Transaction.sign([payer, mint], bh)`. Jalankan `simulateTransaction` dulu;
   kalau `err` kosong baru `sendTransaction` + polling `getSignatureStatuses`.
5. **Beli/jual**: Jupiter (`/swap/v1/quote` → `/swap/v1/swap`) dengan dompet dev.
   Pump/dump = beberapa panggilan berurutan dengan jeda dari setelan; langkah
   terakhir dump menjual seluruh sisa saldo token.
6. **Verifikasi**: login, buat dompet, unggah logo, `meta/<mint>.json` balas 200
   `application/json`, dan simulasi deploy berhenti di `insufficient lamports`
   (bukan `invalid instruction data`).

