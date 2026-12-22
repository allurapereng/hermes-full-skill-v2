## Bounty bermetrik (kompresi, kecepatan, ukuran) — aturan main berbeda

Bila skor = angka objektif (CPU time, byte, rasio), bukan penilaian juri vision:

1. **Bangun harness A/B lokal** terhadap baseline kit: jalankan kandidat dan baseline **bergantian**, ambil median
   5 run. Satu run tunggal melenceng 20–40 ms dan menyesatkan keputusan.
2. **Identik dulu, cepat kemudian** — satu kasus yang berbeda menjatuhkan entri di bawah semua yang lolos.
3. **Timeout = 0 poin.** Versi yang lebih baik tetapi melewati dinding waktu adalah kerugian bersih; pilih versi
   aman dengan margin ≥2× terhadap batas.
4. Ilustrasi/estetika tidak berpengaruh sama sekali pada kelas ini — jangan buang waktu di sana.
5. Setelah commit, verifikasi ukuran/identitas hasil sebelum submit (mis. PNG ≤ batas piksel & byte, patch identik
   byte-per-byte), lalu kirim dan catat angkanya untuk iterasi berikutnya.

