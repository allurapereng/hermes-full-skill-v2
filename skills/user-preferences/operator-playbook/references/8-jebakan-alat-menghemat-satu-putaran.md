# 8. Jebakan alat (menghemat satu putaran)

## 8. Jebakan alat (menghemat satu putaran)

- **Skrip yang berisi escape / format string: tulis berkasnya, jangan heredoc atau
  `python -c`.** `\n`, `%`, dan `$` di dalam `<<'PY' ... PY` dan `-c "..."` dimakan
  shell; gejalanya `SyntaxError` atau output tanpa baris baru, dan biayanya satu
  putaran penuh. Pakai `write_file` lalu jalankan berkasnya; simpan di
  `$BH_AGENT_WORKSPACE` / `~/.hermes/cache/scratch`.
- **Sesudah menyisipkan kode ke fungsi panjang, jalankan endpoint-nya, bukan cuma
  `py_compile`.** `py_compile` meloloskan `UnboundLocalError`; kode yang memakai
  variabel yang dihitung LEBIH BAWAH dalam fungsi hanya meledak saat dipanggil
  (pernah: `/api/data` 500 seluruhnya karena satu label memakai `_AMBANG` sebelum
  didefinisikan). Aturan: sisipkan sesudah definisi, lalu `curl` dan baca body-nya.
- **`pm2 restart` belum tentu memuat kode baru; verifikasi keadaannya**
  (`pm2 jlist` → `pm_uptime`, atau cek perilaku yang berubah). Restart yang
  dilaporkan sukses tapi rute masih lama = patch terlihat "tidak bekerja".
- **Jangan `close()` koneksi database milik proses.** Modul store sering membagi satu koneksi
  global; menutupnya dari jalur kode baru mematikan seluruh proses (`Cannot operate on a closed
  database`, scanner langsung berhenti). Untuk query tambahan, buka koneksi read-only sendiri:
  `sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=5)` lalu tutup koneksi itu.
- **Mengganti makna sebuah setelan wajib disertai migrasi angka.** Contoh nyata: "skor" 0-14
  diganti "kualitas" 0-100 → tanpa migrasi, nilai lama 8 membuat semua koin ditolak dan tampak
  seperti bug baru. Petakan skala lama (≤20 → 62), biarkan `0` tetap berarti "syarat mati", dan
  sebutkan pemetaannya satu baris di laporan.
- **Kolom baru pada tabel yang sudah berisi data**: `ALTER TABLE` idempoten (cek
  `PRAGMA table_info` dulu), lalu **backfill** baris lama. Tanpa backfill, fitur baru menampilkan
  "tidak tercatat" untuk semua data historis dan terlihat rusak. Kalau memang tidak bisa dipulihkan,
  tulis apa adanya ("audit tak tercatat") — jangan mengarang nilai.

