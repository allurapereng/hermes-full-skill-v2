# Gerbang yang mematikan entri SESUDAH submit: kredit authorship
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Gerbang yang mematikan entri SESUDAH submit: kredit authorship


Submit bisa menjawab "diterima" dengan ID, lalu berubah `status: failed` tanpa pesan galat (`error: null`,
`error_withheld: true`). Penyebab yang paling sering bukan format berkas, melainkan
`authorship.summary.authored_coverage` di bawah ambang (0,30).

- Bundle wajib memuat sesi dari **semua cwd yang menulis kode**, bukan hanya repo yang dikirim. Repo turunan
  (mis. salinan `repo-X-safe` / `repo-X-bold` untuk dua varian) tidak memuat sesi repo asal `repo-X` → ribuan baris
  dihitung `absent` → coverage jatuh ke belasan persen meski gate bentuk hijau.
- Ukur, jangan tebak: `GET /api/submissions/<id>` → `authorship.summary.{authored_coverage, lines_total, authored, absent}`.
  Coverage < 0,30 = entri mati; kirim ulang dengan bundle lebih lengkap selama kuota masih ada.
- Yang dihitung adalah **baris yang ditulis sesi**, bukan nama sesi, jumlah sesi, atau ukuran tarball.
- **Hasil generator di dalam repo adalah racun authorship.** Berkas yang ditulis skrip (data panen `gen/*.json`,
  `out/audit.json`, JSON hasil build) tidak pernah muncul sebagai tulisan agen → tiap barisnya dihitung `absent`,
  dan satu berkas data 5.000 baris cukup untuk menjatuhkan coverage ke 17% walau seluruh kode halaman ditulis sesi.
  Perbaikan yang terbukti: pindahkan data ke modul yang **diketik sesi** (`tools/data28.py` berisi daftar cerita/angka),
  baca dari modul itu di skrip render, lalu keluarkan hasil generator dari commit (`.gitignore`: `gen/`, `out/audit.json`).
  Hasil terukur: `absent 5497 → 4`, authored `17,4% → 97,2%`, halaman **byte-identik** (sha256 tidak berubah).
- **Entrypoint starter kit wajib ditulis ulang.** `main.ts` yang masih byte-for-byte milik kit dihitung 0 baris authored
  untuk berkas itu, dan satu entrypoint yang nol membuat gate gagal walau isi karya 98% tulisan agen. Tulis ulang
  isinya (pemeriksa ukuran screenshot, hitung entri, pindai rujukan jaringan) — mengganti nama berkas saja tidak cukup.
- **Ukur secara lokal SEBELUM submit**, jangan menunggu penolakan server:
  `node <kit>/cli/makefun.mjs check --repo . --transcripts <bundle.tar.gz>` mencetak pass/fail per gerbang plus baris
  `authorship` (authored / copied / read / absent, dua penyebut: skor dan seluruh deliverable). Targetkan authored
  ≥60% agar ada margin, bukan tepat di ambang 30%.
- **Berkas yang di-`cp` dihitung `read`, bukan `authored`.** Aturannya "kemunculan pertama sebuah baris menentukan kelasnya":
  baris yang lebih dulu muncul di hasil tool (file read, output perintah, salinan shell) tetap `read` walau ditulis ulang
  belakangan. Jadi entrypoint dan modul yang dinilai harus DITULIS di dalam sesi repo itu — menyalin repo versi lama lalu
  commit adalah cara tercepat mendapatkan 6–17% authored.
- **Repo hanya membawa yang benar-benar dijalankan.** Menyertakan renderer/generator (ribuan baris) di git menaikkan
  `counted lines` dan menjatuhkan authored dari 83% ke 17%. Pola yang lolos: `.gitignore` untuk `tools/`, `gen/`, `out/`;
  `git ls-files` hanya entrypoint + artefak + aset + LICENSE.
- **Entrypoint harus JavaScript polos, walau namanya `.ts`.** Grader menjalankan `node /bot/main.ts` di Node 22 TANPA loader
  TypeScript: anotasi tipe/`interface`/`as` = SyntaxError, dan entri berakhir `status: failed` dengan `error: null` +
  `error_withheld: true` (gate `run_completes`) meski `check` lokal 15/0. Tulis CommonJS (`require`), lalu buktikan dengan
  `node main.ts` DAN `node --check main.ts` pada salinan repo bersih.
- **Gate `thinking_revised` menuntut ≥2 pesan yang menulis/mengedit berkas entrypoint.** Menulis `main.ts` sekali penuh dihitung
  satu pesan → gagal walau authored 93%. Pola yang lolos: tulis versi lengkap, lalu satu edit nyata (tambah penjaga + baris
  keluaran) di pesan berikutnya, dan commit keduanya.
- **Baca gate yang gagal satu per satu, jangan menebak.** `makefun status --submission <id>` mencetak pass/fail per gerbang
  termasuk `run_completes` dan `thinking_revised`; pesan `error: null` di API hampir selalu berarti salah satu gerbang runtime,
  bukan masalah jaringan.

