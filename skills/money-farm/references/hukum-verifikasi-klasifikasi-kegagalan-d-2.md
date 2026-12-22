# lanjutan

   supaya urutan tidak jatuh ke urutan berkas. Saring juga **biaya masuk** (`entryFeeUsd`) dan **kewajiban
   mendanai board sendiri** — dua hal itu hanya membakar sesi build. Susun prioritas dengan skrip tetap
   (di VPS ini `seleksi_5.py` → `SELEKSI-5.json`, penilai akhir `pilih_final.py` → `FINAL-5.json` +
   `CADANGAN-5.json`), bukan dari kesan.

14. **Angka yang dilaporkan wajib menyebut SUMBERNYA — dan kuota/status adalah milik server**: jangan pernah
   menurunkan pemakaian kuota dari hitungan lokal. Penghitung yang memakai nilai default (`d.get("kapan",
   time.time())`) menghitung semua baris lama sebagai "hari ini" dan melahirkan laporan palsu (pernah "69 entri
   tercapai" padahal batas 5 dan isi antrean 5). Aturannya: (a) baca batas dari dokumen resmi board
   (kutip kalimatnya), (b) tandai "habis" hanya bila server mengatakannya, simpan teks server itu sebagai bukti,
   (c) setiap angka di laporan diberi label `(server)` atau `(lokal)`, (d) kalau dua sumber berbeda, sumber
   server menang. Sama untuk status entri/submission: ledger lokal mencatat PENGIRIMAN, server mencatat HASIL.

15. **Satu berkas antrean = satu penulis.** Begitu lebih dari satu proses menulis state/antrean yang sama
   (pemilih, pengulang, pengirim, mesin build), tulisan terakhir menang dan entri yang baru lolos gate bisa
   **hilang tanpa error** — antrean tampak normal, isinya berkurang. Wajib: satu modul penulis
   (`flock` + tulis `*.tmp` + `os.replace`), semua proses memanggilnya, dan setelah menyimpan **baca ulang
   untuk memastikan entri itu benar-benar ada** sebelum melapor "masuk antrean". Setelah menambal modul
   penulis, **restart semua proses yang memakainya** — PM2 tetap menjalankan kode lama sampai di-restart, jadi
   perbaikan bisa tampak "tidak berpengaruh".

16. **Notifikasi kegagalan wajib membawa sebab + satu tindakan, bukan daftar mentah.** Notif berbentuk
   `❌ GAGAL — judul / id / [nama gate]` × 26 baris tidak bisa ditindaklanjuti. Bentuk yang benar: baca field
   `error` dari server, **kelompokkan per kelas**, tampilkan **satu** teks galat sebagai bukti, lalu satu
   tindakan per kelas, plus jumlah total vs yang tercatat. Simpan riwayat append-only per kelas supaya tren
   bisa dibaca. Notif yang hanya mengulang status akan diabaikan — dan kegagalan yang tidak terbaca sebagai
   penyebab akan berulang persis sama di putaran berikutnya.

17. **Slot kuota bisa dipesan untuk board yang belum buka.** Kalau board membuka bertahap (banyak bounty
   `opensAt` ke depan) sementara kuota harian terbatas, jangan isi kuota dengan board murah yang sudah buka —
   saring yang **hadiahnya besar dan pesaingnya nol**, lalu jadwalkan produksi: pekerja yang memantau `opensAt`
   dan membangun entri ~2 menit setelah jam buka, sehingga entri masuk saat pesaing masih nol. Konsekuensinya:
   antrean boleh berisi **kurang dari kuota** (jangan paksa 5 kalau baru 2 yang siap); pengisi slot menyusul
   otomatis. Resiko yang harus dijaga: pekerja ini juga punya saklar berhenti dan state per-slug supaya tidak
   membangun dua kali.


