## Aturan keras (melanggar = instalasi ditolak / berisiko)

- **Enrollment VPN = sekali pakai per Site ID.** Begitu satu unit terikat, `Enrollment ditutup`. Mini PC yang
  di-reset tidak bisa mendaftar sendiri lagi: **hanya BGN yang bisa melepas ikatan site**, tidak ada cara
  un-enroll dari sisi Mini PC.
- **Token agen per-SPPG dan berbatas waktu** (contoh di panduan: berlaku sampai 16:48 WIB) serta sekali pakai.
  Kalau installer bilang "sudah terdaftar"/gagal: **jangan jalankan installer berulang** — buka dashboard →
  **Instalasi agen** → **[Buat & salin perintah baru]** (tindakan ini me-reset token lama) → tempel yang baru.
  Kalau perintah masih berlaku dan belum dipakai, **[Salin]** saja (tidak me-reset token).
- **1 skrip = 1 unit SPPG.** Jangan pakai perintah/`install-<kode_sppg>.sh` milik unit lain — bisa merusak dua unit.
- Perintah instalasi dan berkas skrip memuat **token/secret key**: dilarang dibagikan ke grup chat, dilarang
  tampil di screenshot atau dokumen laporan.
- Setelah agen berhasil, **hapus berkas skrip** `install-<kode_sppg>.sh` dari Mini PC.

