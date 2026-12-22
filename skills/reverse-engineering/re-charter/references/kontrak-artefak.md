# Kontrak artefak

## Kontrak artefak

`patch_<nama>.py`
- Hash-gate: membawa SHA-256 build target persis, menolak selain itu, `--force` untuk menimpa.
- `--dry-run` bawaan aman, `--verify`, `--restore`.
- Idempoten: dijalankan ulang pada berkas ter-patch = no-op, bukan patch ganda.
- Menulis diff byte persis dengan assertion byte asli sebelum menulis.
- Mencadang ke berkas sidecar sebelum menyentuh apa pun.

`keygen_<nama>.py`
- Mereimplementasi generator, bukan membypass cek.
- Menyamakan normalisasi input, charset, alfabet, checksum, pemotongan, dan penanganan huruf besar-kecil persis.
- Menyertakan blok self-test terhadap pasangan known-good yang kamu pulihkan, cetak PASS/FAIL.

Pohon rebuild
- Sumber + resep build + catatan singkat tiap perubahan yang kamu buat agar bisa dikompilasi.

`NOTES.md`
- Tabel offset: offset berkas, VA/RVA, byte asli, byte ter-patch, fungsi pemuat, tujuan.
- Label keyakinan per klaim, transkrip verifikasi, status checksum & tanda tangan.

Template siap pakai: `scripts/patch_template.py` (hash-gate + dry-run + verify + restore + backup sidecar, sudah diuji).

Aturan memakai/mengubah template itu:

- **Urutan cek di `--apply`: "sudah ter-patch" DULU, hash-gate kemudian.** Kalau hash-gate ditaruh lebih dulu, jalan kedua pada
  berkas ter-patch berhenti dengan `hash BEDA` dan jalur no-op idempoten tak pernah tercapai.
- **Uji dulu di berkas dummy** sebelum menyentuh target: susun `PATCHES` sintetis, hitung offset dari `xxd` (jangan menebak
  indeks `printf`), lalu jalankan `--apply` → `--apply` lagi (harus "no-op") → `--verify` → `--restore` (hash kembali persis)
  → berkas asing (harus ditolak). Kelima langkah itu yang membuktikan kontrak, bukan pembacaan kode.
- **Byte asli diambil dari dump target**, bukan dikarang: assertion `orig` hanya berguna kalau nilainya berasal dari
  `xxd`/dump di offset yang sama.
- Kontrak yang hanya ditulis sebagai prosa akan mati bersama sesi; kalau sebuah aturan bisa jadi kode, jadikan kode.

