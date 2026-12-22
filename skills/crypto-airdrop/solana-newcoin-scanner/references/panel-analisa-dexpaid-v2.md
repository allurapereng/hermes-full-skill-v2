# Filter v2 hemat token (/analisa + /dexpaid)

Direktif tetap bos ku untuk SEMUA panel scan: tidak ada scan berulang/double
job, RPC pribadi dulu, API berbayar (Dexscreener/QuickNode) hanya bila RPC
pribadi tidak menemukan info baru, dan koin bernilai kecil TIDAK BOLEH membakar
kuota. Pola yang terbukti (analisa 8112, dexpaid 8111):

## Saring SEBELUM panggilan hulu yang mahal

- Di `/analisa` (`_hitung`), koin tidak-naik (mcap akhir riwayat tidak di atas
  mcap awal) dengan audi (x_follower) < 5 (`AUDI_MIN`) DIBUANG sebelum
  `_mcap_sekarang(semua_mint)` — putaran pertama terbukti 57 koin gugur tanpa
  satu panggilan pun. Ini titik hemat terbesar: batch mcap live 30-per-minta
  hanya boleh dibayar koin yang pantas tampil.
- Di `/dexpaid`, `audi < 5` masuk KLAUSA SQL (`AND COALESCE(x_follower, 0) >= 5`),
  bukan saringan Python sesudah data terkumpul — koin yang gugur tidak pernah
  dibawa ke penilai PAID.
- Aturan umum: setiap filter yang bisa dievaluasi dari data lokal (DB/snapshot)
  HARUS berjalan sebelum panggilan jaringan, bukan sesudah.

## Daftar tampil dan angka rezim DIPISAH

- Rincian hanya berisi status NAIK ("tampilkan koin naik saja"); koin bukan-NAIK
  dinaikkan penghitung (`jumlah_turun`/`jumlah_datar` + `disembunyikan_bukan_naik`)
  lalu `continue`.
- `ringkas.naik/turun/datar` TETAP dihitung dari populasi penuh. Belijual memakai
  pembagian rezim itu (`_analisa_koin`); kalau dihitung dari daftar tampil,
  rezim selalu "100% naik" dan logika rezim belijual berubah makna diam-diam.
- Kembalikan blok audit `ringkas.disaring` (`mode`, `audi_min`,
  `dibuang_audi_kecil`, `disembunyikan_bukan_naik`, `audi20k_tetap_masuk`) supaya
  setiap angka bisa diperiksa — bos ku menuntut SATU angka per metrik yang
  terbukti dari data nyata.

## Jebakan yang sudah dibayar

- **Naik = `akhir > awal` STRICT.** Koin satu-snapshot punya akhir == awal;
  memakai `>=` mengangkatnya jadi "naik" sehingga pra-saring tidak pernah
  membuang apa pun (penghitung `dibuang_audi_kecil` nyangkut di 0).
- **Jaga pembagi:** nilai opsional wajib lewat `(_angka(x) or 0) < batas` —
  `_angka(None)` mengembalikan None dan `None < int` meledakkan SELURUH putaran
  hitung (panel 502, galat baru hanya kelihatan di err.log setelah restart).
- **Audi (x_follower) hanya ada di solscan.db tabel `koin`**, tidak di
  riwayat.db (`koin` riwayat tidak memuat kolom itu) — muat peta
  `mint → x_follower` sekali per putaran dari solscan.db (mode `ro`), jangan
  menebak kolom ada di DB lain.
- Jawaban API `/analisa`: kuncinya `ok/rincian/ringkas/kelompok/wawasan`; daftar
  koin = `rincian` — BUKAN `koin`. Mem-poll kunci salah terlihat seperti
  "panel kosong" padahal datanya ada.
- Aturan umur tetap seperti sebelumnya: koin > 1 jam dibuang (`UMUR_MAKS_MENIT`),
  koin naik di atas ambang mcap tetap masuk (tidak ada filter atas).

## Kaitan

- Saklar ON/OFF per panel di /setingan:
  `references/panel-setingan-dan-status.md` (SAKLAR PANEL).
- Panel yang mengonsumsi hasil analisa+dexpaid: `references/belijual-v2.md`.
