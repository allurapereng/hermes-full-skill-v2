# Pitfalls (semuanya pernah menggigit)

## Pitfalls (semuanya pernah menggigit)
- **Berkas `kerja/` wajib dihapus setelah diserahkan** ke folder agen, dan berkas `<agen>/masuk/` dihapus setelah
  dijawab. Kalau tidak, `/status` selamanya memperlihatkan antrean macet padahal semua tugas selesai — dan orang
  mengejar bug yang tidak ada.
- **Pertahankan medan `dari` aslinya** saat menulis balasan. Kalau balasan dicap `dari=<agen>`, aturan "jangan
  mengabari tugas yang berasal dari agen itu sendiri" jadi salah sasaran dan hasil penting tak pernah sampai ke chat.
- **Notifikasi hanya untuk tugas yang berasal dari luar agen tujuan.** Tugas yang dikirim agen A lalu dijawab agen A
  tidak perlu dikabarkan — kalau dikabarkan, dua agen saling memantulkan pesan tanpa henti.
- **Jangan menjanjikan "panggil Hermes lewat serve lokal" sebelum diuji.** Gateway `hermes serve` (`/api/rpc`, WS
  `/api/ws?token=`) bisa menjawab 401/403 walau token di berkas token dan `settings.json` tampak sama, karena proses
  yang hidup memakai token lain. Menyinkronkannya berarti me-restart proses yang juga menjalankan sesi chat aktif —
  jangan tanpa jendela aman. Jalur yang selalu tersedia dan cepat: CLI `hermes -p <profil> -z ... --yolo` (terukur
  4 detik untuk tugas satu kata). Tulis batas ini apa adanya di laporan.
- **Timeout wajib.** Satu tugas Hermes bisa menggantung; beri batas (mis. 1200 dtk), simpan status `gagal` + alasan,
  jangan biarkan worker tunggal memblokir seluruh antrean.
- **Klaim harus `rename`, bukan "baca lalu hapus".** Dua worker/dua salinan daemon akan mengeksekusi tugas yang sama
  kalau pemeriksaan dan penghapusan dipisah. Pastikan hanya satu daemon hidup dengan membaca `ps -eo pid,etime,args`,
  jangan memakai `pkill -f` (polanya cocok dengan shell pemanggil sendiri).
- **Kunci hanya di berkas 0600**, dibaca daemon dan dibandingkan di header; jangan pernah di URL atau baris perintah
yang terlihat di `ps`.
- **Beri pagar pada input.** `ke` hanya nilai sah, `tugas` tidak boleh kosong, dan `profil` diverifikasi ada di
  `~/.hermes/profiles` sebelum dipakai — kalau tidak, galat Hermes masuk ke `hasil` sebagai teks panjang yang sulit
  dibaca sebagai kegagalan.

