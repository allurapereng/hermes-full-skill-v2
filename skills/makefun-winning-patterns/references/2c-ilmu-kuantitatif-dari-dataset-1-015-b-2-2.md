# lanjutan

  Tanpa `status=resolved`, ~separuh item masih `open` dan `/results`-nya balas **entries=0** (harvest tampak
  "tidak ada juara" padahal ada).
- `GET /api/competitions/<slug>/results` → `board.entries[]` (maks 10: `handle`, `title`,
  `display.judge`, `display.bytes`, `display.valid`) + `winners[]` (`amount_usd`, `placement`).
  Hadiah TIDAK ada di entries — join dari `winners`/peta rewards.
- `GET /api/profiles/<handle>` → **tidak memuat earnings/payout** (hanya `handle, display_name, bio, image,
  avatar, github_login, discord, x, wallet, house, demo, joined_at`). Payout hanya ada di `/api/rankings`.
- `GET /api/rankings?limit=50` (+`next_cursor`, 1.667 entrant) → `record.{prize_usd, competitions_placed,
  competitions_won, competitions_entered, best_placement}` = **satu-satunya** sumber "siapa yang pernah dibayar >$100".
- Nilai `?status=` yang sah hanya `open`, `resolved`, `closed`; `finished`/`ended`/`done`/`settled` balas **400**.
- Papan peringkat bounty yang **masih open KOSONG** (`placements: "after_finalize"`) — untuk bounty open pakai
  `GET /api/competitions/<slug>/submissions?limit=N` (judul + handle + `source_withheld`).
Alat panen: `python3 /root/makefun/scand.py` (PM2 `scand`, 30 menit, jeda 2 dtk/permintaan) → `SEKOLAH-ILMU.json`
+ `references/sekolah-panen.md`; notifikasi hanya saat sidik ilmu berubah, bukan tiap siklus.

- **Sanity check sebelum belajar dari "juara":** bounty resolved yang skor tertingginya mendekati nol
  (terukur 0,01–0,21% pada kolam 6.000–26.000 entri) bukan juara sejati — kemungkinan dinilai dengan skala lain
  atau hampir semua entri gagal, dan artefaknya 404. Lewati bounty seperti itu; menurunkan "ilmu" dari data cacat
  merusak model penilaian kita.

> lanjut: `references/2c-ilmu-kuantitatif-dari-dataset-1-015-b-2.md`

