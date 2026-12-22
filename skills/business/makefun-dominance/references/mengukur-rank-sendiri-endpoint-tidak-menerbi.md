## Mengukur rank sendiri (endpoint tidak menerbitkannya)

`/leaderboard` sering balik `items: []` + `metrics_withheld: true`, bahkan dengan API key. Rank dihitung sendiri:
paginasi **penuh** `GET /api/competitions/<slug>/submissions?limit=100&cursor=<next_cursor>` (maksimal 100 per
halaman), urutkan `score.value`, lalu `rank = 1 + jumlah entri dengan skor lebih tinggi`; bila ada skor kembar,
tulis **rentang** (mis. `536–620`), jangan satu angka karangan.

Tiga jebakan yang membuat angkanya salah:
- **berhenti di halaman ke-80** → kolam 30 ribu baru terbaca 8 ribu, "top" jadi palsu; sapu sampai `next_cursor` habis;
- **mencampur dua skala**: daftar publik memakai mikro/1e6 (774183 = 77,42%), sedangkan owner view
  (`/api/submissions/<id>` → `scores[].performance.judge.win_rate_micro`) bisa berbeda angka untuk entri yang sama —
  pakai owner view untuk kualitas entri, daftar publik untuk rank, jangan campur;
- **cache lama**: entri baru tidak ada di cache, jadi panen ulang sebelum melaporkan rank ke operator.

