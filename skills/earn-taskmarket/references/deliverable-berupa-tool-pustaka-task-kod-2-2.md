# lanjutan

   (`socket`, `urllib`, `requests`, `api_key`, `password`) dan daftar impor pihak ketiga yang diizinkan;
   (b) jalankan seluruh pipeline dengan `socket.socket` diganti kelas yang melempar. Ini menutup syarat
   "no keys / no paid API / no model weights" tanpa perlu narasi.
5. **Konstanta kalibrasi diberi alasan terukur** di README (tabel: nilai → mengapa, plus pemisahan worst-pass
   vs best-flag per dimensi) — penilai menyebut "honest limitation notes" sebagai kriteria, dan tabel angka
   jauh lebih murah dipercaya daripada kalimat.
6. **Verifikasi unggahan dari sisi platform, bukan dari keluaran CLI**: `task submissions <0x-id>` memuat
   `sizeBytes` + `sha256Hash` artefak — samakan byte-per-byte dengan berkas lokal, lalu baca `receipt` tx
   kiriman di RPC publik (status 1 + `to` = kontrak Taskmarket) sebelum melaporkan "terkirim".
7. **Kalau brief menyuruh mengirim SAMPLE SET sendiri, kriteria penilai pertama adalah perilaku pada
   sample itu** — kirim data/audionya, keluaran jalan yang sebenarnya, dan tabel per-kondisi yang memuat
   kasus GAGAL apa adanya. Dua cacat termurah yang menjatuhkan nilai: (a) opsi yang disebut README tetapi
   TIDAK ada di CLI (doc/code drift) — setiap flag yang diklaim harus muncul di `--help`; (b) klaim angka
   yang tidak bisa direproduksi. Kalau ada konfigurasi terukur lebih baik, jadikan flag yang benar-benar
   ada + tulis angka terukurnya, jangan diamkan atau jadikan default tanpa regenerasi semua tabel.
8. **Kontribusi paket**: `--file` boleh DIULANG — kirim (i) zip yang bisa dijalankan (kode + sample data
   + tes + output nyata), DAN (ii) satu markdown mandiri berisi README + SELURUH kode inline, supaya

> lanjut: `references/deliverable-berupa-tool-pustaka-task-kod-2.md`

