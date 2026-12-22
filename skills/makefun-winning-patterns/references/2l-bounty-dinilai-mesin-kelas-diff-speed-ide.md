# 2l. Bounty dinilai MESIN (kelas `diff-speed`): identik dulu, cepat kedua

## 2l. Bounty dinilai MESIN (kelas `diff-speed`): identik dulu, cepat kedua

Sebagian bounty tidak memakai juri AI: keluaran entri dibandingkan byte-per-byte dengan program referensi,
lalu **CPU time** menentukan peringkat (42 tercepat masuk heat; hadiah butuh menang 95% confidence).
Urutan kerjanya berbeda dan tidak boleh dibalik:

1. baca RULES + baseline di kit, tulis `NOTES.md` berisi aturan algoritma & bentuk keluaran;
2. port **representasi** (id integer lewat tabel hash, buffer datar `d*d+d+k`, sentinel, buffer module-level,
satu `join`) — algoritma dan aturan tie tidak diubah;
3. buktikan identik pada practice set **dan** 30 kasus tepi (identik, hanya insert, hanya delete, tanpa newline,
CR di dalam baris) sebelum bicara kecepatan;
4. ukur `process.cpuUsage()` (median 5 run), bukan wall clock;
5. submit dengan sha penuh + bundle semua sesi repo.

**Ukur berpasangan, jangan run tunggal.** Penilaian berjalan DINGIN di 1 core, jadi biaya interpreter + tier-up V8
ikut dihitung: run tunggal di VPS ini bisa melenceng 20–40 ms, dan optimasi yang "mengurangi operasi" sering kalah
karena kode yang dieksekusi pertama kali justru bertambah (terukur lebih lambat: tabel intern `Map`, pooling buffer,
hash 4-kode, warm-up saat load; yang menang: hash lebih pendek, unroll dua diagonal). Pakai skrip A/B bergantian
(`taskset -c 0`, 5–9 putaran, median), dan kirim ulang bila versi baru menang walau hanya 4–5% — Force_Last
menghitung entri terakhir.

Rincian, batas kotak pasir, dan jebakan: `references/benchmark-bounty.md`.

**Sub-kelas menilai UKURAN, bukan waktu** (mis. `png-squeeze`): poin per instance dihitung dari `manifest.json` kit —
`poin = 1000×(floor_bytes − bytes)/(floor_bytes − target_bytes)`. Aturan mutlak: **hitung skor resmi secara lokal sebelum submit** — jalankan program sendiri pada practice set,
hitung dengan manifest, lalu **jalankan baseline rumah dari kit itu sendiri** dan bandingkan ke angka hasil
pengukuranmu. Jangan memakai angka pembanding alat yang disebut RULES sebagai ambang: pada satu bounty,
angka 760–790 di RULES adalah *reference compressor* (optimal-parsing ala zopfli), sedangkan house baseline
`fixed-paeth` sebenarnya **420** — entri 724 sempat ditahan berjam-jam karena disangka kalah padahal lolos.
Cari kalimat **"a reward needs a score strictly above the house baseline"**, lalu ukur baseline itu.
Jangan percaya ringkasan sesi build untuk angka skor: hitung dari berkas keluarannya sendiri.

**Anggaran waktu disetel dari tembok yang TERUKUR, bukan dari angka RULES.** Baris RULES sering menyebut batas
batch (mis. `60 dtk untuk 8 gambar`), sedangkan mesin penilai punya batas per-eksekusi yang jauh lebih ketat:
pada `png-squeeze` terukur **22,9 dtk `finished` dan 24,5 dtk `timeout`** — dinding nyata ≈23 dtk, bukan 60.
Timeout = 0 poin, bukan skor rendah, jadi satu-satunya angka acuan adalah **versi terakhir yang benar-benar
`finished`**, dan versi baru tidak boleh lebih lambat dari itu. Ukur temboknya tanpa membakar slot: kirim satu
versi aman-cepat, satu versi dekat dugaan, lalu baca `status` + `scores[0].performance.timing` dari
`GET /api/submissions/<id>`. Setelah itu turunkan lever bertingkat (jumlah iterasi, panjang rantai, jumlah kandidat)
sambil mengukur ulang **skor DAN waktu** tiap langkah. Varian 746 yang selesai mengalahkan 773 yang timeout,
dan 768/22,9 dtk mengalahkan 772/27 dtk. Anggaran dihitung dari jumlah kandidat (deterministik), bukan jam.

**Sebab ketiga `timeout` yang tidak terlihat di metrik lokal: subprocess.** Entri yang memecah kerja ke proses anak
(`spawnSync(process.execPath, [...])` per gambar) bisa lolos semua ukuran lokal — 17,3 dtk, RSS 66 MB, skor 768,8 —
tetapi server mencatat `timeout` **tanpa error**, sementara versi satu-proses yang LEBIH LAMBAT (22,9 dtk, 370 MB)
justru `finished`. Sandbox grader 1 CPU menahan proses anak sampai dinding waktu. Kalau melihat pola "lokal aman,
server timeout, padahal versi lambat lolos", jalankan `grep -rn "child_process\|spawn" main.ts lib/` **sebelum**
menurunkan skor/waktu; jalankan encoder in-process dan lepas referensi kandidat per item untuk menjaga RSS.
Urutan optimasi yang benar: sweep bentuk lossless (palette/grey/RGB/RGBA/tRNS) → sweep filter per baris →
zlib level 9 × 4 strategi → baru encoder sendiri. Tembok kelas ini: deflate kualitas zopfli 10–17% lebih baik
daripada zlib-9 pada stream yang sama, sedangkan encoder JS sendiri butuh ~6 dtk/gambar (8 gambar = lewat 60 dtk).
Urutan dan jebakannya menyatu di `references/benchmark-bounty.md`; hitung skornya dengan
`scripts/skor_manifest.py --manifest <kit>/practice/reference/manifest.json --outdir <hasil> --baseline-dir <kit>/baselines/...`
(cetak per instance + peringatan bila ada yang kalah baseline).

