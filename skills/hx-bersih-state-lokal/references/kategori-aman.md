# Kategori aman vs berisiko

Aman: `*.log` (truncate), `*.tmp` >2 hari, `node_modules/.cache`, `~/.cache/pip`, worktree yatim (`git worktree prune`), arsip >30 hari.
Berisiko: sesi aktif (`~/.hermes/sessions`), database (`.db`, `*.sqlite`), `node_modules` hidup, `~/.cache/ms-playwright` bila masih dirujuk, berkas `.env`/kunci.
Aturan: bila ragu → cadangkan dulu; bila berkas sedang ditulis (`lsof` menunjukkan proses) → truncate, jangan hapus.
