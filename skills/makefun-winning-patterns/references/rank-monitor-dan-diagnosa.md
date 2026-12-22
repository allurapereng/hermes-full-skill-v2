# Pemantau rank + belajar dari leaderboard

Tujuan: setiap perubahan status/rank memicu notifikasi yang **sudah berisi diagnosis**, dan tiap diagnosis
disimpan sebagai riwayat supaya bisa dibandingkan antar putaran. Tanpa ini, entri "terkirim" tetapi kita buta
apakah ia naik, tenggelam, atau gagal gate.

## Bentuk API (bedakan dua endpoint!)

| endpoint | daftar entri ada di | catatan |
|---|---|---|
| `/api/competitions/<slug>/leaderboard?limit=100` | **`d['entries']`** (level atas) | 0,3 MB; tanpa `limit` bisa 50+ MB |
| `/api/competitions/<slug>/results` | `d['board']['entries']` | hanya bounty resolved, maks 10 teratas |

Jebakan yang membuat pemantau buta: membaca `board.entries` pada `/leaderboard` menghasilkan `[]` **tanpa
error** → rank selalu `None` → notifikasi berbunyi "tidak ada perubahan" selamanya. Tulis pembacaan defensif:
`lb.get('entries') or ((lb.get('board') or {}).get('entries') or [])`.

Field per entri: `handle`, `title`, `submission_id`, `rank`, `display.{judge,bytes,valid,build_wall_ms}`.
Untuk entri kita sendiri, cocokkan **`submission_id`**, bukan hanya handle (satu akun bisa punya beberapa entri;
handle saja memberi rank entri lain).

## Alur pemantau

1. Kumpulkan `submission_id` unik dari ledger hasil (mis. `hasil.jsonl`).
2. `GET /api/submissions/<id>` → `status`, `error`, `scores`; simpan cuplikan pendek.
3. Ambil leaderboard per slug (cache per putaran, satu request per slug).
4. Bandingkan `(status, rank)` dengan state; kirim Telegram **hanya bila berubah**.
5. Selalu lampirkan satu blok diagnosis untuk entri yang rank-nya bergerak.
6. Tulis riwayat append-only (`rank-riwayat.jsonl`) + tabel ringkas (`RANK.md`) supaya tren bisa dibaca tanpa API.

## Algoritma diagnosis (bandingkan dengan 5 teratas)

Ambil median top-5 untuk tiga sumbu yang bisa diperbaiki, lalu klasifikasikan:

| sumbu | ambang | artinya |
|---|---|---|
| skor juri (`display.judge`) | kita < 95% median top-5 | isi karya kurang; judul bukan penyebab |
| panjang judul | kita > max(60, 1,4 × median top-5) | judul terlalu panjang/bertele |
| ukuran dossier (`display.bytes`) | kita > 1,5 × median top-5 | dossier kebesaran (hanya menentukan saat skor seri) |
| jargon di judul | `fitted`, `optimized`, `net-of-class`, `banded claims` | terbaca internal, bukan citra |

Jika tidak ada sumbu yang menonjol tetapi rank > 50, diagnosisnya: *komponen permukaan setara, selisih ada pada
isi karya* → tindakan: tambah bukti baru DI DALAM karya (uji kedua, angka out-of-sample, tabel hasil), bukan
ganti judul. Jika rank ≤ 50 → pertahankan bentuk, jangan ubah gaya; naikkan hanya dengan bukti baru.

Keluaran: `BELAJAR-RANK.md` (terbaru, untuk dibaca manusia) + `BELAJAR-RANK.jsonl` (riwayat untuk tren).

## Jebakan implementasi

- Jangan memakai `any("judul" in x for x in salah)` untuk memilih saran: kalimat diagnosis lain juga memuat kata
  "judul" sehingga saran yang salah ikut terpilih. Cocokkan awal kalimat (`x.startswith("judul")`).
- Notifikasi berisi daftar mentah (`❌ CHECK GAGAL — judul / id / [alasan]`) tidak berguna: kelompokkan per kelas
  kegagalan, tampilkan **satu** contoh teks galat dari server, dan satu tindakan per kelas.
- Batasi jumlah entri yang dianalisis per putaran; analisis penuh untuk ratusan submission menghabiskan waktu
  dan kuota API. Prioritaskan yang statusnya baru berubah.
