# Hapus akun (fakta sistem, terbukti 2026-11-25)

## Hapus akun (fakta sistem, terbukti 2026-11-25)

- `POST /api/account-deletion/start` hanya lewat **sesi web pemilik**; API key ditolak ("an API key cannot start an account's deletion").
- Selama akun punya entri di kompetisi yang belum tutup, server menolak: `409 deletion_refused / running_competition` — "write to us again once it has finished".
- **Tidak ada cara menarik entri**: `DELETE /api/submissions/<id>` = 404; `DELETE /api/competitions/<slug>/final-entry` hanya menghapus final pick (`changed:false`). Jangan menjanjikan "tarik entri lalu hapus".
- Batas 3 tautan hapus per jam (429 setelahnya).
- Login web tanpa ekstensi: suntik **Wallet Standard** (`wallet-standard:register-wallet` + `solana:signMessage`) dan kembalikan `signature` sebagai **Uint8Array**, bukan base58 — itu yang membuat verifikasi lolos. Halaman: `/profile` → tab **Identity** → Delete account.
- Akun kedua tidak boleh dibuat sebelum akun lama terhapus (RULES baris 19: semua akun yang dipakai didiskualifikasi).

