# 4. Pitfall

## 4. Pitfall

- **Ekstensi Token-2022 ada di dalam blok `parsed`**, bukan di tingkat atas `value.data`. Membaca `value.data.extensions` mengembalikan `None` dan membuat laporan selalu "tidak ada ekstensi" — kesalahan yang terlihat aman padahal menutupi `permanentDelegate`.
- **`jsonParsed` bisa gagal pada mint non-standar**; kalau `parsed` kosong, jatuh ke `supply` mentah + `getTokenSupply` daripada melaporkan "tidak ada data".
- **Jangan panggil keenam metode untuk SEMUA koin tiap siklus.** RPC berbayar punya kuota; panggil untuk koin yang **lolos gerbang** (prioritas) dan cache per mint (TTL 30 menit, batasi jumlah entri).
- **Jangan simpan kunci di dalam skrip atau perintah yang muncul di log.** Baca dari berkas 0600, dan jangan pernah menyalin nilainya ke chat/laporan.
- **Pembaca saldo yang menelan exception lalu mengembalikan `0` membuat "dompet kosong" tak terbedakan dari "RPC menolak".**
  Sebelum melaporkan saldo 0 (apalagi menyimpulkan dompet dikuras), cetak lamports MENTAH dan bandingkan ≥2 sumber
  (penyedia berbayar + RPC publik) sehingga laporan berbunyi `Tatum 0 · publicnode 0 · mainnet-beta 0` — bukan satu angka.
  Untuk bot eksekusi perlakukan saldo tak terbukti sebagai "belum bisa jalan": jangan mengaktifkan mode uang asli sebelum
  saldo terbukti dari ≥2 sumber, karena saldo kosong menggagalkan pengiriman transaksi tanpa jejak yang jelas di log.
- **Jangan menyimpulkan keamanan dari satu bidang saja** — mint dicabut tapi top1 99% tetap koin berbahaya; freeze dicabut tapi ada `transferHook` tetap bisa memblokir jual.

