# Bounty yang dinilai MESIN, bukan juri AI

Dua sub-kelas yang sudah terbukti, dengan urutan kerja berbeda dari bounty juri:

| sub-kelas | yang dinilai | contoh | menang bila |
|---|---|---|---|
| **kecepatan** | CPU time, keluaran identik | `diff-speed-*` | identik byte-per-byte lalu tercepat |
| **ukuran** | bytes keluaran, isi identik | `png-squeeze-*` | bytes terkecil yang masih identik |
| **kualitas** | poin per instance vs `par` | `rubiks-cube-solver-*` | jawaban terpendek, semua instance terjawab dalam satu wall |

Keduanya: **kebenaran dulu, angka kedua** — satu kasus/piksel berbeda = 0, tidak masuk tangga, tidak dibayar.

---

# A. Sub-kelas KECEPATAN (`diff-speed`)

Entri dijalankan di kontainer, keluarannya dibandingkan dengan program referensi, lalu **CPU time** menentukan
peringkat (mis. 42 tercepat masuk heat; hadiah butuh menang 95% confidence satu sisi).

## Prosedur

1. **Baca RULES penuh, lalu baseline-nya.** Baseline ada di kit (`baseline/<nama>/`). Yang dicari: aturan
algoritma (untuk diff: prefix, suffix, Myers greedy, "deletion menang saat seri", run equality, hunk 3 baris
konteks, dua run ≤6 baris konteks digabung, baris tanpa newline ditandai `%`), plus aturan keluaran (header,
format hunk, urutan baris).
2. **Tulis `NOTES.md` lebih dulu**: struktur referensi + aturan tie + bentuk keluaran. Tanpa ini, optimasi
pertama biasanya mengubah semantik dan gate identik langsung gagal.
3. **Port representasi, jangan algoritma.** Yang menang waktu: baris jadi **id integer** lewat tabel hash
(open addressing), semua jalur `V` ditulis ke satu buffer datar (`d*d + d + k`), sentinel di ujung array
supaya loop kesamaan tanpa cek batas, `k = ±d` dikeluarkan dari loop interior, buffer module-level tanpa
alokasi per kasus, patch dirakit satu `join`. Algoritma (termasuk aturan tie) tidak diubah satu baris pun.
4. **Buktikan identik dulu**: jalankan scorer kit untuk entri kita **dan** baseline pada practice set;
`cases_passed` harus = jumlah kasus. Tambah 30 kasus buatan sendiri yang menyerang tepi: teks identik,
hanya insert, hanya delete, baris terakhir tanpa newline, CR di dalam baris, ribuan baris sama.
5. **Ukur CPU, bukan wall clock**: `process.cpuUsage()` di sekitar pemanggilan, 5 run, ambil median.
Di VPS ini wall clock mudah tercemar beban lain; `time slept off the CPU clock is no speed-up` juga
diatur RULES (rasio wall/CPU > 1,15× baseline = waktu ditolak).
6. **Submit dengan sha penuh** dan bundle semua sesi repo (aturan gate sama seperti bounty lain).

---

# B. Sub-kelas UKURAN (kompresi lossless, `png-squeeze`)

Keluaran dinilai dari **bytes** relatif ambang di `manifest.json` kit. Rumusnya per instance:

```
poin = 1000 × (floor_bytes − bytes) / (floor_bytes − target_bytes)
skor = 1000 × rata-rata(points)         # 1.000.000 = skor maksimum, bukan 100
```
mis. `floor_bytes = 2 × scale_bytes` dan `target_bytes = scale_bytes / 2`. Turunannya: menulis tepat sebesar
`scale_bytes` ≈ 666 poin; setengah `scale` = 1.000; baseline rumah (fixed filter + zlib default) ≈ 760–790.

## Prosedur (urutan ini yang menghasilkan, bukan urutan menulis kode)

1. **Baca `manifest.json` practice set lebih dulu**, bukan sesudah. Di situ ada `scale_bytes`, `floor_bytes`,
   `target_bytes`, dan `theme` tiap instance. Tanpa angka itu kau tidak tahu apakah hasilmu menang atau kalah.
2. **Hitung skor resmi secara lokal sebelum submit** — jalankan programmu pada practice set, hitung dengan
   rumus di atas. Alat bantu cepat: hitung per instance lalu cetak `bytes vs scale vs poin`.
   Kandidat yang kalah dari baseline rumah **tidak menghasilkan hadiah**: terukur 724 vs baseline 760–790 →
   jangan kirim, perbaiki dulu. Jangan pernah memakai angka dari ringkasan sesi build; hitung dari berkasnya.
3. **Ukur waktu lebih dulu, baru menyerah.** 8 gambar selesai 24 detik dari batas 60 = anggaran masih longgar,
   jadi pencarian yang lebih mahal (sweep penuh) masih layak. Jangan menyimpulkan "sudah optimal" dari kode.
4. **Sweep bentuk (form) lossless** untuk tiap gambar, verifikasi identik byte-per-byte setelah decode:
   `grey` (R=G=B) · `grey+alpha` · `palette ≤256` + `PLTE`/`tRNS` (coba beberapa urutan palet) ·
   `RGB` (alpha semua 255) · `RGBA` · varian `+tRNS`. Pilih yang **file-nya** terkecil, bukan yang paling elegan.
5. **Filter per baris**: implementasikan filter 0–4 (None/Sub/Up/Average/Paeth) dengan `bpp` sesuai tipe warna;
   pilih dengan heuristik MSAD untuk gambar besar dan brute-force 5 filter per baris untuk gambar kecil.
6. **zlib**: level 9, `memLevel 9`, `windowBits 15`, coba 4 strategi (`DEFAULT`, `FILTERED`, `RLE`, `HUFFMAN_ONLY`)
   per kandidat terbaik, ambil `IDAT` terkecil. Tulis ulang PNG lengkap dengan CRC benar.
7. **Encoder sendiri (optimal parsing) hanya kalau anggaran waktu benar-benar sisa.** Di JS ini ~6 dtk/gambar;
   8 gambar = lewat batas. Deflate kualitas zopfli mengalahkan zlib-9 **10–17% pada stream yang sama** — itu
   selisih yang tidak bisa ditutup oleh pemilihan palet/filter, jadi jangan habiskan waktu di situ lebih dulu.
8. **Determinisme**: anggaran berbasis jumlah kandidat, bukan jam. Dua run harus byte-identik.

## Batas yang wajib dibaca dari RULES

- `bit depth` tetap 8 (reduksi bit depth dilarang), non-interlaced.
- Colour type yang diterima (0/2/3/4/6), chunk yang boleh ada (IHDR/PLTE/tRNS/IDAT/IEND), **satu** zlib stream.
- Ukuran keluaran maksimum per file, ukuran repo, batas waktu total, CPU/memori.
- Determinisme: dua eksekusi byte-identik; dilarang memutuskan berdasarkan jam.

## Jebakan

- **Menyerahkan entri tanpa menghitung skor = membakar slot.** Sub-kelas ini tidak memberi "hampir menang":
  di bawah baseline = $0.
- **Jangan memakai tool publik sebagai jawaban.** RULES biasanya menyebut tool cepat publik (drop-in jsdiff,
  oxipng/ECT/zopflipng) dan menyatakan tool itu tidak menghasilkan keluaran referensi — atau melarang dependency
  dan jaringan, sehingga binary eksternal tidak bisa dipanggil sama sekali.
- **Jangan mengoptimalkan sebelum identik**: satu perubahan semantik membuat semua kasus gagal dan angka
  kecepatan/ukuran menjadi tidak berarti.
- **Jangan percaya exit code Node di VPS ini**: proses bisa berakhir `Aborted (core dumped)` setelah menulis
  keluaran; verdict dibaca dari berkas hasil dan dari scorer.
- **Ukur ukuran repo setelah commit**: file uji besar (kasus, log, gambar practice) ikut dihitung dan bisa
  melewati batas 1 MiB.
- **`time` bukan builtin di `/bin/sh` VPS ini** — pakai `START=$(date +%s)` … `END=$(date +%s)`.

---

# C. Sub-kelas KUALITAS (`rubiks-cube-solver`)

Setiap instance dinilai `0..1000` terhadap **par** (mis. untuk kubus 3×3 yang diacak 16–18 langkah: `par = panjang
acakan − 2`, jadi 14–16), skor = 1000 × rata-rata poin, maksimum 1.000.000. Satu wall berlaku untuk SELURUH set
(mis. 60 dtk untuk 10 instance, 1 CPU, 512 MB) dan dua eksekusi harus menulis byte identik — jadi anggaran dibagi
sebagai **jumlah node/kerja**, bukan detik, dan sisa anggaran dibawa ke instance berikutnya supaya instance
terakhir tetap menjawab. Timeout = 0 untuk semua kolom, bukan skor rendah.

## Prosedur yang terbukti (two-phase + deepening berbatas node)

1. **Jalankan baseline rumah dulu** dan catat skornya di practice set. Angka itu bar yang harus dilewati; syarat
   hadiah biasanya "strictly above the house baseline". Terukur: baseline two-phase **21,80 langkah → 564.967**.
2. **Tables lebih dulu, search kemudian.** Bangun tabel move + pruning BFS (corner-orientation×slice,
   edge-orientation×slice, corner-permutation×slice+parity, 8 U/D edges, dan satu tabel gabungan
   corner+edge orientation ±4,5 juta entri yang membuat phase-1 kedalaman 13 terjangkau). Build ±1,8 dtk di dalam wall.
3. **Dua tahap + penurunan batas total**: phase 1 ke subgrup `<U,D,R2,F2,L2,B2>`, lalu phase 2 di dalamnya;
   setelah solusi pertama, batas panjang total diturunkan satu langkah per pass — pass yang selesai tanpa
   temuan **membuktikan** panjang itu mustahil (itu yang membuat hasilnya bisa dipertanggungjawabkan).
4. **Bagi anggaran per node**, mis. 600 juta node dibagi 10 lalu sisa dibawa; jangan pernah memotong berdasarkan
   jam. Tulis hasil per instance ke berkas terpisah dan cetak sha gabungan sebagai bukti determinisme.
5. **Repo ≤ 1 MiB**: tabel di-generate saat build dan di-commit padat (base64/packed), entrypoint JavaScript polos.

## Jebakan kelas ini

- **Two-phase punya dinding metode, bukan dinding usaha.** Solusi optimal acakan 16–18 umumnya tidak lewat subgrup
  G1, jadi 19–20 langkah adalah plafon two-phase walau node ditambah. Terukur: 600 juta node (19,4 dtk) memberi
  rata-rata 19,00 dan skor 686.322; 2 miliar node hanya 18,90 (≈690 ribu) dengan 3× waktu. Tukar 0,5% skor untuk
  margin waktu 3× — jangan pernah menukar sebaliknya pada wall bersama.
- **Jangan klaim optimal.** Laporan yang menyebut "solver optimal" padahal two-phase akan gugur di pemeriksaan orang
  yang paham; tulis rata-rata langkah, par, dan berapa yang di atas par.
- **Satu instance gagal = kolom itu nol, dan timeout = semua nol.** Selalu sediakan jawaban asuransi untuk instance
  terakhir (mis. solusi phase-1 apa pun) sebelum kolam node habis.
