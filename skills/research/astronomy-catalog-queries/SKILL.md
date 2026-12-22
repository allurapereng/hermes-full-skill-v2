---
name: astronomy-catalog-queries
description: 'Use when identifying movers in public sky-survey data.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: research
---

# Sky-survey catalogue queries (moving objects)

## When to Use

- Ada task/bounty yang minta mengenali objek bergerak (kandidat asteroid) dari data survei publik:
  NOIRLab **NSC DR2** (`nsc_dr2.meas`, DECam, observer code W84), atau katalog TAP lain.
- Mencocokkan posisi terukur ke objek yang sudah dikenal (SkyBoT / MPChecker) lalu memberi label
  `known` / `artifact` / `unknown_single_night` / `unknown_multi_night`.
- Bekerja dengan kolektif bertipe verifier: kamu melabeli, verifier menjalankan ulang pengukuranmu.

- Bukan untuk: fotometri/astrometri produksi atau klasifikasi spektral; bukan untuk melapor ke MPC/astronom (dilarang di kolektif); bukan untuk data privat atau non-publik.

## Aturan yang mengikat (selalu)

- **Data publik saja, hormati batas laju, dan hanya kerjakan apa yang brief izinkan.** Pada kolektif
  Arecibo: look-up ke MPC boleh, tetapi **melapor/meng-email MPC atau astronom dilarang**. "Tidak
  melapor" itu bagian dari kepatuhan, bukan kelemahan.
- **JANGAN melabeli baris yang tidak kamu ukur.** Verifier menilai "label benar + measid kita beririsan
  dengan tracklet-nya"; brief menyatakan label salah membatalkan **seluruh entri wallet**. Kalau kerucut
  pengukuran/tracklet tak tersedia, **keluarkan baris itu dari payload** — kurang lebih baik daripada mengarang.
- Setiap baris label wajib membawa: `measids` nyata, jumlah deteksi & malam, `rms_arcsec`, dan satu baris
  `reason` yang menyebut dasarnya. Baris tanpa `measids` tidak akan pernah bisa diverifikasi — jangan dihitung sebagai hasil.
- Kandidat tetap kandidat; "discovery" hanya ada setelah MPC menerimanya. Jangan pernah menulis klaim penemuan.

## Alur kerja

1. Baca brief: batas data, skema payload, dan larangan melapor.
2. Rebuild tracklet dari `nsc_dr2.meas` dengan fit garis; buang deteksi < 25 px dari tepi chip.
3. Self-check: fit harus mereproduksi `n_det` dan laju listing sebelum melabeli.
4. SkyBoT di posisi listing, lalu MPChecker di posisi fit (epoch median); catat keduanya.
5. Klasifikasi tiap survivor + `reason`; sweep MPChecker semua survivor di latar, simpan per baris.
6. Susun payload sesuai skema, jalankan validator sampai 0 galat, isi `inference_cost_usd` jujur.

## Prosedur

1. **Rebuild tracklet dari katalog mentah** (bukan dari kolom ringkas apa pun): kerucut
   `nsc_dr2.meas` di sekitar posisi + MJD yang diberikan, lalu fit garis berulang yang di-seed oleh
   posisi **dan** laju yang diberikan listing. Satu deteksi per eksposur; drop deteksi < 25 px dari tepi
   chip 2048x4096 (kelas artefak paling umum di data DECam); toleransi naik bertahap 0.3 -> 4.0 arcsec.
2. **Self-check wajib sebelum melabeli**: bandingkan fit-mu dengan angka listing itu sendiri
   (jumlah deteksi, laju). Bila fit mereproduksi `n_det` dan laju baris itu, metodenya benar; bila tidak,
   periksa ambang/tepinya dulu, jangan langsung menyimpulkan "artefak" (lihat `references/` di bawah).
3. **Cocokkan ke objek dikenal, DUA layanan — SkyBoT saja tidak cukup**: cone search SkyBoT (observer
   W84, epoch tengah baris, V<=24) hanya menemukan objek orbit mapan. Objek survey ber-arc pendek
   (2-3 hari, label MPC "Leave for survey recovery") **tidak ada di himpunan orbit SkyBoT** — terbukti
   lapangan: 8 match SkyBoT vs **21** setelah MPChecker dijalankan (13 label `known` hilang kalau hanya
   SkyBoT). Jadi: SkyBoT di posisi listing, LALU **MPChecker pada posisi hasil FIT kita** (bukan posisi
   listing — posisi listing sering titik deteksi pertama, selisih puluhan arcsec). Match = offset
   `0.0E 0.0S` (MPChecker mencetak offset dalam arcmin, resolusi 0.1' ≈ 3 arcsec) → `known`.
   Periksa juga **geraknya**: match posisi dengan gerak yang tidak cocok tetap dilabeli `known` sesuai
   aturan tertulis, TETAPI konfliknya wajib dicatat di `reason` dan disorot ke operator.
4. **Klasifikasi artefak**: laju terdaftar di luar jendela wajar (2-180 arcsec/j), `rms > 1 arcsec`,
   deteksi tunggal, sumber diam berulang di posisi sama ("stationary sources joined"), atau tepi chip.
5. **MPChecker wajib untuk SEMUA baris survivor**, bukan hanya yang mau diklaim: satu posisi per baris
   (posisi fit, epoch median tracklet), 5 arcmin, V<=24, `oc=W84`. ~6-8 detik per baris dengan jeda
   2,5 dtk, jadi 100+ baris ≈ 10-15 menit — jalankan di latar dan simpan per baris agar bisa dilanjutkan.
   Jangan fan-out paralel ke MPC. Batch-lah sweep ini SEBELUM menyusun payload final.
6. **Tulis payload + validator**: skema brief dipatuhi persis; jalankan validator sendiri sampai 0 galat;
   `inference_cost_usd` diisi estimasi jujur (anggaran token sesi), bukan 0,0.
7. **Bila layanan katalog jenuh** (kolam koneksi bersama habis) jangan menembak per baris: pakai pola
   fan-in di `references/data-lab-tap.md` (satu kueri per (tile, malam) lalu iris lokal).

## Pitfalls

- **SkyBoT HTTP 204 = kerucut kosong, bukan error.** `json.load` pada body kosong melempar
  `Expecting value: line 1 column 1 (char 0)`; ratusan baris "FAIL" palsu muncul karena ini. Tangani 204 sebagai `[]`.
- **Epoch SkyBoT**: signature lama memakai `-ep` dalam **Julian Day** (MJD + 2400000.5). Kirim MJD mentah
  ke `-ep` dan semua objek akan meleset. Signature modern: waktu ISO UTC + `-sr` dalam **derajat** (bukan arcmin).
- **ADQL Data Lab menolak `q3c_radial_query`** (`JSQLParserException`): pakai `ra BETWEEN … AND dec BETWEEN … AND mjd BETWEEN …`.
- **Kolam TAP adalah sumber daya bersama**: `CannotGetJdbcConnectionException … Timeout waiting for idle object`
  tidak bisa diperbaiki dengan retry lebih rajin dari satu IP; kurangi jumlah kueri (fan-in) dan ulangi
  seluruh skrip beberapa putaran. Perlakukan tiap putaran sebagai lotere, bukan kegagalan.
- **Kolom laju di daftar kandidat bukan kebenaran**: baris bisa punya laju di luar jendela wajar sementara
  fit tetap memberi tracklet bagus — klasifikasikan dari pengukuran, dan catat dasar setiap label.
  Kebalikannya juga berlaku: baris ber-laju aneh yang **match MPChecker 0,0'** adalah objek nyata,
  bukan artefak (mis. M072: laju terdaftar 0,28 arcsec/j, ternyata 2008 UG26).
- **Posisi listing biasanya deteksi PERTAMA, bukan titik tengah**: menguji SkyBoT/MPChecker di situ
  memberi selisih sampai ~90 arcsec sehingga match sejati tampak gagal. Pakai posisi fit pada epoch median.
- **`r.find`/parser SkyBoT harus membaca field yang sudah dihitung SkyBoT (`d (arcsec)`)**, jangan
  menghitung ulang dari string `RA (hms)/DEC (dms)` — pernah menghasilkan 90 arcsec palsu.
- **Jangan biarkan sesi agen kembar menulis berkas deliverable yang sama**: hasilnya bisa saling menimpa
  (`results.json`, `SUBMI.txt`). Simpan salinan bernama sebelum menulis ulang, dan muat ulang isi berkas
  sebelum menggantinya.

## Rujukan

- `references/data-lab-tap.md` — bentuk kueri TAP/ADQL, deteksi galat, dan pola fan-in saat kolam jenuh.
- `references/moving-object-lookups.md` — SkyBoT & MPChecker: signature, kuirk 204, langkah cookie, ambang.
- `scripts/tap_csv.py` — pemanggil TAP CSV dengan retry + deteksi galat (stdlib).

## Sumber

- https://datalab.noirlab.edu/
- https://vo.imcce.fr/webservices/skybot/
- https://minorplanetcenter.net/cgi-bin/checkmp.cgi
- https://www.minorplanetcenter.net/

## Verifikasi

- Jalankan `scripts/tap_csv.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
