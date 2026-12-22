# 3. ENGINE

## 3. ENGINE
`bot/futures_bot.py` (PM2 `futures-bot`, 60 dtk): paper default, live ditolak tanpa API key; rejim 4H -> skor setup -> gate -> entry paper -> SL/TP -> state + ledger. Saklar `state/PAUSED`, `state/KILL`, `state/params_override.json`.

Aturan operasional yang sudah terbukti:
- **Saklar PAUSED harus diperiksa SEBELUM cabang entry**, bukan sesudahnya. Cek `os.path.exists(state/PAUSED)`
  di depan `if not pos:` — kalau ditempel di akhir siklus, bot tetap membuka posisi sekali lagi setelah tombol OFF.
- **Status PM2 `online` bukan bukti kerja.** Bukti = baris log baru (`harga=… regime=… pos=… eq=…`) dan
  `state/bot_state.json` yang `last_cycle`-nya bergerak.
- **Parser YAML mini wajib membuang komentar inline** (`re.sub(r"\s+#.*$", "", line)`) sebelum konversi angka.
  Tanpa itu `min_setup_score: 7   # skor…` gagal `int()` dan seluruh siklus mati dengan `PAUSE_DATA`.
- Jangan menulis `root, stack = {}, [(-1, root)]`: RHS dievaluasi sebelum assignment, jadi `root` masih lokal-belum-ada
  → `UnboundLocalError`. Pisahkan dua baris.
- Override dari panel **di-merge per bagian** (`risk`, `gates`, `exec`), bukan menimpa seluruh dict — kalau tidak,
  satu perubahan dari web menghapus semua kunci lain di bagian itu.
- Mode **live** hanya aktif bila API key ada DAN **terverifikasi**; bila tidak: `paused=True`, status `LIVE_BLOCKED`,
  `live_note` berisi alasan, dan order tidak dikirim.
- **Status `LIVE_BLOCKED` harus ditulis SETELAH semua penilaian status lain.** Kalau guard diletakkan di tengah siklus
  lalu di bawahnya ada `status="RUN_NORMAL"` (atau cabang DD/KILL), status blokir tertimpa dan panel berbohong
  "RUN_NORMAL" padahal order nyata ditolak. Pola benar: `live_ok=False` saat kunci gagal → di akhir siklus
  `if not live_ok: status="LIVE_BLOCKED"`.

> Dipindah ke `references/3b-verifikasi-kunci-bursa-berlapis-jangan-menyal.md` — detail topik ini tidak lagi memakan konteks tiap muat.

