## Satu penulis per repo

Menjalankan prompt yang sama beberapa kali pada repo yang sama membuat transformasi menumpuk (metrik melonjak jauh di
atas target), berkas melewati batas ukuran, dan commit saling menimpa.

- Satu repo = satu sesi penulis pada satu waktu. Transformasi mekanis (penajaman, resize, kompresi) dikerjakan oleh
  skrip deterministik yang idempoten — bukan oleh beberapa agen yang masing-masing mengira berkas belum diproses.
- Jalankan tiap sesi panjang sebagai proses latar **terpisah**: anak proses yang diletakkan di dalam loop subshell
  `( … & )` ikut mati saat shell induk keluar, dan gejalanya adalah log 0 byte dengan pekerjaan yang tidak pernah mulai.
- Setelah transformasi, periksa batas keluaran **per berkas** (byte/dimensi). Klaim "+12–16% metrik" tanpa cek batas
  bisa menghasilkan berkas 370–580 KB pada batas 256 KiB — gate menolak, kuota tetap terpakai.

> Dipindah ke `references/ambang-hadiah-jerat-waktu-dan-dua-skala-skor.md` — detail topik ini tidak lagi memakan konteks tiap muat.

