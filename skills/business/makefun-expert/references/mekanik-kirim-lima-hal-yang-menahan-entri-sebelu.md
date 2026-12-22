# Mekanik kirim (lima hal yang menahan entri sebelum dinilai)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Mekanik kirim (lima hal yang menahan entri sebelum dinilai)


1. **Repo harus beacon root.** Root commit wajib memuat `.makefun/freshness.json` sendirian, dibuat oleh
   `makefun init --license MIT --keypair <file>`; repo yang diinisialisasi manual (root memuat `main.ts`,
   `POSTS.json`, `README`) ditolak `freshness_missing` walau isi dan judulnya benar. Bangun semua commit di atas
   root itu — jangan memindahkan isi ke repo lain hanya karena repo itu sudah punya bundle dan `check` hijau.
2. **Kuota hanya dari jawaban server.** Hitungan lokal (`hasil.jsonl`) bisa lebih rendah dari kenyataan; yang
   menentukan adalah jawaban `today's entries are spent, and the next UTC day starts …`. Jangan menyatakan
   "masih ada N slot" dari catatan sendiri — lakukan satu percobaan submit, baca jawabannya, baru bicara.
3. **Kirim pada detik-detik pertama setelah reset.** Tie-break resmi memakai *earlier receipt*, jadi jadwalkan
   00:00:05 UTC (bukan 00:05): selisih lima menit setelah reset berarti ribuan entri lain bisa mendahului.
   Satu kiriman per entri, hapus dari antrean setelah sukses, biarkan `mf-antre` hanya sebagai jaring kedua.
4. **Unduh kit baru sebelum `check`/`submit` bila kit memperingatkan level.** Kit usang bisa lolos `check` lokal
   tetapi tidak membaca/mengirim hal yang dibutuhkan situs versi sekarang. Jalankan
   `curl -sSL "https://make.fun/c/<slug>/kit" | tar xz` di folder kit, ulangi `check` dengan kit baru, dan jangan
   kirim memakai kit yang masih memperingatkan level.
5. **`makefun init` menghapus berkas yang belum di-track.** Init menulis ulang root/beacon dan direktori yang belum
   masuk git (data masukan, `gen/`) bisa lenyap. Commit data dulu atau jalankan init sebelum menulis data, lalu
   **verifikasi hitungan** (jumlah item, jumlah region) sesudah init — bukan hanya memastikan berkasnya ada.
6. **Cek `fee show <slug>` SEBELUM membuka sesi build, bukan sesudah karya jadi.** Banyak bounty `u-…` dan bounty
   sponsor memasang entry fee kecil ($0,10–$1,00) yang ditagih sekali per akun; submit ditolak sampai dibayar
   ("every entry is refused until it is"). Satu perintah menjawab semuanya:
   `makefun.mjs fee show <slug>` → nominal, pot, `You: not paid`, dan saldo winnings yang boleh dipakai.
   Fee dibayar dari **wallet Solana** akun (`fee pay --keypair <file>`), bukan dari saldo platform: USDC di chain
   lain (Base/BNB) tidak bisa dipakai, dan jembatan butuh gas chain asal. Periksa `getBalance` +
   `getTokenAccountsByOwner` wallet anchor sebelum menjanjikan submit; kalau nol, bangun karyanya tetapi tulis
   jelas bahwa kiriman menunggu dana — jangan klaim "siap kirim".

