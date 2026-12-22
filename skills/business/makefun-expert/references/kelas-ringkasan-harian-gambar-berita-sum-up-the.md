# Kelas ringkasan harian (gambar berita / "sum up the day")
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Kelas ringkasan harian (gambar berita / "sum up the day")


Untuk bounty yang menilai **satu gambar merangkum sehari berita**, tuas skor bukan estetika melainkan
**kepadatan + sebaran wilayah**, dan keduanya terbaca dari judul pemenang di leaderboard.

- **Baca parameter pemenang dari judulnya.** Judul top-1 biasanya menyebut sendiri angkanya ("36 stories,
  9 regions"). Ambil angka itu sebagai target, jangan menebak: entri 25 cerita/4 region tertahan di 94,13%
  (7W·4D·1L); pada jumlah cerita yang sama tetapi **9 region** + sumber per kartu naik ke 96,80% (10W·2D·0L)
  tanpa satu pun kalah.
- **Jangan menukar sebaran dengan jumlah, dan ingat hanya entri terakhir yang dinilai.** 25 cerita · 9 region
  (96,80%, 10W·2D·0L) menjadi 32 cerita · 8 region = **95,94%** — naik di satu variabel, turun di variabel lain,
  dan versi terbaik hilang karena aturan *Force_Last*. Syarat kirim ulang: jumlah cerita **dan** sebaran region
  sama atau lebih baik, angka halaman tetap dihitung dari data, gate 0 fail. Kalau salah satu syarat tidak
  terpenuhi, tahan entri lama.
- **HUKUM KAUSAL HALAMAN (15 entri terukur, satu bounty berita).** Yang menaikkan hanya **lapisan informasi
  yang mengubah cara halaman dibaca**, dan hanya bila geometri tidak bergeser. Yang menurunkan, tanpa kecuali:

  | perubahan | hasil |
  |---|---|
  | + bar region (nama saja) + kotak koreksi | +0,33 |
  | + dek satu baris berisi aritmetika hari | +0,13 |
  | + strip 6 angka di celah kosong | −0,58 |
  | bar region dijadikan indeks berangka | −0,56 |
  | lift tinta/palet + aksen warna | −0,67 |
  | ganti kalimat judul lead saja | −0,45 |
  | tukar 2 cerita / tukar ilustrasi | −0,87 / −1,85 |
  | +1 baris masthead | −0,05 |
  | komposisi 13 kartu besar (bentuk juara) | **−2,79** |

- **METRIK VISUAL BUKAN PENENTU.** Versi yang menembak seluruh rentang metrik juara (warna 2.941 · gelap 17,2 % ·
  krem 68,9 % · kontras 88,1, yaitu semua di dalam rentang juara) tetap kalah 2,79 poin. Jangan mengejar angka
  `ukur.py` sebagai tujuan; ia hanya alat diagnosa. Yang dibaca juri: **berapa banyak halaman itu bisa dibaca**
  (29 cerita pada halaman yang lega mengalahkan 13 kartu besar) — jadi jangan mengurangi isi demi rupa.
- **Meniru bentuk juara = kelas perubahan yang salah.** Menyalin komposisi pemenang (13 kartu, 8 gelap, briefs
  2 kolom, peta, ticker) dari data kita sendiri justru merosot paling dalam. Tirus yang boleh ditiru adalah
  **lapisan informasi** (indeks, ringkasan hari), bukan proporsi kartu.
- **Ukuran huruf terbaca, tapi hanya boleh tumbuh ke ruang vertikal yang sudah kosong.** Mengecilkan huruf
  footer pernah −1,85; memperbesar tanggal +22 % dan judul lead +14 % (tanpa menggeser satu elemen, dibuktikan
  diff piksel yang 100 % di dalam kotak elemen itu) adalah satu-satunya arah yang belum pernah gagal.
- **Setelah 3 percobaan berturut-turut turun, berhenti dan kembalikan pick ke versi terbaik.** Sisa kuota bukan
  alasan untuk terus menebak; tulis honest zero + daftar kelas yang belum diuji.
- **Jangan menukar sebaran dengan jumlah, dan ingat hanya entri terakhir yang dinilai.** 25 cerita · 9 region
  (96,80%, 10W·2D·0L) menjadi 32 cerita · 8 region = **95,94%** — naik di satu variabel, turun di variabel lain,
  dan versi terbaik hilang karena aturan *Force_Last*. Syarat kirim ulang: jumlah cerita **dan** sebaran region
  sama atau lebih baik, angka halaman tetap dihitung dari data, gate 0 fail. Kalau salah satu syarat tidak
  terpenuhi, tahan entri lama.
- **Angka di halaman harus dihitung dari data**, bukan ditulis tangan: jumlah cerita, jumlah region, dan chip
  per region wajib berasal dari satu lintasan atas daftar yang sama; selisih satu angka = bahan bakar kriteria
  "self-contradictory".
- **Keterbacaan diukur pada ukuran tampil juri** (~300 px), tetapi angka/klaim diverifikasi lewat log generator +
  crop zoom — bukan bacaan vision pertama (skill `visual-byte-craft` aturan 12).

Resep panen → seleksi → tata letak → audit (feed yang terbukti hidup, jendela waktu, skor kepentingan, kuota
region/tema, angka tipografi) ada di `references/kelas-ringkasan-harian.md`.

### Otomasi pendorong peringkat

Loop yang mengirim versi baru tiap beberapa jam harus dirancang supaya tidak membakar kuota:

- **Tidur dulu sebelum siklus pertama.** Loop `while true` yang langsung jalan akan mengirim versi yang belum
  tentu lebih baik beberapa menit setelah kiriman manual — beri `sleep <interval>` di depan, baru masuk siklus.
- **Bangun di dalam sesi repo.** Regenerasi data + kode lewat skrip luar membuat baris transkrip bukan "authored"
  dan gate menolak; jalankan sesi agen ber-cwd repo untuk setiap siklus, lalu bundel sesi itu.
- **Bundel ulang tepat sebelum submit.** Bundel yang dibuat saat `check` tidak memuat turn sesudahnya; coverage
  turun dan gate bisa gagal walau semua berkas benar.
- **Batas keras**: maksimum 3 kiriman/hari, kirim hanya bila `check` 0 fail, dan berhenti otomatis saat rate
  entri terakhir melewati ambang (mis. ≥98%) atau kuota server menandai habis.

