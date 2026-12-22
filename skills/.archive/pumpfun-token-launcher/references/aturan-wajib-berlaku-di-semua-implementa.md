## Aturan wajib (berlaku di semua implementasi)

1. **Mode UJI adalah bawaan.** Saklar `mode` = `uji` | `asli`. Di `uji`, tombol
   deploy/beli/jual hanya menyimulasikan dan tidak mengirim transaksi. Operator
   harus menyalakan `asli` sendiri, dengan konfirmasi di layar.
2. **Kunci privat tidak pernah meninggalkan server.** Simpan di `<proyek>/data/dompet/`
   mode 0600 (folder 0700). Panel hanya menampilkan alamat publik. Ekspor kunci
   hanya lewat alat terminal (`alat.py kunci <alamat>`), jangan pernah endpoint HTTP.
   Jangan menaruh folder data di dalam `static_folder` Flask — berkas di sana
   disajikan apa adanya ke browser.
3. **Sebut biaya nyata sebelum operator menekan deploy.** Satu deploy = sewa mint
   + sewa metadata Metaplex + fee; siapkan **≥0,02 SOL**. Kalau saldo kurang,
   program berhenti dengan `insufficient lamports` — itu bukan bug panel.
4. **Jangan men-deploy token sungguhan saat membangun/menguji.** Verifikasi cukup
   dengan `simulateTransaction` (nol biaya). Deploy nyata hanya atas perintah eksplisit.

