# Provenance — merge 9 skill Google Workspace

Klaster: 9 skill `agent/*` (google-calendar, google-contacts, google-docs, google-drive,
google-forms, google-sheets, google-slides, google-tasks, gmail) plus `productivity/google-workspace`
yang menutupi domain yang sama dengan implementasi lain. Semua dipindah ke
`skills-arsip/merge-gws-makepad-odoo-20261220-001009/<kategori>__<nama>/` dengan `MANIFEST.json`
(sha256 + byte per berkas) dan `restore.sh`.

Tipe merge:
- **M1** (duplikat pola): blok "Connecting", "Rules", "Verifikasi", kontrak `status`/`disconnect`,
  dan aturan bahasa keluaran identik di 9 sumber → satu `references/koneksi-akun.md` dan
  `references/aturan-aman.md`.
- **M5** (perintah sama, objek beda): sembilan layanan berbagi satu CLI; sekarang satu tabel pilih
  layanan menggantikan sembilan deskripsi yang saling menutupi.
- **M2** (saling melengkapi): Drive ↔ Docs/Sheets/Slides untuk unggah balik artefak; dulu
  dirujuk antar skill, kini satu berkas bisa menautkannya.

- **M3** (langkah saling melengkapi): `google-workspace` menyumbang pemasangan OAuth mandiri,
  brief harian, dan tabel operator pencarian; semuanya dipindah ke `references/jalur-oauth.md`,
  `references/daily-brief.md`, dan tabel operator di `references/gmail.md`.

Yang ditingkatkan:
- **Peta dua backend** (`references/pilih-backend.md`): sumber hanya menulis sintaks wrapper
  `hatch_gws_cli`; verifikasi menemukan biner publik `gws-cli` memakai verb dan tidak punya
  `tasks`/`forms`. Router memuat keduanya + aturan deteksi, jadi perintah tidak lagi salah sintaks
  di lingkungan tanpa wrapper.
- Satu matriks konfirmasi (privat vs mengarah ke orang lain) menggantikan sembilan variasi.
- Aturan angka Gmail (label counter vs `resultSizeEstimate`) dipusatkan agar hitungan tidak
  dilaporkan sebagai tebakan.

Koreksi dari bukti eksekusi (tidak ada di sumber): `gws-cli 1.8.0` menolak `drive files list`
(`No such command 'files'`) dan tidak punya subperintah `tasks`/`forms` — didokumentasikan sebagai
batas backend, bukan sebagai "tidak didukung".

Lisensi MIT dipertahankan di arsip. Tidak ada berkas upstream bertanda NOTICE pada klaster ini.
