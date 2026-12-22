# Panel "cuma koin ber-holder yang tampil" — urutan diagnosa

## Panel "cuma koin ber-holder yang tampil" — urutan diagnosa

Gejala: panel cuma menampilkan segelintir koin, semuanya yang punya `holders`,
puluhan koin lain tidak kelihatan padahal syarat gerbangnya (audit >= N + akun X
atau website) sudah disetel. Ini BUKAN satu bug; periksa berurutan:

1. **Baris kosong dari gerbang umur.** Gerbang `terlalu tua` / `lahir di atas
   1 menit` yang menyimpan baris (tanpa nama/simbol/holder/audit) membuat panel
   penuh baris hampa; terukur 64 dari 69 baris di jendela = 74%. Aturan: gerbang
   yang menolak cukup menaikkan penghitung lalu `return`; kalau memang harus
   dicatat (keputusan operator), ikutkan `nama/simbol/xhandle/domain` supaya
   barisnya berbicara.
2. **Koin di bawah ambang audit dibuang sebelum disimpan** -> yang pernah tampil
   hanya koin yang auditnya sudah tinggi (yaitu yang datanya lengkap = ber-holder).
   Simpan dengan `sebab_gugur="audit_kurang"` + angka audit, `dikirim=0`.
3. **`t_lihat` NULL = baris tak terlihat.** Semua kueri panel memakai jendela
   `t_lihat`; menyimpan baris gugur tanpa `t_lihat` (32 koin pernah "hilang")
   membuatnya tidak pernah muncul. Isi `_t["t_lihat"] = time.time()` dan backfill
   `UPDATE koin SET t_lihat=? WHERE t_lihat IS NULL`.
4. **Kegagalan tulis yang senyap.** `simpan_koin_tenang` menelan SEMUA exception
   (memang disengaja agar notif jalan), jadi bug tipe data berbulan-bulan tak
   terlihat: `Error binding parameter N: type 'list' is not supported` membuat
   seluruh baris koin gagal disimpan. **Wajib cetak kegagalan pertama
   (rate-limit 1 pesan/30 s)** — itu satu-satunya cara bug ini kelihatan.
5. **Nilai list/dict masuk kolom angka.** Ubah ke JSON HANYA untuk kolom teks;
   kolom angka/boolean -> NULL. Kalau tidak: panel 500 dengan
   `invalid literal for int() with base 10: '[]'` (pernah kena di
   `domain_pakai`/`x_pakai`).
6. **`database is locked` yang MENETAP** walau proses lain tidak memegang kunci:
   curigai transaksi tertinggal di koneksi SENDIRI. Setelah retry ke-3, tutup &
   buka ulang koneksi bersama (`_reset_koneksi()`), lalu ulangi. Verifikasi dari
   luar: `BEGIN IMMEDIATE` berulang dari proses lain harus langsung berhasil.
7. **Saklar `sumber` OFF** (mis. `pumpfun: false`) membuang SEMUA koin di gerbang
   sumber: `masuk` naik, `lolos`/`gugur` nol, `sumber_luar` tinggi. Baca
   `data/kendali.json` sebelum menuduh kode.

Bukti cepat: `max(t_lihat)` vs `now`, `COUNT(*) WHERE t_lihat IS NULL`, distribusi
`sebab_gugur`, `grep -c "GAGAL simpan"` di log, dan `curl /api/data` (200 atau
pesan galat yang menyebut kolom). Resep lengkap: `references/panel-koin-tidak-muncul.md`.

- **Label alasan di panel dipasang SETELAH `_AMBANG` dihitung.** Menaruhnya di
  loop chip (yang jalan lebih awal) menghasilkan `UnboundLocalError: _AMBANG` dan
  seluruh `/api/data` 500. Sekalian bersihkan label usang: kalau audit sudah naik
  melewati ambang, `sebab_gugur="audit_kurang"` harus dihapus agar tidak ada dua
  angka berbeda untuk koin yang sama.
- **Kolom "LOLOS" di panel = daftar KOIN BARU (semua koin), bukan "lolos gerbang".**
  Kalau operator bertanya "kenapa ini lolos padahal audit 5/14", jawab dengan
  angka `stats.audit_lulus_n` (yang benar-benar >= ambang), jangan mengubah
  daftarnya tanpa diminta.

