# RESPONS TRIASE — membaca balasan platform (duplikat / informative / N-A)

## RESPONS TRIASE — membaca balasan platform (duplikat / informative / N-A)

Balasan triager bukan akhir pekerjaan; ia menentukan apakah sisa laporan lain di tiket yang sama masih hidup.

1. **Duplikat: banding hanya bila ada delta yang bisa dibuktikan.** Baca deskripsi triager dan bandingkan mekanisme + dampak yang mereka sebut dengan milikmu. Kalau sama (akar, baris, dua varian dampak), **terima**. Banding yang lemah memakan waktu, menurunkan rasio validitas, dan di beberapa platform berisiko penalti (HackenProof: duplicate +5, N/A −5, spam −20).
2. **Selamatkan temuan lain di tiket yang sama.** Kalau laporan memuat >1 temuan dan balasan hanya membahas satu (biasanya yang duplikat), kirim komentar **netral tanpa menantang keputusan**: sebut root cause dan deployment berbeda, kutip angka PoC, lalu tanya "apakah ini dinilai pada investigasi ini, atau perlu dilaporkan terpisah?". Ini menjaga temuan kedua tetap terlihat tanpa memicu penolakan.
3. **Informative = sinyal kelas, bukan alasan mengulang.** Laporan berbasis absensi (endpoint ada, header hilang, spec publik) dibalas informative tanpa bayaran. Jangan kirim ulang versi yang dirapikan; naikkan dulu ke bukti kehilangan keras (isi privat, saldo berubah, aksi istimewa berhasil) atau pindah target.
4. **Catat hasilnya ke ledger + submissions.** Tulis status (`duplikat`, `informative`, `accepted`, poin) di berkas submission agar sesi berikutnya tidak mengirim ulang temuan yang sama dan tidak menghitung ulang portofolio.
5. **Jangan pernah menghapus atau menandai retracted temuan lain hanya karena satu temuan di tiket itu duplikat** — tiap temuan punya verdict sendiri.

---

