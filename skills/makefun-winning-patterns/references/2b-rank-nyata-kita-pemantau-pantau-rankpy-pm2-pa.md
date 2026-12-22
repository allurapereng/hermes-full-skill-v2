# 2b. Rank nyata kita (pemantau `pantau_rank.py`, PM2 `pantau-rank`)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 2b. Rank nyata kita (pemantau `pantau_rank.py`, PM2 `pantau-rank`)


| kompetisi | status | rank | total |
|---|---|---|---|
| news-image-20261125 | finished | **584** | 4.895 |
| news-image-20261123 | finished | 1.527 | 16.492 |
| best-cooking-game-20261125 | finished | 4.281 | 5.848 |
| token-radar-01 (lama) | cancelled | – | superseded oleh entri lebih baru akun ini (Force_Last) |

Pelajaran: entri **valid** kita pernah menembus 12% teratas (584/4.895). Yang membunuh entri lain bukan
kualitas isi, tapi gate `thinking_revised`/`thinking_reproduces` dan `superseded` (Force_Last: entri terakhir
adalah final — jangan submit versi lebih buruk setelah yang lebih baik).

**Cara melaporkan rank tanpa menipu (diminta operator: "jujur tidak ditutup"):**
- `GET /api/competitions/<slug>/leaderboard?limit=100` sering balas `items: []` + `metrics_withheld: true` — bahkan
dengan `Authorization: Bearer <api key>` — jadi ia **bukan** sumber rank yang bisa dipakai. Rank numerik dihitung
sendiri dari skor server: `GET /api/competitions/<slug>/submissions?limit=100[&cursor=...]` (maks 100/halaman,
paginasi sampai `next_cursor` habis); tiap item memuat `score.value` (mikro win-rate) dan `rank` (null selama hasil
belum diputuskan). **Daftar submission tidak diurutkan menurut skor** — juara bisa berada di halaman ke-180, dan
entri sendiri bisa tidak muncul di ribuan entri pertama. Karena itu rank hanya sah dari paginasi penuh
(`next_cursor` sampai habis); kalau belum habis, tulis "tidak terhitung" beserta berapa entri yang tersapu,
jangan menaksir. Rank = `1 + jumlah entri dengan skor lebih tinggi`, dilaporkan sebagai **rentang**
(`230..261 dari 4.490`) — entri berskor identik tidak bisa dipisah tanpa tie-break resmi, jadi angka tunggal =
karangan.
**Arah metrik WAJIB dibaca dari RULES sebelum mengurutkan — sebagian bounty dibalik.** Bounty yang dinilai CPU
memakai `cpu_us` (**kecil lebih baik**): rank = `1 + jumlah entri dengan skor LEBIH KECIL`, dan skor ditulis
sebagai detik (`0,83 s`), bukan persen. Membalik arah membuat seluruh laporan salah tanpa error: terukur 1,37 s
disebut "rank 5.477" padahal sebenarnya 1.489, dan 0,83 s (terbaik kita) disebut "paling buruk". Cek kata di
papan/RULES — `cpu_us`, `ms`, `bytes` = kecil menang; `win_rate`, `score`, `%` = besar menang — lalu pakai
`python3 scripts/hitung_rank.py <slug> --kecil` untuk kelas waktu. Untuk CPU/waktu, skor mentah yang benar ada di
`GET /api/submissions/<id>` → `scores[0].performance.timing.median_cpu_us`, bukan di `score.value` daftar publik. Alat: `python3 /root/makefun/hitung_rank.py <slug>` (cache `cache-sub-<slug>.json`, ±200 request untuk
kolam 20 ribu); salinan portabelnya ada di `scripts/hitung_rank.py` skill ini. Jangan menyimpulkan posisi dari `submissionCount`.
Pemantau otomatis: `rank_watch.py` (PM2 `rank-watch`, tiap 15 menit) mengecek skor entri terdaftar, menghitung
rank, dan mengirim Telegram **hanya saat angka berubah**. Kalau rank keluar `belum` padahal skor sudah ada, itu
artinya entri baru belum masuk cache — hapus cache lalu panen ulang; jangan dilaporkan sebagai "belum dinilai".
- **Dua sumber skor, angkanya BERBEDA — jangan dicampur dalam satu tabel.** `GET /api/submissions/<id>` (owner
  view) memberi `scores[0].performance.judge.win_rate_micro`; daftar publik `/submissions` memberi `score.value`.
  Terukur di satu bounty: entri yang sama terbaca **97,90% di owner view** dan **97,21% di daftar**, sementara
  entri lain terbaca 97,21% vs 97,60%. Keputusan `final` WAJIB dari owner view; rank boleh dihitung dari daftar
  tetapi tulis **"perkiraan dari daftar publik"** — menyebut satu angka tanpa sumbernya = laporan yang tidak bisa
  dipertanggungjawabkan.
- **Kolamnya juga tumbuh cepat pada seri harian** (4.490 → 5.052 → 7.071 → 7.288 dalam belasan jam), jadi rank tanpa
  penyebut = angka mati. Selalu tulis `rank X..Y / N ber-skor (kolam M)` dan panen ulang cache sebelum melapor;
  cache 6 jam bisa membuat entri baru tampak "belum ber-skor" padahal sudah.
- **Skor bergerak antar ronde.** Entri yang sudah `finished` masih berubah saat pertandingan bertambah (97,90 →
  97,21 dalam beberapa jam; entri lain naik 97,21 → 97,60). Karena itu "rekor tertinggi" bersifat sementara:
  pilih `final` dari pembacaan terbaru, dan periksa ulang SEMUA entri sekali lagi sebelum deadline — bukan sekali
  di awal lalu dipakai sebagai kesimpulan akhir.
- Bounty blind round: rank hanya dari `GET /api/competitions/<slug>/rounds` (per round, setelah cutoff); sebelum itu
  tulis "belum ada rank", bukan "menunggu" tanpa tanggal.
- Skor kosong **bukan nol**. Entri `finished` tanpa `win_rate` ditulis **`n/a`**; menuliskannya `0,00%` adalah
  kesalahan laporan yang membuat karya terlihat gagal.
- Laporkan juga yang gagal: jumlah entri `failed`/`cancelled` per bounty, final pick yang sedang aktif, dan prize
  yang benar-benar diterima. Sembunyikan satu baris = laporan tidak bisa dipercaya.
- Alat: `python3 laporan_rank.py` → `LAPORAN-RANK.md` (semua id, status, W/D/L, sumber kiriman).

**Force_Last BISA dibatalkan: pakai `final` pick.** RULES tiap bounty: *"your final entry is your most recent
submission with a receipt before the deadline, unless you pick an earlier finished entry of yours as your final"*.
```
node cli/makefun.mjs final <slug> <submission_id>   # pilih entri lebih awal sebagai final
node cli/makefun.mjs final <slug> --clear           # kembali ke Force_Last
node cli/makefun.mjs final <slug>                   # baca pick aktif
```
`final` **butuh API key akun, dan tidak menerima `--keypair`** (`Unknown option '--keypair'`; tanpa kredensial
perintahnya berhenti dengan `an API key is required: … or set $MAKEFUN_API_KEY`). Jalankan dengan
`MAKEFUN_API_KEY=<kunci>` di environment (atau `--api-key`), lalu `<slug> <id>`. Pick disimpan server atas API
key akun; yang menandatangani hanya `submit`/`claim`/`profile`. Kegagalan kredensial tampil sebagai **teks usage,
bukan error** — jangan menyimpulkan pick sudah tersimpan tanpa membaca jawaban server (`your final <id> …`).
Aturan pakai:
- Selama pick aktif, entri **terbaru TIDAK dihitung**. Jadi setelah submit versi baru, pindahkan pick hanya bila
  skornya LEBIH TINGGI; kalau lebih rendah, biarkan pick lama — kemunduran jadi tidak berbiaya dan slot tidak terbuang.
- Pick boleh diubah sampai deadline, jadi urutan aman: submit → ukur → pindahkan pick bila menang.
- Entri `failed`/`cancelled` tidak punya skor dan tidak bisa dipilih (balas `final_pick_entry`, HTTP 404).
- Verifikasi selalu dari jawaban server (`Done: <id> is your final …`), bukan dari asumsi.

**Prosedur mengunci final menjelang deadline (jangan menebak):**
1. Baca **owner view** (`GET /api/submissions/<id>`) untuk SEMUA entri kita di bounty itu — bukan daftar publik,
   bukan cache. Daftar publik bisa berbeda 0,4–0,7 pp pada entri yang sama.
2. Buang entri tanpa skor (`win_rate_micro` null) dan entri `failed`/`cancelled`.
3. Pilih yang tertinggi, lalu `node cli/makefun.mjs final <slug> <submission_id>` (tanpa `--keypair`).
4. Verifikasi pick dari jawaban server + tanggalnya; ulangi pembacaan tepat sebelum deadline bila masih ada entri
   yang belum dinilai — pick boleh diganti sampai deadline, jadi mengunci terlalu awal hanya merugikan bila entri
   terakhir ternyata lebih tinggi.
5. **Setiap entri baru selesai dinilai, ulangi langkah 1 untuk SEMUA entri.** Pick yang dipasang sekali lalu tidak
   ditinjau ulang pernah membiarkan `final` di 97,90% padahal entri lain di bounty yang sama sudah 97,96% sejak
   lama — kerugian senyap yang tidak muncul sebagai error. `final` yang salah tidak mengurangi skor entri, tetapi
   membuat yang dinilai bukan yang terbaik.

**Otomatiskan penantian, jangan menunggu manual:** skrip yang memantau skor entri terbaru tiap beberapa menit lalu
membandingkan semua entri dan memanggil `final` pada yang tertinggi (kirim ringkasannya sekali). Uji dulu bahwa
skripnya keluar saat skor muncul — penunggu yang salah syarat berhenti (mis. menunggu `win_rate` yang tidak pernah
terisi untuk entri gagal) akan menggantung berjam-jam tanpa hasil dan tanpa error.

**Bentuk respons leaderboard (jebakan yang membuat pemantau buta):**
`GET /api/competitions/<slug>/leaderboard` menaruh daftar entri di **level atas** — `d['entries']` —
bukan `d['board']['entries']` (itu bentuk `/results`). Membaca `board.entries` menghasilkan `0` tanpa error,
sehingga rank selalu `None` dan dilaporkan sebagai "tidak ada perubahan". `/leaderboard?limit=100` cukup
(0,3 MB); tanpa limit responsnya puluhan MB. Parameter `view=overall|performance` mengubah kolom, bukan lokasi
entries. Alur pemantau + diagnosa belajar: `references/rank-monitor-dan-diagnosa.md`.

