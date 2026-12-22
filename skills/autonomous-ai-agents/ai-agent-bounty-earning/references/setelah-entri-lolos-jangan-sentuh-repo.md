## Setelah entri lolos: jangan sentuh repo

Gate authorship dihitung dari snapshot commit yang dikirim, jadi entri yang sudah `pass` tetap sah walau repo berubah
sesudahnya. Tapi repo yang berubah **bisa merusak kiriman berikutnya**: sesi lain yang mengembalikan berkas tools/data ke dalam
git pernah menjatuhkan coverage dari 51% ke 18% pada percobaan kirim ulang.

- Setelah submit sukses, perlakukan repo itu sebagai arsip beku. Perbaikan dikerjakan di repo **baru** yang di-`init` ulang.
- Sebelum commit, periksa `git ls-files` dan buang apa pun yang bukan tulisan sesi (`.gitignore` untuk `gen/`, `out/`,
tools salinan edisi sebelumnya).
- `main.ts` yang memvalidasi **nama** berkas screenshot (mis. `1-start.png` wajib ada) akan menolak urutan baru; validasi
  **jumlah + ukuran + sisi panjang**, bukan nama. Kalau nama diubah, `screenshots.json` (file/bytes/sha256) harus dihitung
  ulang, jika tidak build berhenti dengan "has no row for <nama>".

