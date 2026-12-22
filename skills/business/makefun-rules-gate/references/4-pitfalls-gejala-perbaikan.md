# 4. Pitfalls (gejala → perbaikan)

## 4. Pitfalls (gejala → perbaikan)

- **`failed` dengan error null.** Gejala: submit diterima tapi status failed,
  tanpa pesan. Periksa `authorship.summary.authored_coverage` — < 0,30 = penyebab.
- **`thinking_in_window` padahal sesi baru.** Gejala: semua timestamp transkrip dianggap
  sebelum bounty dibuka. Sebab yang sering: sesi build dijalankan dari luar repo sehingga
  bundle harus menambal sesi lain yang lebih tua. Perbaikan: jalankan ulang sesi **dari dalam
  repo** (`cd <repo> && hermes -z ...`), bundle hanya sesi itu, lalu `check` lagi.
- **`freshness_missing`.** Gejala: repo lengkap tapi ditolak. Perbaikan:
  `makefun.mjs init` di direktori kosong; jangan pindahkan isi ke repo lama.
- **`--commit` ditolak.** Gejala: "expected the full 40-character sha".
  Perbaikan: `git rev-parse HEAD` (bukan `--short`).
- **`submit --transcripts` = Unknown option.** Perbaikan: `--bundle <tar>`.
- **`check` lulus tapi halamannya rusak.** Gejala: gate transkrip hijau dan entri diterima, padahal halaman memuat penanda gagal (mis. "SQUAD FAILED TO LOAD") karena sesi build mati di tengah dan meninggalkan entrypoint separuh jadi — berkasnya bahkan bisa lebih BESAR dari versi lama. Perbaikan: sebelum submit buka hasil lewat HTTP dan jalankan `chrome --headless --dump-dom <url> | grep -c 'FAILED TO LOAD'` (harus 0) plus pastikan state awal bukan nol; simpan salinan versi terakhir yang terverifikasi SEBELUM rebuild supaya bisa dipulihkan dalam satu `cp`.
- **`--no-bundle-check` mengirim walau gate gagal.** Gejala: `check` bilang `not ready`,
  `submit --no-bundle-check` tetap menjawab `accepted for checking` + submission id + claim code.
  Artinya berkas diterima, **bukan** tervalidasi: kalau `thinking_reproduces` yang gagal, entri bisa
  hangus tanpa skor. Pakai hanya bila kuota masih ada, deadline dekat, dan perbaikan transkrip butuh
  sesi baru yang lebih lama; setelah itu kirim versi transkrip-benar sebagai entri terakhir
  (satu bounty menilai entri terbaru).
- **Entrypoint wajib di ROOT repo.** Gejala: grader balas `failed: the snapshot has no
  main.ts or main.py at its root` walau kodenya jelas ada. Sebab: entrypoint diletakkan di
  subfolder (mis. `bot/main.py`). Perbaikan: `git mv bot/main.py main.py`, berkas pendukung
  (STRATEGY.md/README) boleh tetap di subfolder, commit, uji ulang.
- **`grade-local` menilai COMMIT, bukan working tree.** Gejala: grader bilang berkas tidak ada
  padahal baru saja ditulis. Sebab: perubahan belum di-commit (pesannya sendiri:
  "uncommitted changes, which are not graded"). Perbaikan: `git add -A && git commit` dulu,
  baru `grade-local`; `--worktree` hanya untuk uji cepat di mesin sendiri.
- **Artefak sesi bisa mendarat di luar repo.** Gejala: repo entri tampak kosong padahal sesi
  build "selesai". Sebab: sesi menulis relatif ke direktori lain (lokasi kit/prompt).
  Perbaikan: cari berkas baru di sekitar repo + folder kerja (`search_files` target `files`),
  pindahkan ke repo, commit — jangan menyimpulkan sesi gagal sebelum artefaknya dicari.
- **`flags nondeterministic` pada practice belum tentu cacat kit.** Gejala: grade-local balas
  `state_mismatch` dan kesimpulannya kit nondeterministik. Sebab: instans practice bisa menarik
  nilai acak tiap start (mis. berkas instans memuat `keys: null`) sedangkan instans final memakai
  nilai tetap. Perbaikan: periksa konfigurasi instans practice; kalau kit tidak memakai jam/acak,
  biarkan apa adanya (jangan "memperbaiki" kit) dan nilai determinisme lewat replay instans final.
- **Kuota dinyatakan habis padahal tidak.** Gejala: mesin lokal bilang 69 entri.
  Perbaikan: hitung hanya baris bertimestamp, lalu percobaan submit nyata.
- **Skor publik vs owner beda 0,7 poin.** Gejala: laporan rank tidak cocok.
  Perbaikan: rank dari daftar publik (mikro/1e6, paginasi penuh), keputusan
  `final` dari owner view.
- **Blind round.** Gejala: leaderboard kosong (`board: hidden`,
  `metrics_withheld`). Perbaikan: baca
  `GET /api/competitions/<slug>/rounds` → `blind_rounds.ranked`, elemen terakhir
  = ronde terbaru; artefak lawan tidak bisa diunduh pada ronde blind.
- **"Skor belum keluar" padahal sudah dinilai.** Gejala: `GET /api/submissions/<id>` membalas
  `status: finished` dengan `scores: []`, dan entri kita tidak ada di halaman pertama daftar.
  Sebab: daftar publik ber**halaman** (`limit` maksimum 100, `next_cursor` wajib diikuti) dan skor
  rendah tidak muncul di halaman 1 — bukan berarti entri hilang. Perbaikan: paginasi penuh, lalu
  bandingkan dengan median/p90 halaman yang sama.
- **Entri timeout = skor 0 untuk SELURUH set, dan mesin penilai ~2x lebih lambat.** Gejala: skor
  practice lokal bagus tapi server memberi angka jauh di bawahnya (atau status `timeout`).
  Ukur wall di box sendiri lalu kalikan ~1,9–2,15x untuk memperkirakan penilai; anggarkan
  **≤45 s lokal untuk batas 60 s** dan pasang penghentian adaptif (berhenti bila sisa waktu <20%).
  Jangan naikkan budget node/iterasi demi kenaikan tipis: entri yang kena wall nilainya nol,
  sedangkan kenaikan 0,7% tidak sepadan. Bila server sudah `resolved`/`not taking submissions`,
  perbaikan setinggi apa pun tidak bisa dikirim — laporkan angkanya, jangan klaim sukses.
- **Repo entri harus repo git SENDIRI, dan berkas hasil generate masuk `.gitignore`.** Gejala:
  `git log` kosong atau menunjuk riwayat folder induk (mis. `/root/.git`), dan `git add -A`
  menembus cap ukuran repo. Perbaikan: `makefun.mjs init` (atau `git init`) DI DALAM direktori
  entri, simpan repo di `<kerja>/repo-<slug>/`, dan gitignore berkas generator (`src.py`,
  cache, `out/` yang besar) — hanya entrypoint + aset yang dinilai yang ikut commit.

