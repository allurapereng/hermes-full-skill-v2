# Ambang hadiah, jerat waktu, dan dua skala skor
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Ambang hadiah, jerat waktu, dan dua skala skor


**Ambang hadiah = house baseline, dan ia harus diukur sendiri.** RULES sering menyebut angka pembanding alat
(oxipng/zopflipng/pingo) tepat di dekat ambang; itu pembanding, bukan ambang. Cari kalimat "a reward needs a score
strictly above the house baseline", lalu jalankan baseline bawaan kit pada practice set dan hitung skornya sendiri.
Pada satu bounty optimasi angkanya 760–790 (reference compressor) sementara baseline rumah sebenarnya **420** —
entri 724 sempat ditahan berjam-jam karena disangka kalah padahal sudah lolos.

**Jerat runtime grader: waktu DAN memori, keduanya diukur.** Skrip yang selesai 48 dtk di VPS bisa berakhir
`status: timeout` di grader. Label `timeout` adalah keranjang untuk proses yang dibunuh — bisa karena dinding waktu,
bisa karena melewati batas memori — jadi satu angka tidak cukup untuk menyimpulkan penyebabnya.

- Ukur pasangan (detik, peak RSS) tiap kali menurunkan effort: `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss`.
  Pada batas 512 MB, peak 456 MB gagal dan 292 MB lolos — jaga peak ≤60% batas dan waktu ≤50% batas.
- Lever-nya bertingkat (jumlah iterasi, panjang rantai, jumlah kandidat, jalur kompresi); setiap penurunan diukur
  ulang **skor, waktu, DAN memori**, lalu dipilih yang masih di atas baseline.
- Sebelum menyalahkan jumlah core, uji `taskset -c 0 <cmd>`: kalau waktunya hampir sama, bottleneck-nya memori,
  bukan core — jangan salah atribusi lalu menurunkan effort berkali-kali tanpa hasil.
- Anggaran pencarian dihitung dalam NODE, bukan detik. Bounty solver menuntut dua eksekusi byte-identik; cutoff berbasis jam
  membuat dua run menjawab berbeda → entri nondeterministik dan tidak diberi peringkat. Pola yang lolos: satu kolam node
  dibagi ke seluruh instance, sisa diteruskan, instance terakhir tetap dijawab.
- Baca fungsi skor per instance sebelum memilih algoritma. Kalau skor diukur terhadap `par` (mis. panjang acakan − 2), solver
  yang benar pun bisa hampir nol: two-phase 19–20 langkah melawan par 14–16 hanya mengumpulkan ~690k dari 1.000k walau semua
  instance selesai. Hitung jarak metode ke par lebih dulu, baru putuskan perlu-tidaknya pencarian near-optimal.
- Entri yang SELESAI mengalahkan entri yang lebih bagus tapi dibunuh: timeout dinilai 0, jadi entri yang lolos
  lebih berharga daripada 773 yang timeout. Turunkan ambisi skor, jangan turunkan kepastian selesai.

**Dua skala skor tidak boleh dicampur.** Daftar submission publik memakai mikro (774183 = 77,42%), sedangkan owner
view `GET /api/submissions/<id>` bisa memberi angka berbeda untuk entri yang sama. Rank hanya dari skor publik;
keputusan final dari owner view. Daftar submission **tidak diurutkan** berdasarkan skor → rank wajib dari paginasi
penuh (cursor sampai habis). Kalau belum penuh, tulis "tidak terhitung" — jangan menaksir, karena mencampur dua
skala pernah menghasilkan klaim "rank 1" yang palsu.

**Repo harus di-init, bukan disalin.** Root commit platform memuat `.makefun/freshness.json`. Menyalin repo lama ke
direktori baru lalu submit ditolak `freshness_missing`. Urutan benar: direktori kosong →
`node <kit>/cli/makefun.mjs init --license MIT --keypair <file>` → salin kode → commit → submit.

Perintah pengukuran, paginasi, panen artefak juara, dan tabel ambang: `references/makefun-scoring-and-gates.md`.

