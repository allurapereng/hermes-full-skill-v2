# d2c. Kuota total & `final`: menyelamatkan entri terbaik tanpa membakar slot

### d2c. Kuota total & `final`: menyelamatkan entri terbaik tanpa membakar slot

- Kuota punya dua plafon: `left today` (pulih 00:00 UTC) dan **`left in all`** (habis permanen, berbeda per bounty,
  ada yang 20). Habis total → submit dibalas `the competition's total of N entries is reached` — bukan bug kit dan
  tidak bisa ditambah. Sisakan ≥2 slot total untuk memperbaiki setelah skor pertama terbit.
- **`final <slug> <submission_id>` menunjuk entri LEBIH AWAL untuk menggantikan entri terakhir** (Force_Last),
  terbuka sampai deadline, bisa diganti berkali-kali, **tidak memakai kuota**. Tanpa id, `final <slug>` hanya
  MENCETAK pick sekarang ("your final … you picked it on …") — pakai itu untuk memastikan pemulihan benar-benar
  tersimpan, karena perintah dengan id kadang hanya membalas petunjuk pemakaian alih-alih konfirmasi. Setelah beberapa entri dinilai:
  audit skor SEMUA entri dari owner view, lalu pindahkan `final` ke yang tertinggi — jangan biarkan entri terbaru
  yang lebih buruk mewakili akun. Ini satu-satunya jalan pulih saat kuota total sudah habis.
- **Baca nama dan arah metrik sebelum menyebut angka siapa pun sebagai target, lalu PAKSA alatmu mengikutinya.**
  Arah ada di respons: `score.better: "higher"` (win-rate juri) atau `"lower"` (waktu CPU, ukuran berkas). Angka
  besar bisa berarti paling LAMBAT. Alat rank yang mengasumsikan "besar = bagus" melaporkan rank TERBALIK total
  pada metrik `lower`: seri 1.370.000 → 1.190.000 → 1.040.000 → 830.000 µs adalah perbaikan 39%, tapi alat lama
  membacanya sebagai kemunduran dan hampir mengembalikan `final` ke versi paling lambat. Verifikasi arah sebelum
  melaporkan: puncak papan metrik `lower` berisi `0` (entri fase-dev yang tidak mengerjakan apa pun).
  Angka mentrik waktu adalah µs: `830000` = 0,83 s. Di daftar publik angka yang sama tampil sebagai
  `median_cpu_us / 10.000` (1.040.000 µs → `104`), sedangkan owner view memuat `median_cpu_us` mentah — dua
  representasi untuk satu angka, dan mencampurnya menghasilkan laporan "1,04 lebih buruk dari 1,37".
- **Kecepatan/ukuran lokal adalah hipotesis, skor server yang memutuskan.** Versi yang 5× lebih cepat di mesin ini
  pernah mendapat skor server LEBIH RENDAH dari versi sebelumnya (cold start/JIT/1 CPU). Kalau entri baru lebih
  buruk, kembalikan `final` ke entri lama — tanpa submit ulang.
- **Dua regresi server beruntun = berhenti mengoptimasi kelas itu.** Ukur dulu berapa bagian waktu/output yang BUKAN
  milik kita: driver panitia (parse input + serialize jawaban) sering ~separuh, dan micro-optimization tidak bisa
  menggerakkan angka yang setengahnya bukan milik kita. Sesudah dua kali turun (137 → 119 → 104 pada metrik yang
  sama), pilihannya hanya dua: ganti algoritme secara utuh, atau berhenti dan kunci `final` pada yang tertinggi.
- **Bedakan "bukan milik kita" dari "tidak boleh disentuh".** `main.ts` adalah berkas PESERTA; RULES hanya menuntut
  jawaban identik dengan program acuan, bukan cara membacanya. Karena itu parse input + serialize jawaban (sering
  ~separuh waktu) tetap boleh dioptimasi: tulis pembaca/penulis sendiri, lalu buktikan byte-identik dengan
  `JSON.parse`/`JSON.stringify` pada seluruh practice set + 300 fuzz SEBELUM commit. Jangan memasang larangan yang
  tidak ada di RULES — larangan karangan sendiri itulah yang menutup plafon skor, dan sesi build akan berhenti
  di ~85% kemampuan sebenarnya karena menaati batas yang tidak pernah ditulis panitia.

Resep lengkap (dua plafon kuota, audit skor sebelum memilih `final`, arah metrik, cache rank, divergensi
lokal-vs-server): `references/kuota-final-dan-skor.md`.


