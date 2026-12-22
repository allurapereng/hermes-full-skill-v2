# lanjutan

0,986 pada repo yang ditulis ulang, 0,171 pada repo yang hanya disalin).

**Bila operator bilang "entri begitu sudah jadi", pasang penunggu commit — jangan menunggu manual.** Skrip kecil:
loop `git -C <repo> rev-parse HEAD` tiap ±20 detik sampai berubah dari HEAD lama, tunggu worktree bersih, lalu
bundle (semua sesi repo) + `submit` dengan sha penuh; berhenti sendiri setelah 1 jam tanpa commit. Bukti yang
dilaporkan adalah **nomor submission**, bukan pesan "menunggu".

**Kit harus ≥ level server.** `submit`/`status` mencetak `this kit copy is level N and https://make.fun is at
level M`; selama N < M unduh ulang (`curl -sSL "https://make.fun/c/<slug>/kit" | tar xz` ke direktori baru) sebelum
bundle — kit lama melewatkan format yang dibaca server dan kegagalannya tidak muncul sebagai error yang jelas.

**Check lokal lulus ≠ diterima server.** Dua tanda tangan kegagalan yang paling sering, dan artinya:
- `the entrypoint main.ts has no authored line (72 counted: 0 absent)` → **bundle yang dikirim tidak memuat
  sesi yang menulis entrypoint**. Bundle harus dibangun dari sesi yang benar-benar menyentuh repo itu, bukan
  dari sesi mesin lain yang kebetulan berjalan di jam yang sama.
- `takes its final content from 1 message` → lihat §4 (dua tulis penuh).
Setelah submit, baca `error` dari `GET /api/submissions/<id>` — jangan menebak dari status `failed`.


