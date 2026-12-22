## Memilih task: peluang dulu, hadiah belakangan

Hadiah besar tidak berarti peluang. Tiga angka yang menentukan sebelum sesi dibuka:

- **Gerbang kosong**: `identity == []` **dan** `verifiedBy == []` **dan** `trackRecord` kosong = bisa langsung submit. `trackRecord` berisi `minCompletedJobs`/rating = butuh riwayat, lewati bila akun belum punya.
- **`submissionCount`**: task menarik bisa memuat ratusan kiriman untuk satu pemenang (terukur 310 untuk hadiah $10). Task ber-`first N valid entries` (mis. $2 untuk 5 entri) jauh lebih baik walau nominalnya kecil — semuanya dibayar.
- **Satuan `reward`**: bilangan bulat 6 desimal USDC (`5_000_000` = $5), bukan dolar.

Saat mengerjakan task yang sudah pernah disentuh: periksa dulu isi folder kerja — bisa sudah ada artefak lengkap dari sesi sebelumnya. **Jangan menimpa zip yang sha-nya sudah tercatat di `SUBMI.txt`/`SUBMISSION.md`**; kirim berkas baru dengan nama berbeda, atau kirim markdown mandiri yang memuat seluruh kode inline.

