# Membaca hasil: siklus status, angka juri, dan arti `finalist`

## Membaca hasil: siklus status, angka juri, dan arti `finalist`

Entri tidak dinilai seketika. Urutan status: `submitted` → `preparing` → `checked` (gate lolos) → `running`
(dinilai) → `scored`/`finished`. Selama masih `submitted`/`preparing`/`running`, entri **bukan gagal** — server
yang meminta "do not resubmit"; kirim ulang justru membakar kuota. Poll, jangan kirim lagi.

Endpoint yang dipakai untuk memantau (API key di header, urllib cukup):

| tujuan | endpoint | field penting |
|---|---|---|
| tahap berjalan | `/api/submissions/<id>/status` | `stage` |
| angka juri | `/api/submissions/<id>` | `scores[].performance.judge` → `win_rate_micro`, `interval_low_micro`/`interval_high_micro`, `wins`/`draws`/`losses`, `matches`, `finalist`, `provisional` |
| rekor akun | `/api/profiles/<handle>` | `record` → `competitions_entered`, `placed`, `best_placement`, `prize_usd` |
| papan | `/api/competitions/<slug>/leaderboard?limit=100` | `entries[].rank`, `entries[].display.judge`, `display.bytes` |

Batas pembacaan papan: `limit` >100 ditolak dan tidak ada `next_cursor` yang bisa ditelusuri, jadi rank di luar
100 teratas **tidak terbaca dari leaderboard**. Untuk entri di luar 100, satu-satunya angka resmi adalah
`record.best_placement` di profil + `win_rate_micro` per submission. Jangan mengarang rank dari selisih skor.

**Rate tinggi ≠ dibayar, dan rekor tanpa kalah ≠ rate tinggi.** `win_rate_micro` adalah **rata-rata dua panggilan
per game** (tiap panggilan memberi 0,5 + margin/10), bukan rasio menang/kalah. Karena itu 12 menang · 0 seri ·
0 kalah bisa tetap **90,33%**, sementara 10 menang · 2 seri · 0 kalah = **96,80%**: yang dinilai seberapa tebal
margin tiap panggilan, bukan berapa game dimenangkan. Jangan memprediksi rate dari kolom `wins/losses`; baca
`win_rate_micro` dan `interval_*`.

Konsekuensi operasional: jangan menghabiskan kuota untuk "sedikit lebih baik" (tambah satu tabel, geser satu
label). Perbaikan yang layak kuota adalah lompatan isi yang mengubah kriteria pertama, bukan polesan.

> Dipindah ke `references/kelas-ringkasan-harian-gambar-berita-sum-up-the.md` — detail topik ini tidak lagi memakan konteks tiap muat.

