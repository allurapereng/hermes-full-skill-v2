# 5c. Buku besar temuan & daftar siap-kirim

## 5c. Buku besar temuan & daftar siap-kirim

Bos melaporkan sendiri ke platform, jadi agen wajib menjaga status tiap temuan rapi — kalau tidak, laporan yang sudah
terkirim muncul lagi sebagai "siap kirim" dan mesin notifikasi membunyikannya berulang.

- **Begitu bos bilang sebuah temuan sudah dilaporkan**, tandai di TIGA tempat sekaligus: berkas bukti (header
  `✅ SUBMITTED <tanggal> oleh operator`), berkas form, dan buku besar kiriman (`submissions.json`: platform, program,
  judul, severity, status `awaiting_triage`, `next_check` 7 hari). Berkasnya TIDAK dihapus.
- **Mesin notifikasi wajib ikut dipatch**: pola tolaknya harus memuat `submitted|terkirim|sudah dikirim|already reported`,
  kalau tidak dokumen yang sudah dikirim akan dibunyikan lagi. Uji dengan menjalankan notifier sekali → harus
  melaporkan "0 temuan baru".
- **Pencabutan (operator bilang bukan target, atau program suspended/closed)** = beri penanda `⛔ RETRACTED` di awal
  berkas sumber, pindahkan form ke `arsip/RETIRED-<nama>/` (arsipkan, JANGAN hapus), tulis alasan + tanggal di
  `CATATAN.md`, dan catat status program di registri (`queue/PROGRAM-STATUS.json`). Di berkas daftar siap-kirim,
  coret barisnya DAN pasang banner `RETRACTED` di awal blok laporannya — supaya tidak mungkin tersalin ulang.
- **Sebelum menyatakan "belum pernah dilaporkan", baca LEDGER target — BUKAN hanya buku besar kiriman.**
  `submissions.json` sering tertinggal (kiriman lama tidak tercatat), sehingga agen menyuruh bos mengirim
  laporan yang sudah ada → duplikat yang harus ditarik sendiri oleh bos. Urutan periksa: (1) LEDGER target
  (`targets/<slug>/findings/LEDGER.md`, ada baris "TICKET #…"), (2) `submissions.json`, (3) header berkas
  bukti/form. Kalau salah satu menyebut sudah dikirim → perlakukan sebagai SUDAH DIKIRIM, dan tulis teks
  penutup duplikat untuk bos (satu paragraf: "this duplicates #X, please close/merge") supaya reputasinya utuh.
- **Buku besar kiriman wajib LENGKAP, termasuk kiriman yang terjadi sebelum nomor tiket dicatat.**
  Tambahkan entri backfill (`reported_by: operator`, `ticket: tidak dicatat`, `next_check` 7 hari).
  Buku besar yang bolong = akar semua duplikat dan daftar siap-kirim palsu.
- **Cocokkan aset ke daftar aset PROGRAM yang benar SEBELUM menulis form laporan.** Keluarga brand sering punya
  beberapa program dengan gerbang & bayaran berbeda, dan host yang mirip bisa milik program lain — ambil daftar aset
  dari API/halaman program (bukan dari kemiripan nama), tulis slug program + gerbang di kepala form, dan kalau asetnya
  ternyata milik program lain: pindahkan form ke sana atau arsipkan. Menulis form untuk program yang salah = kerja hangus
  (ditolak OOS) meski temuannya nyata.
- **Daftar siap-kirim punya SATU sumber otoritatif** — berkas kecil (mis. `forms/SIAP-KIRIM.json`) yang memuat
  target · kelas · program · gerbang · biaya · path form, diperbarui setiap status berubah. Notifier/papan membaca
  berkas itu, bukan menghitung ulang dari tafsir indeks. Menghitung ulang dari indeks membuat entri yang sudah
  dikirim / sudah dinyatakan tidak valid muncul lagi sebagai "siap kirim".
- **Berkas yang gagal audit wajib ditandai `⛔ RETRACTED — TIDAK VALID` di kepalanya** (diferensial hilang,
  403 tanpa dampak, absence-only) supaya hilang dari semua daftar & notifikasi — bukan cukup dicatat di chat.
- **Indeks temuan hidup tidak menghitung yang sudah dikirim/dicabut.** Kalau angkanya berbeda dari total temuan, sebutkan
  penyebabnya di baris itu ("angka ini tidak menghitung yang sudah dikirim dan yang dicabut") — jangan biarkan bos
  mengira ada temuan hilang.
- **Begitu bos menyerahkan satu kiriman, langsung cari penggantinya** (tebar jala baru tanpa diminta). Antrean kirim
  yang kosong = kerja hari itu terlihat berhenti.

