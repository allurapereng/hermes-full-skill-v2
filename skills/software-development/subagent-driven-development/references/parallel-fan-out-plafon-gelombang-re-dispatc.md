# Parallel fan-out: plafon gelombang, re-dispatch, dan higiene proses

## Parallel fan-out: plafon gelombang, re-dispatch, dan higiene proses

Saat memakai `delegate_task` untuk banyak target sekaligus (bukan satu plan berurutan):

- **Plafon bergantung BEBAN tiap anak, bukan angka mati.** Ukur dulu bebannya: anak yang menjalankan tool berat atau sesi panjang per target sudah terbukti gagal di anak ke-5 (HTTP 429 `Account request rate limit exceeded for this model`, mati dalam ~20 detik) → gelombang ≤4. Tetapi 10 anak yang MASING-MASING hanya menulis satu dokumen pendek (16–46 panggilan API, 200–620 detik) selesai penuh 10/10 dalam 626 detik tanpa satu pun 429. Aturan: hitung panggilan-API-per-anak × jumlah anak; kalau tiap anak ringan (≤1 berkas tulis, ≤50 panggilan), 10 serempak boleh; kalau tiap anak berat (menjalankan repo, browser, atau puluhan target), tetap ≤4 dan putar. Jangan menolak permintaan 10 hanya karena plafon 4 — sebut alasan bebannya.
- **Yang gagal 429 bukan hilang** — catat slug-nya ke berkas antrean (mis. `queue/antrian-gelombang.md`)
  dan putar ulang di gelombang berikutnya. Jangan lapor "sudah disapu" untuk task yang gagal.
- **Minta setiap anak menulis artefak per-target ke disk** (ledger, bukti mentah, draft) dan mengembalikan
  ringkasan + path. Ringkasan anak adalah **klaim diri, bukan fakta terverifikasi** — induk memverifikasi
  dengan membaca berkas/hitung-hitung nyata sebelum melaporkan hasil ke user.
- **Higiene proses di VPS bersama: JANGAN `pkill -f <nama>` atau kill berdasarkan pola nama.**
  Pola itu cocok juga dengan shell subagent lain yang sedang jalan, dan satu `pkill -f camoufox`
  terbukti memutus shell job bersaudara. Kill hanya PID milik job sendiri, atau hentikan job lewat
  aksi stop toolnya.
- **Steer, jangan tunggu**: saat satu pelajaran baru muncul di tengah gelombang (kelas bug baru, batas
  scope baru), pakai `action='steer'` untuk menyuntik anak yang masih berjalan, supaya gelombang yang
  aktif ikut mengujinya — bukan hanya gelombang berikutnya.
- **Bagi daftar per indeks DAN paksa klaim atomik sebelum mengerjakan.** Menyuruh beberapa anak
  "sapu baris 1-9" tanpa penanda klaim membuat dua anak menggarap target yang sama: kerja dobel,
  penulisan berkas ditolak (`write_file` menolak menimpa berkas yang belum dibaca penulisnya), dan
  dua ringkasan berbeda untuk satu target. Bekali tiap anak rentang indeks eksplisit dan instruksi
  klaim: `mkdir -p <dir> && touch <dir>/.claimed`; kalau `.claimed` sudah ada ATAU direktori sudah
  berisi artefak inti (scope.md/LEDGER.md) → **lewati**. Cara ini juga membuat ulang gelombang
  berikutnya idempoten.
- **Satu anak = satu berkas keluaran, ditulis eksplisit di goal.** Untuk fan-out dokumen (10 bagian referensi, 10 entri, 10 laporan), tulis di goal: "kamu hanya menulis SATU berkas: `<path>`; JANGAN menyentuh berkas lain". Ini yang membuat 10 serempak aman: tidak ada rebutan path, tidak ada anak yang menimpa pekerjaan saudaranya, dan induk tinggal merakit hasilnya jadi satu SKILL.md/pendahuluan. Tanpa batas itu, anak kedua menulis ulang berkas anak pertama dan hasilnya tampak "saling memperbaiki" padahal saling menimpa.
- **Anak tidak boleh menimpa berkas sibling — dan induk tidak boleh menghitung dua kali.** Bila
  tulisan ditolak karena berkas milik anak lain, catat hasil di berkas sendiri lalu lanjut; jangan
  paksa/ganti. Saat dua anak bertemu di target yang sama, induk menggabungkan buktinya jadi **satu
  verdict per target** (ambil gabungan bukti, sebutkan konvergensi bila ada) — bukan dua baris laporan
  untuk satu temuan.
- **Beri tahu anak apa yang harus DILEWATI, bukan hanya apa yang harus dikerjakan.** Instruksi
  "lewati target yang direktorinya sudah ada" mencegah satu anak mengulang kerja yang sudah selesai
  di gelombang sebelumnya, dan membuat biaya gelombang berikutnya turun terus seiring daftar menyusut.

