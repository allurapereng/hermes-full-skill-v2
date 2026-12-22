# 9) Siklus hidup akun (ganti wallet, buang akun lama)

## 9) Siklus hidup akun (ganti wallet, buang akun lama)

Akun make.fun = wallet. Sebelum mengubah apa pun soal akun, hafalkan tiga pembatas yang dibuktikan server:

1. **API key TIDAK boleh melakukan perubahan akun sensitif** (set email, username, hapus akun). Server balas
   `403 step_up_required` / `"an API key cannot start an account's deletion"`. Perubahan hanya lewat sesi web
   pemilik, dengan **tanda tangan wallet** yang terdaftar di akun itu.
2. **Step-up**: ambil `step_up.ticket` dari body 403 → `POST /api/me/step-up {ticket, wallet}` → tanda tangani
   field `message` dengan kunci wallet akun → ulangi request semula dengan header `X-Step-Up: <id>.<signature>`.
   Tanpa header itu perubahan tidak pernah tersimpan walau signing sukses.
3. **Hapus akun ditolak selama akun punya entri di kompetisi yang belum selesai** — `409 deletion_refused`
   dengan `refusals[].code = running_competition` + daftar slug. Cek `deadline` tiap slug itu dulu: tanggal
   terakhir = tanggal paling awal akun bisa dihapus. Batas lain: tautan hapus hanya **3×/jam** (`429`).

Konsekuensi operasionalnya: **jangan pernah mendaftarkan akun kedua** untuk "mulai dari nol" — RULES
mendiskualifikasi semua akun yang dipakai. Urutan sah: hapus dulu, baru daftar akun baru dengan wallet baru.
Dan hapus **tidak bisa dipercepat**: tidak ada cara menarik entri — `DELETE /api/submissions/<id>` = 404,
dan `DELETE /api/competitions/<slug>/final-entry` hanya mengosongkan *final pick* (`changed:false`) sehingga
entri tetap dihitung berjalan. Jadi tanggal paling awal = deadline terakhir di antara semua bounty yang masih
memuat entri akun itu. Riwayat `failed` tidak menurunkan penilaian (Force_Last menilai entri terakhir),
soal "jejak gagal" bukan alasan teknis untuk pindah akun.

Login web tanpa ekstensi wallet (wallet-milik-sendiri, bukan pencurian kunci): daftarkan provider lewat
**Wallet Standard** (`wallet-standard:register-wallet`), `publicKey` harus **byte asli** pubkey, dan
`solana:signMessage` wajib mengembalikan `signature` sebagai **Uint8Array** — string base58 menghasilkan
*"The sign-in did not finish"*. Resep lengkap (endpoint, urutan, pitfall, pemantau hapus otomatis):
`references/akun-dan-login-wallet.md`.

