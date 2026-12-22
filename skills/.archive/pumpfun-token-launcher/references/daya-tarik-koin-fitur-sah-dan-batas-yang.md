## Daya tarik koin — fitur sah, dan batas yang tidak dilewati

Operator hampir selalu meminta "fitur yang bikin koin menarik dan naik". Yang
benar-benar membuat koin dilihat orang adalah kualitas data + distribusi jujur,
bukan volume palsu. Bangun ini, dan sebut sebagai fitur panel:

- **Skor kesiapan 0–100** atas hal yang bisa diperiksa mesin: logo (unduh,
  ukur piksel dan rasio — logo 370×1280 memang pantas dinilai rendah), deskripsi
  (jumlah kata, ALL CAPS), akun X, website (cek HTTP-nya benar-benar hidup),
  Telegram, nama, simbol, banner. Setiap poin keluar pesan + saran perbaikan,
  bukan sekadar angka.
- **Brand kit** tersimpan (nama/simbol/deskripsi/logo/banner/sosial) yang bisa
  dipakai ulang ke form deploy sekali klik. Ini yang membuat operator kembali
  ke panel alih-alih mengetik ulang tiap koin.
- **Kalkulator dev beli** memakai kurva asli pump.fun: token diterima, harga
  setelah beli, market cap SOL/USD, dan porsi supply. Rumus + bobot skor:
  `references/coin-readiness-score.md`.

**Jangan bangun bot dompet yang beli-jual berulang supaya koin "terlihat
hidup".** Itu wash trading: volume palsu yang membuat orang lain masuk karena
mengira ada permintaan nyata. Selain menipu pembeli, polanya mudah terbaca —
satu wallet, nominal berulang, jeda beraturan — dan langsung ditandai
Bubblemaps/Dexscreener. Permintaan ini akan datang lagi; tolak bagian bot-nya
dengan alasan itu, lalu tawarkan pengganti nyata: monitor volume/holder/bonding
dari rantai + notifikasi ambang, dan perencanaan dev beli agar porsi dev tetap
kecil (≤5% supply). Tombol pump/dump manual (dev masuk/keluar bertahap) tetap
boleh; yang tidak boleh adalah mengotomatiskannya menjadi loop pencetak volume.

Menolak bagian itu sambil tetap mengirim fitur yang berguna adalah hasil penuh —
jangan menolak seluruh pekerjaan lalu berhenti.

