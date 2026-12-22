## Penajaman TIDAK idempoten — satu lintasan per berkas

Unsharp kedua pada berkas yang sudah ditajamkan menumpuk halo: acutance melonjak (terukur +18% di atas
lintasan pertama), byte membengkak sampai melewati batas (pernah 370–580 KB pada batas 256 KiB), dan
tidak ada error yang terlihat.

- **Satu repo = satu lintasan penulisan.** Kalau beberapa sesi/agen dijalankan pada repo yang sama, mereka
  saling menajamkan hasil satu sama lain. Jalankan penajaman sebagai skrip deterministik sekali, bukan
  sebagai tugas yang dilempar ke beberapa sesi paralel.
- **Catat sha256 sebelum menajamkan** (atau simpan `*.pre-sharpen`): sebelum memproses, lewati berkas yang
  sha-nya sudah ada di catatan; sesudah memproses, tolak commit bila ada berkas yang byte-nya **tidak berubah**
  (berarti berkas itu terlewat, bukan berhasil).
- **Verifikasi hasil sesi, jangan percaya laporannya.** Sesi bisa melaporkan commit yang tidak ada di repo:
  cek `git log --all --oneline | grep <sha>` dan mtime berkas. `git status` bersih + mtime lama = tidak ada
  yang dikerjakan, walau ringkasan sesi menyebut angka acutance baru.

