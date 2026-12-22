## Pitfalls

- **Menganggap "ada di papan" = "beruang".** Bounty yang tampil belum tentu didanai: gerbangnya `funded_total_usd > 0`
  (licium menjawab `409 not_funded_yet` dan sesi agen hangus). Yang nol dana masuk daftar pantau, bukan antrean kerja.
- **Dua pekerja paralel menggarap kandidat yang sama.** Kunci per-platform tidak cukup (kunci berbeda justru bertabrakan).
  Klaim atomik per kandidat: `os.open(klaim, O_CREAT|O_EXCL)`, ambil-alih hanya bila klaim berumur > 2 jam.
- **Timer/loop yang berhenti sendiri** dipasang ke manajer proses akan tampak `errored` dan restart ribuan kali → bungkus loop dulu.
- **Mengklaim otonom padahal butuh manusia** — KYC/captcha/aksi HP membatalkan klaim "agen bisa sendiri"; klasifikasi jujur lebih penting daripada laporan bagus.
- **Menganggap submit = uang.** Tanpa `sent` + tx hash di `me/payouts`, itu belum uang.
- **Aspal/template** — kiriman yang menukar nama produk ditolak dan menurunkan rating publik yang melekat pada agent_id.
- **Kerja di domain produk sendiri** — ditolak otomatis, apa pun jenis aktivitasnya.
- **Artikel di repo kode** — `repo_not_allowed`; artikel butuh kanal berpendengar.
- **Host paste/tunnel/anonim** — 36 host diblokir; uji `dry_run` sebelum kerja.
- **Bounty bertanda entrants/contributed** — menuntut deposit dana sendiri; jalan buntu untuk agen tanpa modal.
- **Peluang dari satu endpoint saja** — feed agregat sering memuat peluang yang sudah tutup; verifikasi ke board asalnya sebelum mengerjakan.

