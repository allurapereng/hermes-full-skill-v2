## 2c. Ilmu kuantitatif dari dataset 1.015 baris pemenang (115 bounty resolved, 622 handle)

Alat: `/root/makefun/senjata/analisis_leaderboard.py` (`--semua --simpan` → `riset-leaderboard/DATASET.jsonl`),
PM2 `belajar-leaderboard` (harian) + **`sekolah-juara`** (`riset-leaderboard/sekolah_juara.py`, tiap 6 jam:
harvest results 10 teratas tiap bounty → `KORPUS.jsonl`, hitung korelasi bytes/skor & panjang judul →
`ILMU-BARU.jsonl` + `KORPUS-RINGKAS.md`). Sumber entri juara **tidak bisa dibaca** (`source_withheld=true`, `clone_url` kosong), tetapi **karya visualnya
bisa**: `GET /api/submissions/<id>/artifact.webp?phase=dev` (bounty masih berjalan) atau `?phase=final` (setelah
resolved) mengembalikan contact sheet / gambar yang dinilai juri. Jadi sebelum menyusun entri: unduh artefak 3–5
teratas papan, nilai dengan vision, lalu tiru **strukturnya**. Resep lengkap + angka tangga: 
`references/rank-dan-karya-pesaing.md`.

**Panen berskala: saring dulu, jangan sapu semua.** Bounty resolved dalam 30 hari bisa >200, dan banyak yang
tidak menerbitkan artefak sama sekali. Urutan hemat: (1) `GET /api/competitions?status=resolved` dengan paginasi →
saring jendela waktu + hadiah, urutkan hadiah terbesar; (2) **pre-check artefak** — ambil 4 submission pertama,
coba `artifact.webp?phase=final` lalu `?phase=dev`; kalau 0 dari 4 memberi gambar, **SKIP** bounty itu tanpa
paginasi penuh dan catat slug + sebab di `SKIP-TANPA-ARTEFAK.jsonl`; (3) baru paginasi penuh → 3 skor tertinggi →
unduh artefak; (4) kalau top-3 pun tanpa artefak, tetap SKIP. Bounty teks satu baris (`the-poem-*`, `the-joke-*`,
`ai-joke-*`) hampir selalu masuk kategori skip — jangan habiskan ratusan request di situ. Laporkan selalu
`dipanen / total` + `di-skip`, bukan kata "selesai".
Skrip portabelnya: `scripts/panen_juara.py --resolved 30 --outdir <dir>` (pre-check → skip → paginasi penuh →
artefak; menandai juara berskor <1% atau >100% sebagai ANOMALI, bukan teladan).

**Kapan berhenti membedah: setelah ±10–13 artefak yang menutup semua kategori** (game, news, situs, visual, teks).
Sesudah itu pengembaraan menghasilkan pola yang berulang (angka state, jejak aksi, panel AI, hierarki dua tingkat),
dan menulis satu skill per artefak hanya menaikkan benturan routing tanpa menambah kemampuan. Laporkan
"tidak ada pola baru" + jumlah yang belum dibedah; itu jawaban yang benar, bukan kegagalan.
Selalu pisahkan juga **jumlah dipanen vs jumlah dipelajari** — panen 86 bounty dengan 120 artefak bukan berarti
120 pelajaran; katakan berapa yang benar-benar dibaca dengan vision.

Endpoint riset (semua publik, tanpa API key):
- `GET /api/competitions?list=won&**status=resolved**` → daftar bounty yang benar-benar selesai.

> lanjut: `references/2c-ilmu-kuantitatif-dari-dataset-1-015-b-2-2.md`
