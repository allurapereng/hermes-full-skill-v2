# Bukti kepemilikan akun X: BIO berubah, cache lama = tuduhan palsu

## Bukti kepemilikan akun X: BIO berubah, cache lama = tuduhan palsu

- Bio dipakai sebagai bukti (proyek menulis CA di bio). **Bio sering ditulis beberapa menit
  SETELAH rilis.** Cache profil 1 jam membuat koin berikutnya dengan handle yang sama dinilai
  dari bio LAMA -> akun asli dicap palsu. Pisahkan masa simpan: profil 1 jam, **bio 90 detik**
  (`TTL_BIO`), dan paksa segar saat memang perlu.
- Karena notif adalah potret sesaat, tambahkan **pemantau** (tugas berkala) yang mengecek ulang
  bio/twit untuk koin beberapa jam ke belakang yang belum terbukti, memperbarui DB, dan
  mengirim pesan PEMBARUAN saat CA-nya muncul.
- **Giliran pemantau WAJIB berputar.** `ORDER BY t_lihat DESC LIMIT 15` membuat 15 koin
  TERBARU diperiksa terus-menerus sementara koin yang lebih tua tak pernah tersentuh —
  koreksinya tidak pernah datang. Simpan kolom "terakhir dicek" (`x_cek_t`) dan urutkan
  `ORDER BY COALESCE(x_cek_t, 0) ASC`; tulis penanda itu **baik saat CA ketemu maupun tidak**,
  kalau tidak koin yang gagal akan menghalangi giliran berikutnya.
- Pemantau memakai **jalur pembacaan yang sama** dengan audit awal (termasuk browser
  sungguhan). Kalau pemantau cuma memakai jalur tamu, koin yang timeline-nya tertutup
  untuk tamu justru yang TIDAK PERNAH dikoreksi — padahal itu yang paling butuh.
- **Handle launchpad bisa menempelkan CA koin LAIN, bahkan placeholder `CA:...`.** Uji
  sungguhan: @sharepadfun sempat memuat CA koin yang diperiksa, lalu diganti `CA:...`.
  Karena itu hasil cek harus TRI-state (True/False/None="tak terbaca") dan notif menuliskannya
  apa adanya — jangan menyimpulkan "palsu" dari data yang berubah-ubah.
- Redaksi yang diminta operator: kalau handle/domain sudah dipakai CA lain, cukup tulis
  **"dipakai N CA lain"** — JANGAN menuliskan daftar alamat CA-nya di notifikasi.

