# 1. Prosedur (8 langkah, urut)

## 1. Prosedur (8 langkah, urut)

1. `curl -sSL "https://make.fun/c/<slug>/kit" | tar xz` — kit harus level yang
   sama dengan server; kit lama gagal senyap ("level N and https://make.fun is at
   level M").
2. Jalankan `python3 ~/.hermes/skills/business/makefun-rules-gate/scripts/rules_gate.py --rules RULES.txt --repo <repo>`
   → tabel gerbang + laporan pass/fail lokal.
3. `makefun.mjs fee show <slug>` → `You: not paid` = entri ditolak sampai fee
   dibayar dari wallet Solana akun (USDC di chain lain tidak bisa dipakai).
4. Kuota: satu percobaan submit, baca jawaban server. "today's entries are spent"
   = habis untuk bounty **itu**; kuota per bounty, bukan per akun.
5. Repo: root commit harus `.makefun/freshness.json` sendirian (dari
   `makefun.mjs init --keypair`). Repo hasil `cp` ditolak `freshness_missing`.
6. Bundle transkrip: semua sesi ber-`cwd` repo, bukan hanya sesi terakhir.
   **Sesi build harus DIMULAI dari dalam repo** (`cd <repo> && hermes -z "$(cat prompt)" --yolo`).
   cwd direkam saat sesi dibuat, jadi sesi yang dijalankan dari `/root` lalu menulis ke
   `/root/makefun/repo-X` tercatat `cwd=/root` dan tidak akan pernah terpilih oleh filter repo —
   akibatnya `thinking_in_window` + `thinking_reproduces` gagal walau karyanya sempurna.
7. `check --kit . --repo <repo> --transcripts <tar>` harus **0 fail**
   (tanpa `--transcripts` yang gagal hanya `transcripts_present` — itu normal).
8. Submit pada detik-detik pertama setelah reset harian (tie-break = receipt
   lebih awal), dengan `--commit` sha **40 karakter penuh**.

