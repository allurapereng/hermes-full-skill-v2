## Alur multi-langkah yang berubah antar sesi: jangan pakai kode/state lama
- Setelah proxy/IP berubah, situs bisa menyajikan langkah BERBEDA (mis. form signup berubah jadi form login).
  Skrip yang melompat langsung ke langkah berikutnya akan mengirim nilai KEDALUWARSA (kode OTP lama) dan
  mendapat pesan generik seperti "Check what you entered and try again" — yang mudah salah dibaca sebagai
  penolakan IP.
- Aturan: sebelum memakai nilai apa pun dari email/langkah sebelumnya, pastikan langkah awalnya benar-benar
  dijalankan ulang di sesi itu (isi field → klik → baru ambil kode BARU). Ambil kode dari pesan TERBARU
  (`sort by timestamp desc`), bukan pesan pertama yang cocok.
- Bedakan tiga kegagalan yang mirip: (a) penolakan kelas IP (pesan kebijakan, tanpa field), (b) alur berubah
  (halaman lain muncul), (c) nilai kedaluwarsa (field terisi lalu ditolak). Obatnya berbeda.

