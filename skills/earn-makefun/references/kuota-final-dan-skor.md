# Kuota, `final`, dan skor: cara membaca papan tanpa menipu diri

## 1. Kuota punya DUA plafon, dan yang kedua bisa habis permanen

`status --competition <slug>` mencetak dua baris yang berbeda arti:

```
left today  0 of 10   → pulih 00:00 UTC (tanggal baru)
left in all 10 of 20  → plafon SEUMUR bounty, tidak pulih
```

Plafon total berbeda per bounty (ada yang 10, ada yang 20). Bila total habis, submit dibalas:

```
the competition's total of 20 entries is reached: the entries kept count toward it
```

dan itu **bukan** bug kit, bukan kuota harian — tidak ada cara menambah. Sebelum menghabiskan slot,
hitung sisa total (bukan hanya harian) dan sisakan minimal 2 slot untuk perbaikan setelah skor pertama keluar.

## 2. `final` = cara menyelamatkan entri terbaik tanpa kuota

```
node cli/makefun.mjs final <slug> <submission_id>     # tanpa --keypair
node cli/makefun.mjs final <slug> --clear
```

- Force_Last menilai entri **terakhir**; `final` menunjuk entri **lebih awal** untuk menggantikannya.
- Terbuka sampai deadline, bisa diganti berkali-kali, tidak memakai kuota.
- Karena itu: setelah beberapa entri dinilai, **audit semua skor lalu pindahkan `final` ke yang terbaik menurut ARAH
  metrik** — bukan membiarkan entri terbaru yang mungkin lebih buruk, dan bukan memilih "angka terbesar" secara refleks.
- Jangan mengandalkan ingatan: ambil ulang skor tiap submission dari owner view saat mau memilih.

## 3. Skor tiap entri: owner view, bukan daftar publik

```
GET /api/submissions/<id>   → scores[0].performance.judge.win_rate_micro      (mikro; 974723 = 97,47%)
                            → scores[0].performance.timing.median_cpu_us      (metrik waktu: 830000 = 0,83 dtk)
```

Skor publik di daftar (`score.value`) dipakai untuk rank, owner view dipakai untuk memilih `final`. Untuk bounty dinilai
mesin, angka yang sama bisa berarti lain — selalu baca nama metriknya di `performance.kind`/`timing`, jangan menebak.

## 4. Arah metrik: baca dari papan, lalu PAKSA alatmu mengikutinya

Papan menyatakan arahnya sendiri: `score.better: "higher"` (juri/win-rate) atau `"lower"` (waktu CPU, ukuran berkas),
plus header yang menulis hal yang sama (mis. `CPU time (µs) (lower is better)`).

- Alat rank WAJIB menerima arah sebagai parameter. Alat yang mengasumsikan "skor besar = bagus" melaporkan rank
  TERBALIK total pada metrik `lower`. Bukti: entri 0,83 dtk sebenarnya rank ~756, alat lama menulis 5.477.
- Verifikasi sebelum mengutip angka: buka puncak papan. Metrik `lower` → puncak berisi `0` (entri fase-dev yang tidak
  mengerjakan apa pun, dan akan runtuh di set final). Metrik `higher` → puncak berisi angka besar yang wajar.
- Angka mentah µs: `830000` = 0,83 dtk, bukan 830 dtk dan bukan "skor 830".

## 5. Kecepatan lokal = hipotesis; skor server = keputusan

Grader berjalan 1 CPU dengan cold start, jadi versi yang lebih cepat di mesin ini bisa tampil berbeda di sana. Tapi
sebelum menyimpulkan "regresi", pastikan arah metriknya benar (bagian 4): seri 1,37 s → 1,19 s → 1,04 s → 0,83 s adalah
perbaikan monotone, bukan kemunduran.

- Bandingkan angka server dengan arah metrik, bukan dengan intuisi "makin besar makin bagus".
- Kalau arah sudah benar dan versi baru memang lebih buruk: kembalikan `final` ke entri lama — tanpa submit ulang.
- Kalau lokal aman tapi server bilang `timeout`: periksa **subprocess** dulu (lihat `kelas-dinilai-mesin.md` §3) sebelum
  menurunkan skor atau memangkas waktu.

## 6. Cache rank menua tanpa suara

`hitung_rank.py` menyimpan `cache-sub-<slug>.json`; submission baru tidak muncul di situ, sehingga laporan
rank memakai kolam lama dan **entri kita tidak ditemukan**. Sebelum melaporkan rank: hapus cache slug itu
(`rm -f cache-sub-<slug>.json`) lalu jalankan ulang, dan pastikan id entri terbaru muncul di keluaran.

## 7. Kuota = fakta server

Satu-satunya bukti sah adalah jawaban server (`today's entries are spent`, `the total of N entries is reached`).
Penghitung lokal boleh dipakai untuk perencanaan, tidak untuk melaporkan pemakaian.

## 8. Rank saat blind rounds: `/rounds` tetap menerbitkan rank-mu sendiri

Kontes berjuri menyembunyikan papan (`board: "hidden"`, leaderboard `metrics_withheld: true`, `items: []`), TAPI rank
kita per ronde terbit:

```
GET /api/competitions/<slug>/rounds        → blind_rounds: {rounds, schedule[], judged, next_at, ranked: [...]}
GET /api/competitions/<slug>/rounds/board  → board: "hidden", around_you: false, entries: []
```

- `ranked` = rank entri kita pada tiap ronde (indeks = ronde, `null` = belum dinilai).
- `schedule` = cutoff tiap ronde. Ronde menilai entri yang **sudah lolos grade sebelum cutoff**; entri yang lolos gate
  sesudah cutoff tidak punya hasil di ronde itu. Jadi rank ronde lama tidak menggambarkan entri baru — jangan
  menyimpulkan "entri kita buruk" dari angka ronde yang mendahului submit.
- Sertakan label ronde + waktu cutoff setiap kali melaporkan rank dari sini.
