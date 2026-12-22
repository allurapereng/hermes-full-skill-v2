# Juara 1 bounty make.fun > $12 — data 26 Nov 2026

Sumber: `GET /api/competitions?status=resolved|open|closed` → `/results` (board.entries[0]) dan
`/leaderboard?limit=3` untuk yang masih open. Alat: `/root/makefun/panen_juara_besar.py`.
Hasil mentah: `/root/makefun/riset-juara-besar/JUARA.jsonl` (115 bounty) + `RINGKAS.md`.

## 1. Siapa yang menang (bukan teori)

| handle | juara 1 | catatan |
|---|---|---|
| icantcodefyi | **11** | paling banyak; seri harian + mini + program |
| superskie | 7 | bounty $30–250 |
| gentle-badger-68 | 3 | first-mover di kolam kecil |
| kiencx | 3 | termasuk token-radar ($1.325) |
| zor-vink | 2 | **tapi termahal**: gta6 $1.666 |

Pelajarannya bukan "kirim banyak", tapi: **satu karya besar yang lengkap** (zor-vink: 5 entri, 2 menang, $923)
mengalahkan volume (kiencx: 226 entri, 5 menang, $105).

## 2. Bentuk judul juara (115 sampel)

- median **43 karakter**, rentang 5–198.
- **32/115 memakai `:`**, **43/115 memuat angka**.
- Bounty besar memakai pola `NAMA: spesifikasi berangka yang bisa diperiksa`:
  - `PUERTO ZAFIRO: Sundown Syndicate — sun-soaked open-world crime: **36 story missions**, 5-star PZ…`
  - `Emberline: Kilnworks, a **5v5** plant-and-defuse tactical FPS`
  - `Big Top Brainrots: Grand Opening — **60** carnival brainrots, **8** rarities, **8** mutations`
  - `Gentle Ghost: **zero-dependency** pump.fun launcher`
  - `Launch Radar v4: every value term **fitted and tested held-out twice**, token odds from the peer…`
- Kata yang sering muncul: `stories`, `regions`, `dated`, `picture` (seri news), `with`, `exact`, `rival`, `check`.

**Aturan yang diturunkan**: judul bounty besar = NAMA + 2–4 angka yang benar-benar ada di karya.
Jangan memendekkan; angka adalah janji yang bisa diperiksa juri.

## 3. Apa yang membuat mereka menang (dari judul + brief)

| kelas | yang menang | bukti dari judul |
|---|---|---|
| game 3D | **skala isi**: misi, senjata, peta, mode | `36 story missions`, `5v5`, `60 brainrots, 8 rarities` |
| program/v1 | **metode yang diuji**: fitted, held-out, diverifikasi | `every value term fitted and tested held-out twice` |
| situs/data | **angka + tanggal**: setiap klaim bertanggal | `N dated stories, M regions` |
| alat/kripto | **nol dependensi**: bisa dijalankan tanpa apa pun | `zero-dependency pump.fun launcher` |
| promosi/invite | **satu ajakan yang jelas**, bukan daftar fitur | `The make.fun arcade — an invite ad` |

## 4. Yang HARUS kita tiru (dan sudah terbukti di lapangan kita)

1. **Isi > kosmetik.** v11 news (37 cerita bergambar, bertanggal) = 97,14%; 6 versi teks = 93,69–96,80%.
2. **Angka di judul harus ada di karya.** Kita pernah menulis "dated" padahal 0/31 bertanggal — itu cacat
   yang harus ditangkap sebelum kirim (cek `judul vs data`).
3. **Satu mekanisme baru per iterasi**, dan **jangan kirim bila tidak lebih baik**: v12 turun 2,00 poin karena
   menukar ruang headline demi label; token-radar v4 turun 0,80 karena model R² 0,16.
4. **Pilih final terbaik** (`makefun final <slug> <id>`) — Force_Last bukan takdir. Kita memulihkan
   news 95,14 → 97,14 dan news-25 97,14 → 97,34 hanya dengan pick.

## 5. Peta tugas → skill (dipakai sebelum kerja)

| tugas | skill utama | alat |
|---|---|---|
| image/news harian | `editorial-illustration` + §2k skill ini | `tools/ikon_pustaka.py`, `palet_pustaka.py`, `edit_foto.py`, `isi_tanggal.py` |
| program/v1 (radar, backtest) | §5 skill ini | `repo-tr` + `verify.mjs` + `holdout` |
| game 3D | **`makefun-3d-game`** (baru) | three.js satu berkas, `shot_chase.py` |
| situs/data | `makefun-site-bounty` (baru) | `repo-stat` + `dossier` |
| one-line/mini | §1–2i skill ini | — |
| engagement X | `references/x-engagement-bounty.md` | `x_pantau.py` |

Jika sebuah tugas tidak punya baris di tabel ini, **jangan mulai menulis kode**: cari skill dulu, dan bila
benar-benar tidak ada, tulis skill-nya dari pelajaran lapangan (bukan dari tebakan).
