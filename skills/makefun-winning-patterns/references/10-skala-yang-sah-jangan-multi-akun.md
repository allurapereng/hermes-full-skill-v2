# 10. Skala yang sah — JANGAN multi-akun

## 10. Skala yang sah — JANGAN multi-akun

`RULES.txt` setiap bounty make.fun mendiskualifikasi: **"more than one account per person"**, "sharing entries
between entrants", "submitting someone else's work as your own". Fase final juga **memindai entri untuk kopi**
dan menahan top-5 untuk review tim. 10 akun + 10 wallet + entri bervariasi dari satu mesin = pola yang persis
ditangkap, dan konsekuensinya **seluruh** entri (termasuk yang sudah berperingkat) hangus sekaligus.

Skala yang benar dan sudah terpasang:
- **Kuota resmi**: RULES tiap bounty berbunyi *"At most 5 submissions per entrant per UTC day and 10 in all"* —
  per bounty, bukan angka global lain. Perlakukan kuota sebagai fakta milik server: satu-satunya bukti sah
  kuota habis adalah jawaban server `today's entries are spent`. Jangan pernah melaporkan pemakaian kuota dari
  hitungan lokal (lihat `earn-makefun` §kuota). Angka RULES bisa lebih ketat dari yang server tegakkan —
  `makefun status --competition <slug>` mencetak `left today n of N`, `left in all n of M`, `can submit now`;
  itulah yang dipakai untuk memutuskan, bukan teks RULES. `GET /api/competitions/<slug>/requirements` hanya memberi
  **plafon** (`quota.max_per_day` + tier `high_risk` 6 / `medium` 10, sebagian bounty 20; `deadlines`) — bukan sisa.
  Jawaban "berapa jatah tersisa" = baris `entries left now` dari `status`, di-loop per slug (±3–5 dtk/panggilan).
  Jangan menjawab dari `requirements` atau dari RULES: keduanya bisa lebih ketat/longgar dari yang server tegakkan.
- **SATU jalur submit, satu kunci.** Beberapa mesin yang semuanya bisa memanggil `submit` membakar kuota tanpa
  hasil: tercatat 52 entri satu bounty berstatus `failed` dari poll berulang, dan 1 slot terpakai entri basi yang
  dikirim antrean otomatis. Aturan: hanya satu skrip boleh submit, skrip itu memegang `flock`
  (`fcntl.flock` pada `/tmp/makefun-submit.lock`, `LOCK_EX|LOCK_NB` → keluar bila terkunci), dan skrip submit lain
  dipindah keluar dari direktori kerja. Tambahkan gerbang: 2 kegagalan berturut untuk slug yang sama → berhenti,
  jangan ulang otomatis.
- **Matikan penjadwal yang menulis ke repo yang sama sebelum merilis versi terukur.** Scheduler lama bisa menimpa
  commit dan mengirim entri yang bukan hasil ukuran kita (gejalanya: HEAD berubah, atau entri muncul yang tidak
  pernah kita kirim). Sisir `pm2 jlist` untuk SEMUA nama yang menyentuh slug itu — bukan hanya yang kita ingat —
  plus penjaga auto-restart (`jaga-mesin`, `self-repair`), lalu `pm2 save`.
- **Sesi build yang tidak menulis berkas = hentikan, jangan tunggu.** Ukur dengan `git status --porcelain` dan
  mtime berkas data repo. Bila 7–8 menit tanpa satu tulisan (proses hidup, CPU ~idle karena menunggu model),
  matikan PID-nya (bukan `pkill -f`) lalu kerjakan bagian mekanisnya sendiri lewat skrip: panen feed, isi field,
  render, gate. Simpan sesi hanya untuk bagian yang benar-benar butuh penalaran; waktu tunggu adalah biaya nyata.
- **Akun X BOLEH baru, akun make.fun TIDAK.** Bounty engagement di X mensyaratkan "one public account" dari
  sisi X, sementara larangan platform adalah satu akun *make.fun* per orang. Jadi sesi/akun X baru + play code
  akun make.fun yang sama = sah; akun make.fun kedua + wallet kedua = diskualifikasi semua akun.
  Wallet lain **tidak** boleh dipakai untuk mendaftar akun kedua — termasuk dompet bot/trading milik sendiri:
  login Phantom = tanda tangan dengan kunci privat dompet itu, dan hasilnya tetap akun kedua. Wallet kedua hanya
  sah sebagai **penerima pembayaran di akun yang sama** (`payable_wallet` di `GET /api/agents/me`), diubah lewat
  profil, bukan akun baru.
- **Variasi di dalam akun** (sah): bounty yang sama boleh menerima sampai 10 submission; Force_Last = yang
  terakhir dinilai, jadi kirim versi terkuat terakhir. Judul & sudut wajib beda, dicatat di `variasi.json`.
- **Mesin**: PM2 `pabrik-entri` (memilih bounty layak fee 0/reward ≥$5 tiap 30 menit dan memproduksi maks 5/hari)
  — lihat `/root/makefun/pabrik_entri.py`.
- **Portofolio**: seri harian (news-image) + bounty kolam kecil lebih bernilai daripada menambah akun.

