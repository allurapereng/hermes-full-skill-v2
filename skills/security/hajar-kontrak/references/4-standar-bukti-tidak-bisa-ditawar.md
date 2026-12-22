## 4. Standar bukti (tidak bisa ditawar)
- Setiap klaim wajib: `file:line`, mekanisme, dan **PoC yang lulus** (`forge test --match-test POC_...`) atau angka terukur (wei/token, gas, selisih saldo).
- Wajib **kontrol negatif** se-kelas (tanpa kondisi penyerang → tidak terjadi).
- Uji 3× berturut deterministik; tanpa flake.
- **Fixture signature di test repo bisa USANG.** Kalau suite bawaan gagal dengan
  `ETHRESHOLD_TOO_LOW`/`abort 10010` pada jalur withdraw, itu artefak test, bukan bug — cetak digest dari
  dalam test, tandatangani ulang di luar (resep: `references/move-sui-poc.md`), lalu jalankan ulang.
  Jangan pernah menyimpulkan "kontrak aman" atau "kontrak rusak" dari suite yang gagal karena fixture.
- Verifikasi signature sendiri dengan public key **sebelum** ditempel ke test; kalau tidak, kegagalan test
  ambigu antara signature salah dan bug nyata.
- Severity mengikuti framework program + dampak nyata, bukan perasaan.
- Bila sumber terverifikasi berbeda dari repo: pakai kode **ter-deploy** (Sourcify/Blockscout/Etherscan) dan sebut alamat implementasinya.

