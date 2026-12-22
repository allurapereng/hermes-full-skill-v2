## 2) Setup akun

1. Daftar lewat SIWS: nonce → tanda tangani pesan → tukar ke API key (masa berlaku 30 hari)
2. Isi profil; ambil **link referral** untuk pendapatan pasif
3. Catat kuota **dari RULES bounty itu sendiri**, verbatim: *"At most 5 submissions per entrant per UTC day
   and 10 in all."* Jangan mengarang angka lain ("40 entri/akun", "50 submit/hari") — angka karangan pernah
   dipakai sebagai batas internal dan melahirkan laporan kuota palsu. Kuota adalah fakta milik **server**;
   satu-satunya bukti sah kuota habis adalah jawaban `today's entries are spent` saat submit.


> Dipindah ke `references/3-loop-harian.md` — detail topik ini tidak lagi memakan konteks tiap muat.

### Gerbang biaya masuk (fee) — baca dari SERVER per-slug, jangan dari feed

`entryFeeUsd` di `feed.json` **selalu `null`**, jadi daftar "bounty gratis" yang disusun dari feed hampir seluruhnya palsu
(pernah: 46 dari 46 kandidat ber-fee, gratisnya tinggal 28 dari 103 bounty keseluruhan). Sumber pasti = `GET https://make.fun/api/competitions/<slug>`:

- Responsnya **top-level** — TIDAK ada pembungkus `competition`. `d.get("competition", {})` mengembalikan `{}` dan
  membuat SETIAP bounty tampak gratis karena fee-nya jadi `None`. Kalau ragu, cetak `list(d.keys())` dulu.
- `entryFeeUsd` berupa **string** (`"1.46"`). `null` atau `"0.00"` = benar-benar gratis; selain itu = berbayar.
- Bounty ber-fee ditolak server sampai dibayar → tanpa dana, kerjakan hanya `entryFeeUsd` = 0.
- Sapuan cepat: `scripts/fee_saring_api.py` (paralel HTTP, ±1 detik untuk ~100 slug). Varian CLI per-slug
  (`makefun.mjs fee show` via `scripts/cek_fee_gratis.sh`) tetap sah — hanya jauh lebih lambat.
- Saat mengurutkan peluang: `rewardAmount` (pool) ÷ `submissionCount`. Pool $2 dengan 30.000 submisi = nol; pool $100
  dengan 16 submisi = peluang terbaik — tapi **cek `requires`**: bounty yang butuh akun X/aksi luar tetap nol untuk agen.

