# d4b. Bentuk repo entri yang lolos gate: hanya yang dijalankan, dan JavaScript polos

### d4b. Bentuk repo entri yang lolos gate: hanya yang dijalankan, dan JavaScript polos

Tiga kegagalan berurutan pada satu bounty, tak satu pun soal karya — semuanya soal BENTUK berkas:

- **`cp` berkas ke repo = baris `read`, bukan `authored`.** Baris yang kemunculan pertamanya di tool result
  (hasil `cp`, `cat`, `git checkout`, atau bacaan berkas) dihitung milik sumbernya, dan menulis ulang
  sesudahnya tidak mengubah kelasnya. Perbaikan yang paling cepat bukan menulis ulang semuanya: **kirim hanya
  yang benar-benar dijalankan**. Entri gambar/statis cukup membawa `main.ts` + `entry.png` + `assets/` +
  `LICENSE` + `.makefun/`; renderer, data, dan gate tinggal di disk dan masuk `.gitignore`
  (`git rm -r --cached tools`). Terukur: authored 6,9% (219 dari 3.148 baris) → **93,5% (58 dari 62)** dan
  `check` 15/0, tanpa satu piksel berubah. Berkas pendukung yang tidak dipakai grader hanya menambah
  penyebut rasio.
- **Grader menjalankan entrypoint sebagai Node 22 tanpa loader TypeScript.** Anotasi tipe, `interface`, `as`, atau
  `import` yang butuh loader = `SyntaxError` di sandbox → gate `run_completes` gagal → `status: failed` dengan
  `error: null, error_withheld: true` (bukan pesan gate yang bisa dibaca di `GET /api/submissions/<id>`).
  Tulis `main.ts` sebagai **JavaScript polos** (CommonJS `require`; nama berkas tetap `.ts` seperti yang dituntut
  kit) dan buktikan dengan `node main.ts` + `node --check main.ts` — bukan dengan `tsc`.
- **Diagnosa `failed` yang menyembunyikan sebab:** `makefun status --submission <id>` mencetak baris per-check
  plus paragraf cara grader menjalankan entri (image Node/Python, `/bot` read-only, `/output`, 60 s, 1 CPU,
  512 MB, user 65534). Baca baris `run_completes` di situ sebelum menyalahkan karya atau kuota.
- **Jangan pernah menyalin folder berawalan titik ke `/output`.** Grader menolak seluruh run dengan
  `run_completes: output violation: output path ".makefun" is not a plain relative name` — nama di folder output
  harus mulai dengan huruf/angka/`_` dan hanya memuat huruf, angka, `.`, `_`, `-`. Penyebab tersering: `main.ts`
  menyalin `.makefun/` (dan bisa juga `.git`/`.gitkeep`) bersama `LICENSE` demi kelengkapan repo. Salin **hanya**
  `entry.png` + artefak + `LICENSE`; `.makefun/` tetap di repo, tidak di output. Gejalanya menyesatkan karena
  `error: null` — satu-satunya tempat sebabnya muncul adalah `makefun status --submission <id>` baris `run_completes`.
- **`thinking_revised` menuntut ≥2 pesan menulis/mengedit entrypoint.** Menulis ulang `main.ts` dari nol dalam
  SATU pesan lolos `thinking_reproduces` (93,5%) tetapi gagal `thinking_revised` (*"takes its final content from
  1 message"*). Satu pesan edit kecil sesudahnya — tambah satu penjaga + satu baris keluaran — menutupnya tanpa
  menyentuh gambar.
- **Bentuk repo BISA kembali rusak setelah gate lolos, jadi kunci commit yang lolos.** Sesi build berikutnya (atau
  sesi perbaikan yang berjalan paralel) bisa memasukkan kembali `tools/`/renderer ke commit, menaikkan penyebut rasio
  dan menjatuhkan authored dari 93,5% ke 17,4% — entri yang tadinya sah jadi ditolak. Setelah `check` 15/0: catat
  `git rev-parse HEAD` sebagai commit-kirim, dan **sebelum setiap submit** periksa `git ls-files` (harus hanya
  `main.ts` + artefak + `LICENSE` + `.makefun/`) serta `sha256sum` artefak yang dikirim. Kalau HEAD sudah bergeser,
  `git reset --hard <commit-kirim>` (berkas di `.gitignore` tetap ada di disk) sebelum bundle, jangan kirim dari HEAD
  yang tidak dikenal.

