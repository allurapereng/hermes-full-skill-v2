## 13. DIAGNOSA: SEBUTKAN SEBAB, BUKAN TERSANGKA

Saat operator menolak satu tersangka ("jangan salahkan CPU", "bukan RAM", "bukan koneksi"), jangan membela
pilihan lama dan jangan pindah ke tebakan lain. Jawab dengan **rantai sebab–akibat**: tersangka itu ditulis sebagai
**AKIBAT** yang terukur, lalu 3–5 **mekanisme di depannya** yang bisa diubah, masing-masing dengan perintah
pemeriksaan.

- **Angka dulu, tuduhan kemudian.** Tiap mekanisme wajib disertai hasil ukur pada giliran itu (mis. `mangle 40 ·
  aktif 0 · change-mss 0`, `rule port 53 = 0`, `udp-timeout 4s`, `742 queue simple`). Diagnosis tanpa angka = opini,
  dan operator akan meminta periksa ulang.
- **Urutkan dari dampak terbesar**, bukan dari yang paling mudah diperbaiki, dan nyatakan mekanismenya satu baris
  (gejala apa yang ditimbulkannya di sisi pengguna).
- **Obat ditulis sebagai perintah siap-tempel + rollback**, dan yang pertama harus satu baris berdampak besar yang
  tidak mengganggu apa pun — supaya operator bisa menguji diagnosisnya sendiri sebelum menyetujui sisanya.
- **Jangan menyalahkan hal yang tidak bisa diubah operator** ("CPU-nya lemah", "ISP-nya jelek") sebagai penutup.
  Kalau memang batas keras, sebut sebagai konsekuensi setelah mekanisme yang bisa diubah habis dibahas.

