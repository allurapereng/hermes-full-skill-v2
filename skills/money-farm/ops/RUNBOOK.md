# RUNBOOK GANGGUAN

- **CAPTCHA:** pause, simpan cookie, minta owner sekali; kalau berulang turunkan feasibilitas otomasi.
- **Ban / suspend:** hentikan, baca alasan, ajukan banding 1× dengan bahasa sopan; jangan buka akun baru sebelum jelas.
- **Session expired:** re-login, cek kelengkapan profil; 2× gagal → eskalasi.
- **Rate limit:** backoff 30 s → 2 m → 10 m; setelah 3× berhenti sehari.
- **Gas melonjak:** tunda transaksi berbiaya, kerjakan yang gratis.
- **Tx gagal/loop:** cek nonce & saldo, jangan retry buta, catat biaya yang sudah hangus.
- **Halaman berubah:** update kartu, turunkan tier, lapor owner sebelum lanjut.
- **Wallet:** cek saldo kerja; jika > batas, sapu ke tabungan; saldo < biaya minimum → minta top-up.
- **Bug payout (dibayar 2×/0×):** catat, jangan tarik kesimpulan sebelum 2 percobaan.
