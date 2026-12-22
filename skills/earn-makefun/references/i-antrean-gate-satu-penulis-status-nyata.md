# i. Antrean & gate: satu penulis, status nyata

### i. Antrean & gate: satu penulis, status nyata

`ANTREAN-SUBMIT.json` dibaca-ditulis oleh beberapa proses sekaligus (mesin, pabrik-entri, ulang-gagal,
submit-antrean). Kalau masing-masing menulis sendiri, entri yang **baru lolos gate hilang** ditimpa proses
lain — mesin tetap `online`, laporan tetap bilang siap, tapi antrean mengecil tanpa error.

- Semua operasi antrean WAJIB lewat satu modul penulis (`/root/makefun/antrean.py`: `ambil/tambah/hapus/perbarui`)
  yang memakai `flock(LOCK_EX)` lalu menulis `PATH.tmp` + `os.replace` (atomik). Pola kode + alasan: `references/antrean-dan-gate.md`.
- Gate "sudah pernah dikirim" **tidak boleh percaya ledger**: baca `GET /api/submissions/<id>` dan izinkan
  mengulang bila status `failed`/`cancelled` (Force_Last), lewati bila `finished`/`queued`. Override manual:
  `MESIN_ULANG=1`. Ledger mencatat PENGIRIMAN; hanya server yang mencatat HASIL.
- Judul dibaca dari `TITLE.txt` **sebelum** cabang `MESIN_TANPA_SUBMIT`. Kalau dibaca setelah `return`,
  setiap entri ANTRE menyimpan judul brief dan seluruh kerja judul gaya juara hilang tanpa jejak.
- Jangan menambah akun untuk melipatgandakan kuota: `RULES.txt` mendiskualifikasi >1 akun per orang dan fase
  final memindai entri untuk kopi. Skala sah = 5 submit/hari, 10 submission/bounty, variasi di dalam akun.

