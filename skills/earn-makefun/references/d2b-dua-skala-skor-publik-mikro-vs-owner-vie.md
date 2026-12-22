# d2b. Dua skala skor: publik (mikro) vs owner view

### d2b. Dua skala skor: publik (mikro) vs owner view

- Daftar publik `GET /api/competitions/<slug>/submissions` memuat `score.value` dalam **mikro dari 1.000.000**
  (774.183 = 77,42%). Owner view `GET /api/submissions/<id>` (`win_rate_micro`) memberi angka **berbeda**
  untuk entri yang sama — pernah 97,14 vs 81,59 tertinggi publik.
- **Aritmetika pelaporan: `value/1e6` adalah RASIO 0..1, bukan persen; persen = `value/10.000`.** Cetak sebagai
  satu angka dengan 2–4 desimal lalu sebut satuannya. Kesalahan nyata yang berulang: skrip mencetak
  `round(value/1e6, 2)` lalu menambahkan `%` → 978.974 tampil "0.98%" dan sempat dilaporkan sebagai "98% turun ke
  0,98%". Kalau ragu, bandingkan dengan leaderboard: puncak selalu ~0,99 pada skala rasio atau ~99 pada skala persen.
- **Jangan mencampur keduanya.** Rank hanya dihitung dari skor publik; keputusan final/pemilihan entri hanya
  dari owner view. Mencampur menghasilkan kesimpulan palsu seperti "entri kita rank 1" pada bounty yang juaranya 81%.
- Daftar submission **tidak diurutkan** — juara bisa berada di halaman ke-180. Sapuan sebagian (mis. 8.000
  entri pertama) menghasilkan rank palsu dan "entri kita tidak ditemukan". Hitung rank hanya dari paginasi
  penuh, atau tandai `tidak terhitung` — jangan mengarang angka.
- **Cache rank menua senyap**: `cache-sub-<slug>.json` tidak memuat submission baru, jadi laporan memakai kolam
  lama dan entri terbaru "hilang". Sebelum melaporkan rank: `rm -f cache-sub-<slug>.json` lalu jalankan ulang,
  dan pastikan id entri terbaru benar-benar muncul di keluaran.
- **Skor dan kolam BERGERAK antar ronde.** Satu entri yang sama bisa terbaca 97,60% (kolam 29.821, rank 10.618)
  lalu 57,35% (kolam 18.622, rank 5.440) tanpa satu byte kodenya berubah — basis pembandingnya berganti. Selalu
  tulis ronde/stempel waktu bersama angkanya, jangan membandingkan skor lintas ronde, dan jangan menyimpulkan
  "entri memburuk". Status `finished` tanpa skor di ronde berjalan berarti **belum dinilai**, bukan nol.
- **Rank saat blind rounds tetap terbit lewat `rounds`, walau `board` kosong.** Kontes berjuri menyembunyikan papan
  (`board: "hidden"`, leaderboard `metrics_withheld`), tetapi `GET /api/competitions/<slug>/rounds` memuat
  `blind_rounds.ranked: [rank_ronde1, rank_ronde2, null, …]` untuk entri kita sendiri, plus `schedule[]` cutoff tiap
  ronde. Baca itu sebelum bilang "rank belum ada". Entri yang lolos gate SESUDAH cutoff suatu ronde baru dinilai di
  ronde berikutnya — jangan menyimpulkan entri baru buruk dari rank ronde lama.
- **Saat blind rounds, karya lawan tidak bisa dibedah.** `score.value` kosong dan `artifact.webp` tidak terbit untuk
  entri yang belum dinilai, jadi `ambil_karya_juara.py <slug>` melaporkan `0 ber-skor, 0 karya terunduh` — itu
  keadaan normal, bukan alat rusak. Perbaikan entri harus diturunkan dari **kalimat kriteria juri** (yang tertulis
  verbatim di `RULES.txt`), bukan dari meniru pemenang. Turunkan tiap kriteria menjadi satu angka sasaran yang bisa
  diperiksa sebelum kirim (mis. "≥30 deal ber-URL produk", "5 stage + mata uang yang bisa dibelanjakan").

