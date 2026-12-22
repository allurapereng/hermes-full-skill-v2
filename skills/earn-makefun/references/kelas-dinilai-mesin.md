# Bounty yang dinilai MESIN (bukan juri): hitung sendiri sebelum submit

Dua bentuk yang terbukti: **output harus lebih kecil** (kompresi) dan **output harus identik + lebih cepat** (algoritme).
Aturan bersama: skor dibaca dari `practice/reference/manifest.json` + RULES, dan setiap klaim harus berasal dari run lokal
yang diukur, bukan dari kesan.

## 1. Kelas kompresi byte (score = ukuran berkas)

```
poin_instance = 1000 * (floor_bytes - bytes_hasil) / (floor_bytes - target_bytes)   # clamp 0..1000
skor          = rata-rata poin_instance
```

- **Ukur baseline rumah SENDIRI** dengan menjalankan `baselines/<nama>/` dari kit (env `MAKEFUN_INPUT_DIR`,
  `MAKEFUN_OUTPUT_DIR`). RULES sering menyebut beberapa angka sekaligus (baseline rumah, "reference compressor",
  alat publik) — ambang hadiah biasanya *strictly above the house baseline*, jadi angka pembanding alat menyesatkan.
- Perbaikan yang menang: filter per baris yang dipilih dari sampel (bukan satu filter global), pilihan representasi
  warna (grayscale/palette bila isi memungkinkan), dan **definisi stream zlib tunggal**.
- Perbaikan yang kalah karena waktu: menyimpan semua kandidat bentuk **sekaligus** (buffer RGBA penuh × kandidat ×
  jumlah gambar) → RSS membengkak ke ~90% batas dan grader membunuhnya (`timeout`), dan optimal-parsing berulang.
- Patok: **waktu lokal ≤1/3 batas RULES** dan **peak RSS ≤60% batas**. Ukur: `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss`.
  Entri yang kehabisan waktu bernilai 0 — skor 773 dalam 48 dtk kalah dari 701 dalam 8 dtk.
- Determinisme wajib: dua run menghasilkan byte identik (bandingkan sha256 seluruh berkas keluaran).
- **Turunkan waktu dengan ANGGARAN KERJA TETAP, bukan potong jam.** Kalau batas waktu dipasang sebagai `Date.now()`,
dua run bisa berhenti di titik berbeda → byte berbeda → `nondeterministic` dan entri gugur. Yang aman: anggaran
jumlah kerja (berapa chain/iterasi/strategi per kelas gambar, berapa kandidat per posisi) yang selalu habis di titik
yang sama, lalu buang kandidat yang **tidak pernah menang** di practice set — itu kerja sia-sia yang bisa dihapus tanpa
mengubah keluaran sama sekali.

## 2. Kelas algoritme (identik byte + waktu CPU lebih kecil)

- Gate pertama selalu **keluaran identik byte-per-byte** dengan baseline pada practice set; kecepatan hanya berarti
  setelah itu. Satu kasus berbeda = kalah dari semua entri yang lolos.
- Fast path yang wajib ada lebih dulu: teks/input identik → keluaran instan; trim common prefix/suffix sebelum
  algoritme inti.
- Intern token (baris) ke satu tabel `Int32` bersama, simpan vektor kerja di `Uint16Array`/`Int32Array` datar, dan
  pakai ulang buffer antar kasus — alokasi per kasus adalah biaya yang tidak perlu.
- **Ukur berpasangan**: A,B,A,B… ≥5 putaran bergantian (`taskset -c 0` untuk menyeragamkan core), ambil median.
  Run tunggal melenceng 20–40 ms dan bisa membalik kesimpulan.
- Optimasi yang sering KALAH pada run dingin (kode yang dieksekusi pertama bertambah): tabel interleaved,
  pooling array tambahan, warm-up saat load, helper inline di tengah hot loop. Uji, jangan asumsikan.
- Flag V8 (`--no-incremental-marking` sudah dipakai baseline) hanya memberi ±beberapa persen; jangan andalkan itu
  sebagai keunggulan utama.

## 2b. Arah metrik dulu, baru "membaik/memburuk"

Papan menyatakan arahnya sendiri: `score.better: "lower"` untuk waktu CPU dan ukuran berkas, `"higher"` untuk win-rate.
**Angka besar bisa berarti paling lambat.** Seri nyata pada satu bounty: 1.370.000 → 1.190.000 → 1.040.000 → 830.000 µs,
artinya perbaikan monoton 39% — bukan kemunduran. Alat rank yang mengasumsikan "besar = bagus" melaporkan rank terbalik
(rank 756 sejati terbaca 5.477) dan sempat memicu keputusan mengembalikan `final` ke versi paling lambat.

- Alat rank/pelaporan WAJIB menerima arah dari slug/metrik, bukan default. Verifikasi: pada metrik `lower`, puncak papan
  fase-dev berisi `0` (entri yang tidak mengerjakan apa pun dan akan runtuh di set final).
- Angka mentrik waktu dibaca µs: `830000` = 0,83 dtk.

## 2c. Batas atas kelas waktu CPU: sebagian waktu bukan milik kita

Pada driver yang mengukur "program ini menjawab sama, lebih cepat", biaya yang tidak bisa disentuh biasanya besar:
parse input JSON + serialize jawaban + start proses. Pada satu kasus terukur, dari ~132 ms hanya ~60 ms yang benar-benar
milik entri (dan 3 ms di antaranya algoritme intinya).

- **Ukur dulu anggaran yang bisa diperbaiki** (`total - baseline_driver`) sebelum menulis optimasi. Kalau sisa jatahnya
  ~10% dari total, plafon kenaikan skor juga ~10%.
- Optimasi yang benar-benar menggerakkan angka waktu layak dikejar sampai mentok; contoh yang terbukti turun bertahap
  1,37 s → 1,04 s → 0,83 s lewat: buang interning (hash 32/53-bit + verifikasi `startsWith`), satu arena buffer dipakai
  ulang, dan **algoritme berbeda kelas** (patience/histogram anchor + potong wilayah padat sebagai blok ganti).
- **Dua regresi server beruntun pada arah yang sudah dipastikan = berhenti.** Setelah arah metrik diverifikasi, kalau
  dua versi berturut-turut angkanya MEMBURUK (naik pada `lower`, turun pada `higher`), ganti algoritme secara utuh atau
  kunci `final` pada yang terbaik — jangan menumpuk micro-optimization.
- Jangan pakai exit code `node` sebagai bukti di host ini (sering `Aborted (core dumped)` setelah output tertulis) —
  verdict dibaca dari berkas hasil (sha256 keluaran, isi JSON), bukan dari status proses.

## 3. Satu proses lebih disukai — tapi subprocess BUKAN penjelasan `timeout`

Default yang benar: jalankan encoder/scorer **in-process**. Proses anak (`spawnSync(process.execPath, …)` satu per
gambar, `worker_threads`) menambah satu titik gagal yang tidak terlihat di mesin ini — spawn lokal murah, sandbox
grader 1 CPU tidak — dan flag CLI (`--expose-gc`, `--max-old-space-size`) tidak ikut terpakai saat dinilai.
Lepas referensi kandidat per item (`cand = null`) untuk menjaga RSS.

**Tapi jangan menyimpulkan subprocess sebagai sebab `timeout` hanya dari satu kasus.** Yang terukur pada satu bounty:

```
8 spawn · 17,3 dtk · RSS  66 MB  → timeout
tanpa spawn · 16,1 dtk · RSS 297 MB → timeout   ← hipotesis subprocess GUGUR
1 proses · 22,9 dtk · RSS 370 MB → finished
```

Versi yang lebih cepat, lebih ringan, dan tanpa satu pun `child_process` tetap `timeout`, sementara versi lebih lambat
`finished`. Artinya dinding grader bisa berasal dari set instance yang dinilai berbeda dari `practice/`, bukan dari
waktu/memori/subprocess yang kita ukur.

- Satu hipotesis = satu percobaan. `grep -rn "child_process\|spawn" main.ts lib/` tetap langkah pertama (murah), tapi
  kalau entri tanpa subprocess masih `timeout`, berhenti mencari sebab di kode sendiri.
- **Maksimal DUA submit** untuk mengejar varian yang `timeout`; sesudah itu kunci `final` pada entri yang benar-benar
  `finished` dan berhenti. Entri `timeout` bernilai 0, dan tiap percobaan membakar slot kuota.
- Perbaikan 0,8 poin tidak sepadan dengan satu slot: pilih entri `finished` dengan skor sedikit lebih rendah daripada
  entri `timeout` dengan skor lebih tinggi.

## 4. `grade-local`: scorer di mesin sendiri sebelum submit

```
node cli/makefun.mjs grade-local --kit <kit-dir> --bot <repo-dir> --driver process
```

- `--bot` harus **direktori** repo (bukan path `main.ts`); salah bentuk → `--bot ...: not a directory`.
- Baris penting: `scores {"answered":8, "i001":…, "score":768805}` — cocokkan dengan hitungan mandiri.
- Ia juga mencetak peringatan bahwa versi node lokal berbeda dari server sehingga `result_sha256` tidak akan sama
  dan `authored` 0 karena transkrip tidak ikut: itu wajar, bukan kegagalan.
- Skor grade-local tetap hipotesis; status `GET /api/submissions/<id>` yang memutuskan.

## 5. Urutan kerja yang dipakai

1. Baca RULES: rumus skor, **arah metrik**, batas waktu, batas memori, batas berkas, determinisme.
2. Jalankan baseline kit pada practice set → catat skor & waktu baseline rumah.
3. Keringkan implementasi sendiri pada practice set → hitung skor sendiri, lalu `grade-local`.
4. Baru submit; sesudahnya baca `GET /api/submissions/<id>` untuk status gate (bukan hanya exit code CLI).
5. Kalau `timeout`: periksa subprocess dulu, lalu wall, lalu memori — berhenti mengoptimasi angka sebelum sebabnya jelas.

## 6. Kelas pencarian (solver): skor terhadap "par", dan anggaran dibagi dalam NODE

Bentuk: satu set instance (mis. 10 kubus 3×3), satu program menjawab SEMUA dalam satu batas dinding (mis. 60 dtk,
1 CPU, 512 MB), dan jawaban dinilai terhadap kualitas (mis. panjang solusi) relatif patokan yang tidak ditampilkan.

- **Rumusnya sering relatif terhadap "par", bukan panjang mentah.** Pada satu kubus: `par = panjang acakan − 2`
  (acakan 16–18 langkah → par 14–16), dan tiap instance memberi 0–1.000 poin → skor = 1.000 × rata-rata. Akibatnya
  solver yang "selalu berhasil" masih bisa mencetak rendah: mean 19,00 langkah terhadap par 14–16 hanya 686.322 dari
  1.000.000, sementara baseline rumah 21,80 langkah = 564.967. Selalu hitung skor sendiri dari par, jangan berhenti
  di "semua instance terjawab".
- **Anggaran = jumlah NODE, dibagi lintas instance, sisa diteruskan.** Jangan potong berdasarkan jam (`Date.now()`):
  dua run bisa berhenti di titik berbeda → keluaran berbeda → `nondeterministic` dan nol. Bagi kolam node tetap
  (mis. 600 juta / 10) dan bawa sisanya ke instance berikutnya supaya instance terakhir tetap menjawab.
- **Ketahui DINDING METODE sebelum mengejar skor.** Two-phase (Kociemba) wajib lewat subgrup G1, jadi solusi optimal
  acakan 16–18 umumnya tidak terjangkau; 19–20 langkah adalah plafon metode, bukan plafon usaha. Menaikkan kolam node
  600 juta → 2 miliar hanya memberi 19,00 → 18,90 (~+4.000 poin) dengan waktu 3×. Kalau mau melampaui par, ganti
  algoritme (optimal IDA* + pattern database), jangan menambah iterasi metode yang sama.
- **Ukur wall di image grader, bukan di VPS.** 19,4 dtk dari 60 dtk (termasuk 1,8 dtk build tabel) = margin ~3×;
  itu alasan memilih kolam 600 juta, bukan 2 miliar. Catat juga ukuran repo (27.893 B dari cap 1 MiB) dan bukti
  determinisme (sha256 gabungan seluruh berkas jawaban dua run).
- Struktur yang terbukti cukup: `model.ts` (facelet→cubie, langkah diturunkan dari permutasi, bukan tabel tangan),
  `tables.ts` (tabel langkah + 4 tabel pruning BFS: co×slice, eo×slice, cp×sp×parity, ep8×sp×parity, plus tabel
  gabungan co×eo yang membuat phase-1 kedalaman 13 terjangkau), `search.ts` (phase-1 ke `<U,D,R2,F2,L2,B2>` lalu
  phase-2; tiap pass yang selesai tanpa temuan = bukti panjang itu mustahil, jadi turunkan batas satu langkah demi
  satu), `main.ts` tipis (JavaScript polos, baca `/input`, tulis `/output`).
- Untuk kelas ini gate transkrip sering **tidak** mengikat (kompetisi hanya mengikat 6 check): tetap jalankan
  `check` dan laporkan angka `passed/failed` apa adanya, jangan menganggap 6 lebih sedikit berarti gagal.
