## Batas keras (baca sebelum menulis kode)

- **Bangun hanya untuk akun merchant MILIK operator.** Kredensial disimpan di file mode 600,
  tidak pernah dicetak ke chat, dan tidak pernah dipakai menembak sistem pihak lain.
- **Tolak** (dan tawarkan versi sah): menyapu `LinkId`/link checkout merchant lain, meniru
  tampilan merchant orang, menguji nomor kartu yang bukan milik operator, atau mengklasifikasi
  kartu "hidup/mati" untuk kartu pihak ketiga. Semua itu carding, bukan QA pembayaran.
- **Sandbox tidak bisa memvalidasi kartu nyata.** Sandbox mencocokkan nomor uji yang sudah
  ditentukan; kartu asli ditolak karena bukan nomor uji, bukan karena kartunya mati.
- **"Decline AVS" bukan indikator kartu hidup.** AVS hanya membandingkan alamat penagihan;
  kartu mati/blokir/limit habis juga decline. Untuk kartu sendiri: aplikasi bank penerbit,
  call center di belakang kartu, atau akun merchant sendiri + nominal kecil lalu void.
- Simpan **4 digit terakhir** saja di log; nomor kartu penuh tidak boleh masuk DB/berkas.

