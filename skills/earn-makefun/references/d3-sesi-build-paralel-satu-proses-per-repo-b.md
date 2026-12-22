# d3. Sesi build paralel: satu proses per repo, bukan loop subshell

### d3. Sesi build paralel: satu proses per repo, bukan loop subshell

Menjalankan beberapa `hermes -z` di dalam loop dengan `( cd repo && hermes ... & )` **gagal senyap**: proses anak
dibunuh saat shell induk keluar, log 0 byte, berkas tidak tersentuh, dan tidak ada error yang terlihat.

- Jalankan **tiap sesi sebagai proses terpisah** (satu panggilan background per repo, PID sendiri).
- Bukti kerja = **mtime berkas + commit baru**, bukan exit code atau status proses.
- **Klaim sesi tentang hash commit bukan bukti.** Terjadi: sesi melaporkan commit `fa102ca` padahal `git log --all`
  di repo tidak memuatnya dan HEAD masih commit lama — screenshot tidak berubah. Verifikasi sendiri
  (`git log --all --oneline | grep <sha>`, lalu `git log --oneline -1`), dan ukur artefaknya (acutance/ukuran/dimensi)
  sebelum menyebut sesi itu berhasil.
- **Jangan jalankan prompt yang sama dua kali di repo yang sama.** Penajaman/patch bersifat menumpuk: dua sesi
  paralel pada berkas yang sama menaikkan efek (acutance melonjak) dan bisa melewati batas ukuran (370–580 KB vs
  batas 256 KB). Satu repo = satu penulis; kalau mau mengulang, mulai dari commit bersih, bukan dari hasil sesi
  sebelumnya.
- Setelah sesi selesai, verifikasi: `git log --oneline -1` berubah, screenshot/artefak punya mtime baru,
  dan gate repo lulus. Baru submit.
- **Gate yang ditulis saat menguji satu varian akan menuntut varian itu selamanya.** Baris gate yang lahir dari
  percobaan yang kalah memaksa iterasi berikutnya memasang kembali ciri yang sudah terbukti menurunkan skor —
  hasilnya "lolos 52/53 & 55/55" padahal mengulang kerugian yang terukur. Sebelum memakai gate untuk memutuskan
  kirim, periksa asal tiap baris: yang tidak berlaku pada versi PUNCAK harus dibuang atau dibalik jadi larangan
  (mis. `bar holds names only` = tidak boleh ada digit di elemen itu). Dan buang baris gate yang mengukur hal yang
  bukan syarat platform — gate buatan sendiri tidak boleh lebih ketat daripada RULES yang menentukan skor.
- **Jangan terima penjelasan sesi tentang gate yang gagal — baca sendiri baris `NO`-nya.** Sesi yang melaporkan
  "gate menyimpang dari ekspektasi brief, bukan karena ada yang rusak" ternyata menyembunyikan tiga kegagalan,
  salah satunya kerusakan desain (ritme kartu hilang). Hitungan gate yang TURUN (mis. 52/53 → 49/53, 57/57 → 51/55)
  selalu berarti ada yang rusak, apa pun kata sesi. Jalankan gate-nya sendiri, `grep` baris `NO`, lalu putuskan kirim/batal
  dari daftar itu — bukan dari ringkasan naratif. Verifikasi visual juga milikmu: sha artefak + diff bbox/piksel.
- Untuk repo yang gate-nya mencocokkan byte artefak (`dossier_matches`), mengubah screenshot **wajib**
  diikuti rebuild dossier; kalau tidak gate gagal walau gambarnya sah.
- **Sesi build yang mati di tengah (`Terminated` / dipotong batas waktu) sering meninggalkan pekerjaan LENGKAP yang belum di-commit.** Jangan jalankan ulang build dari nol: periksa `git status`, ukur hasilnya (jumlah record, screenshot, dossier), lalu selesaikan sendiri — commit, gate, kirim. Membangun ulang membakar jam kerja dan menghasilkan versi berbeda yang harus diuji dari awal.
- **`nohup … &` di dalam panggilan alat juga mati senyap, walau hanya satu repo.** Gejalanya khas: log berhenti di
  baris pembuka (mis. peringatan gateway, 200–300 B), `stat -c %y <log>` menunjukkan mtime **BEKU**, tidak ada
  proses `hermes` tersisa, sementara beberapa berkas repo ber-mtime baru — sesi menulis sebagian lalu hilang.
  Aturannya: (a) jalankan sesi panjang lewat mode background yang dikelola alat, bukan `nohup`/`&` buatan sendiri;
  (b) **liveness = mtime log bertambah**, bukan "log ada isinya" dan bukan status proses di manajer proses;
  (c) setelah mati di tengah, lanjutkan dengan berkas prompt LANJUTAN (`PROMPT-<nama>2.txt`) yang menyebut keadaan
  repo saat itu dan apa yang belum selesai — jangan ulang prompt awal dari nol.
- **Jangan memaksakan pesan commit atau judul yang klaimnya belum ada di kode.** Sesi build yang baik akan menolak
  dan menulis commit dari isi sebenarnya (pernah: judul "palette bit depth" ditolak karena fitur itu tidak jadi
  dibuat). Biarkan sesi menulis commit jujur, lalu verifikasi angka gate sendiri — repo yang jujur lebih berharga
  daripada riwayat yang enak dibaca.
- **Driver yang memegang SATU kunci global menyerialkan seluruh lane paralel.** Kalau skrip pembangun memakai `flock`
  pada jalur kunci tetap (mis. `/tmp/<alat>.lock`), meluncurkan N proses tidak membuatnya N kali lebih cepat —
  mereka mengantre di kunci dan total waktunya sama dengan berurutan. Solusi yang terbukti: **klon skripnya per worker
  dengan jalur kunci berbeda** (`sed 's|/tmp/<alat>.lock|/tmp/<alat>_w1.lock|'`), beri tiap worker daftar slug sendiri,
  dan biarkan hasilya mengalir ke SATU berkas append (`hasil.jsonl`) — append aman, menulis ulang berkas penuh tidak.
  Pertahankan kunci per-slug (non-blocking) supaya dua worker tidak pernah memakai repo/kit yang sama, dan jangan
  menghapus mekanisme kunci dari satu proses demi kecepatan — itu yang mencegah dua sesi menulis repo yang sama.
- **Batch besar lebih baik dibagi round-robin antar worker, bukan berurutan per worker.** Worker yang mengerjakan
  slug bernilai tinggi dulu lalu kecil, sementara worker lain menunggu giliran, membuat ekor batch menganggur.
  Daftar per worker yang isinya campuran (nilai tinggi + kecil) menjaga semua proses tetap hidup sampai akhir.

