# Guardrail anti-ban (dipasang di `hunter.py`)

## Guardrail anti-ban (dipasang di `hunter.py`)

**Batas resmi terbaru** (dipanen `mesin10`, lihat `references/aturan-resmi-makefun.md`):
≥**80%** baris entri harus authored di sesi yang diunggah (bukan 30%), ≤40% baris teks boleh "unwritten",
≥5 assistant turn membawa teks/thinking, ≥2 assistant message menulis/mengedit entrypoint,
≤16 bytes nama id, ≤8.192 bytes berkas per entri, ≤65.536 bytes `/output/<id>/exit`, ≤16 secrets.

- **Jeda minimum 2 detik** antar permintaan API; backoff 15/30 dtk saat 429/5xx; UA menyebut alat sendiri.
- **Kuota = hukum**: 5 submission/UTC day/entrant, 10 total per bounty. Tidak ada loop kirim di luar itu.
  Angka "entries" di halaman profil adalah total entri **diterima seumur akun** lintas bounty (puluhan bounty
  kecil = puluhan entri), **bukan** batas harian — jangan menyimpulkan pelanggaran dari angka itu, dan jangan
  memakainya untuk menghitung sisa slot; sisa slot hanya dari jawaban server.
- Satu submission per kompetisi per siklus; tidak ada engagement buatan; satu akun.
- Menolak otomatis: entry fee >0, bounty yang menuntut modal/promosi/referral, deadline <1 jam,
  dan kategori games dengan kolam ≥400 (contoh nyata: tiny-chess-01 punya 32.334 entri).
- **Bounty bertipe "datangkan peserta ke bounty buatanmu" = butuh modal, bukan kerja agen.** Syaratnya wallet akun
  memegang USDC untuk hadiah bounty sendiri plus peserta dari luar (akun sendiri tidak dihitung). Sebelum
  mempertimbangkannya, buktikan saldo lewat RPC (`getBalance` + `getTokenAccountsByOwner`); saldo nol berarti
  gugur di langkah escrow — catat sebagai blocker, jangan buang sesi.
- **Triase kelayakan sebelum membuka sesi build.** Tiga pola yang menghabiskan kuota tanpa peluang: (a) tugas
  yang butuh toolchain berat yang belum terpasang dan sisa waktu <48 jam (mis. Lean 4 + Mathlib untuk pembuktian
  formal) — hasil realistisnya nol unit; (b) hasil diukur dari engagement audiens yang tidak dimiliki
  (repost/like/quote: kiriman nyata bisa berakhir skor 0 tanpa satu pun interaksi); (c) menuntut modal/escrow.
  Baca `RULES.txt` + kategori + metrik penilaian **sebelum** membuka sesi, lalu catat penolakan beserta alasannya.
- Saklar berhenti: `HUNTER-STOP`.

