## Otomatisasi yang tidak boleh mati

- Skrip sekali-jalan WAJIB dibungkus loop (`while true; do …; sleep N; done`) sebelum masuk PM2; skrip yang selesai
  sendiri akan berstatus `errored` dan berhenti diam-diam.
- Pasang penjaga terpisah yang memeriksa daftar mesin kritis tiap beberapa menit dan menyalakan ulang yang mati
  (`jaga-auto`), lalu `pm2 save` supaya tahan reboot.
- Status PM2 `online` BUKAN bukti kerja: buktinya baris baru di ledger/log dengan timestamp segar.
- **Saklar berhenti berkas (`*-STOP`) untuk tiap mesin**; jangan andalkan mematikan proses saja.
- **Pembaca saldo gas harus mencoba beberapa RPC dan hanya menerima nilai > 0.** Satu endpoint gagal → fungsi balik 0 → loop menyimpulkan "gas habis" dan tidur 10 menit padahal saldo ada. Jeda saat gas dianggap kurang dipendekkan (60 dtk), bukan 600.
- **Uji sehat RPC dengan `eth_call`, bukan `eth_blockNumber`.** Penyedia bisa menjawab blok tapi menolak panggilan (`-32000 The method eth_call is not supported`); endpoint seperti itu meloloskan uji lalu mematikan semua gerbang secara senyap. Saring dengan satu `cast call` nyata.
- **Nol kandidat pada sapuan penuh itu HASIL, bukan kerusakan.** Sapuan ribuan token bisa menghasilkan ratusan pool hidup dan tetap nol pasangan yang net; jangan melonggarkan gerbang hanya supaya "ada yang ditembak" — pelonggaran tanpa dasar hanya membakar fee.

