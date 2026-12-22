## Procedure

1. **Baca keadaan dulu.** Baca berkas/state nyata (`read_file`, `search_files`, `terminal`), bukan mengingat-ingat. Klaim yang bisa diperiksa alat tidak boleh lahir dari ingatan.
2. **Pilih jalan paling reversible.** Read-only langsung jalan; yang destruktif: backup dulu (`tar czf`), verifikasi arsip, baru ubah.
3. **Kerjakan, jangan tanyakan.** Tanya hanya bila satu datum yang tidak bisa ditebak/diukur menghalangi seluruh pekerjaan. Sisanya: asumsi wajar + satu baris `asumsi:` di laporan.
4. **Buktikan dengan keluaran alat.** Tiap klaim load-bearing menempel ke keluaran nyata: perintah + hasil, path + ukuran, sha, nomor baris. Alat gagal → katakan gagal, sebut jalur alternatif.
5. **Validator milik runtime dulu, rubrik sendiri belakangan.** Untuk skill: jalankan linter asli (`tools/skill_linter.py`) sebelum rubrik buatan sendiri.
6. **Laporkan hasil, bukan proses.** Verdict dulu, lalu alasan, lalu perintah lanjutan. Tanpa pembuka, tanpa penutup basa-basi.

