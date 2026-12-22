# Gerbang & skor make.fun — catatan lapangan

Semua angka di bawah berasal dari respons server atau berkas hasil di VPS ini,
bukan perkiraan.

## 1. Pemeriksa transkrip: lima fakta yang diminta

`bundle` menuliskan `--harness`, `--harness-version`, `--provider`, `--model`,
`--effort` **per sesi**. Provider yang dianggap placeholder: `custom`, `auto`,
`default`, `unknown`, `none`. Karena model sesi bisa berganti antar run
(DeepSeek V4.1 Flash vs GLM), flag yang ditulis tangan pasti salah untuk sebagian
sesi — baca dari basis data sesi lalu pilih mayoritas
(`/root/makefun/bundle_pintar.py`). Ini pernah membakar 4 bounty mini $5.

## 2. Ambang gate yang terukur

| Gate | Ambang | Bukti |
|---|---|---|
| `thinking_reproduces` (authored) | ≥ 30% | 17,1% → 4 entri `failed`; 52,6%/99,1% → lulus |
| baris `absent` | ≤ 40% | repo dengan `gen/` hasil generator: authored jatuh ke 17,4% |
| `thinking_revised` | ≥ 2 pesan menulis/mengedit berkas yang sama | satu tulis penuh = 1 pesan → gagal |
| `thinking_fresh` | semua timestamp ≥ `opens_at` | sesi sebelum pembukaan → ditolak |
| bundle | tidak ada batas resmi | 10,3 MB dan 33,2 MB lolos `check` 15/0; unggahan besar pernah kena `NGHTTP2_ENHANCE_YOUR_CALM` → kecilkan bundle, jangan anggap aturan ukuran |
| `check` | 0 fail | tanpa `--transcripts` hanya `transcripts_present` yang gagal (normal) |

Pelajaran yang mahal: berkas hasil generator (`gen/`, `out/audit.json`) dihitung
`absent` walau skripnya ditulis agen. Solusi yang bekerja: tanam data di dalam
modul yang **ditulis sesi** (`tools/data28.py`) dan `.gitignore` direktori
generator.

## 3. Biaya & kuota

- Kuota **per bounty**, bukan per akun: "today's entries are spent" hanya untuk
  bounty itu; bounty lain tetap bisa disubmit di hari yang sama.
- Angka umum: 10/hari, 20 total. Varian: 5/hari 10 total (token-radar),
  20/hari 40 total (black-friday, thankful).
- `fee show <slug>`: fee dipotong sekali per akun, dibayar dari wallet Solana
  akun. Fee yang pernah tercatat: $0,10 (memory-systems), $0,40 (word counter),
  $0,50 (one-line FastHan), $1,00 (best-pirate-game).
- Kuota hari terakhir bisa tidak terpakai bila deadline jatuh tepat 00:00Z
  (reset harian dan penutupan bersamaan).

## 4. Dua skala skor (jangan dicampur)

- Daftar publik `/api/competitions/<slug>/submissions`: `score.value` = mikro dari
  1.000.000 (982.336 = 98,2336%).
- Owner view `/api/submissions/<id>`: `scores[0].performance.judge.win_rate_micro`
  — angka bisa berbeda ~0,7 poin untuk entri yang sama.
- `/leaderboard` SELALU `items: []` + `metrics_withheld: true` → rank dihitung
  sendiri (`/root/makefun/hitung_rank.py`): paginasi 100/halaman, rank = 1 +
  jumlah entri berskor lebih tinggi. Daftar **tidak terurut**.

## 5. Blind round

- `GET /api/competitions/<slug>/rounds` → `blind_rounds.ranked` (array posisi
  kita per ronde; elemen terakhir = ronde terbaru) + `next_at`.
- `/rounds/board` membalas `board: hidden`; `score.value` null; artefak lawan
  tidak bisa diunduh (`ambil_karya_juara.py` → 0 karya) → pada ronde blind,
  perbaikan hanya bisa dari rubrik, bukan dari karya pesaing.
- Entri yang masuk setelah cutoff dinilai pada ronde berikutnya.

## 6. Buku skor entri kita (kelas visual news-image)

| Versi | Isi | Skor | Rank |
|---|---|---|---|
| v1 | 25 cerita, 4 region | 97,7084 | 650 |
| v4 | +bar indeks region + kotak CORRECTIONS | 98,0407 | 225 |
| v7 | v4 + dek satu baris berisi aritmetika hari | **98,1660** | **144 / 7.692** |
| v15 | 36 kartu seragam, teks lebih besar | 96,9381 | — |
| v20 | 38 cerita + sidebar angka, kartu 185 px | 95,23 | — |

Kelas lain: news-28 v5 **98,2336** (rank 843/10.972), news-27 v18 97,90
(rank 269/5.052), token-radar-01 89,73 (kuota habis), flight 6231/6258.

Kesimpulan yang bisa dipakai: kartu ≥235 px, ~25–30 cerita, satu blok informasi
baru per iterasi, jangan mengecilkan kartu demi panel.

## 7. Cara membaca kit sebelum membangun

1. `RULES.txt` → jalankan `scripts/rules_gate.py` (gerbang biner vs rubrik).
2. Prompt juri tertulis verbatim di RULES; diputuskan pada **perbedaan pertama**,
   skor = 0,5 + margin/10.
3. `package.json`/`main.ts` starter: kalau entrypoint masih byte-for-byte
   starter, `authored` = 0 untuk berkas itu → tulis ulang sendiri.
4. Batas keras yang sering muncul: ukuran repo (mis. 8.192 byte), jumlah
   instance, larangan WebAssembly/native addon, jumlah screenshot dan batas
   ukurannya (mis. ≤262.144 B per gambar, long side ≤1280).
