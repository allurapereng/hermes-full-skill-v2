# Data Lab TAP — kueri CSV, galat, dan pola fan-in

## Bentuk kueri yang bekerja

```
POST https://datalab.noirlab.edu/tap/sync
body (urlencoded): REQUEST=doQuery & LANG=ADQL & FORMAT=csv & QUERY=<adql>
```

- Skema/tabel: `GET https://datalab.noirlab.edu/tap/tables` (VOSI; XML besar ~20 MB — simpan ke disk, jangan
  dicetak), capabilities: `/tap/capabilities`.
- Kolom `nsc_dr2.meas` yang cukup untuk tracklet:
  `measid, ra, dec, mjd, raerr, decerr, mag_auto, magerr_auto, filter, exposure, ccdnum, x, y, flags, objectid`.
- **`q3c_radial_query(...)` DITOLAK** oleh parser ADQL layanan ini
  (`JSQLParserException: Encountered "q3c_radial_query ( ra"`) → pakai `ra BETWEEN … AND dec BETWEEN … AND mjd BETWEEN …`.
- Kueri sinkron bisa 20-60 s saat layanan lengang; beri timeout 120-420 s, jangan 30 s.

## Cara memastikan respons sukses

- Respons sukses = CSV yang baris pertamanya header (mis. `measid,ra,dec,…`).
- Galat datang sebagai VOTable berisi `<QUERY_STATUS value="ERROR">` + teks penyebab → deteksi itu dan ulangi.
- Kueri probe pakai `SELECT TOP 1 …` supaya murah.
- Tidak terlihat pemotongan senyap pada respons ~30-40 ribu baris; tetap bandingkan jumlah baris dengan
  kerapatan wajar (untuk `nsc_dr2.meas` + DECam satu malam: ~2 x 10^5 baris/deg^2).

## Gejala kolam jenuh (dan mengapa retry tidak menolong)

```
QUERY_STATUS value="ERROR" CannotGetJdbcConnectionException:
  Could not get JDBC Connection; … pool error Timeout waiting for idle object
```

- Ini kolam koneksi **di sisi layanan**, dipakai bersama semua pengguna. Menambah worker, mengganti IP, atau
  mempercepat retry tidak menambah jatah; halaman antrean async (`/tap/async`) bisa menunjukkan ratusan job
  PENDING sementara kueri sinkron tetap gagal.
- Jangan menyimpulkan "layanan mati": kueri sesekali lolos di jendela yang sama. Perlakukan tiap percobaan sebagai lotere.

## Pola fan-in (yang menyelamatkan pekerjaan)

Masalah: N target, masing-masing butuh kerucut kotak kecil. Saat kolam jenuh, N kueri kecil praktis nol peluang.

Resep:

1. Kelompokkan target menurut kunci alami data itu — untuk survei malam-per-malam: **(tile, malam)**
   (malam = MJD - 0.5 dibulatkan ke hari kalender, karena satu malam pengamatan melewati tengah malam UTC).
2. Untuk tiap kelompok: satu kueri kotak **gabungan** (bounding box anggota + padding ~0.09 derajat,
   RA dipadatkan dengan 1/cos(dec); jendela waktu min-0.5 … max+0.5 hari). Simpan respons mentah sebagai
   satu "kubus" `cache/raw-<tile>-<malam>.csv`.
3. Iris lokal: untuk tiap anggota, saring baris di dalam kotaknya sendiri (mis. ±0.075 deg dan ±0.45 d)
   lalu tulis `cache/<id>.csv` dengan header yang sama. Sisa pipeline tidak berubah.
4. Retry per kelompok: timeout 300-420 s, ~6 percobaan, jeda 6 s; kelompok yang gagal dilewati dan dicoba
   lagi pada putaran skrip berikutnya (bungkus seluruh skrip dalam loop retry).

Angka dari pemakaian nyata: 106 target → **11 kueri kelompok**; kerucut terkumpul 19 → 115 dari 125 dalam
beberapa putaran, sementara pendekatan satu-kueri-per-target mandek berjam-jam.

## Catatan operasional

- Janji "kerucut per target" dibuat skrip terpisah dari pengiris agar bisa dijalankan ulang tanpa kerja ganda:
  kandidat yang sudah punya `cache/<id>.csv` yang sehat dilewati.
- Validasi berkas cache minimal: ada header yang benar dan ukuran > ~40 B (berkas 0 byte/HTML galat tampak seperti cache).
- Selalu catat jumlah kerucut yang terkumpul per putaran; itulah satu-satunya ukuran kemajuan yang jujur.
