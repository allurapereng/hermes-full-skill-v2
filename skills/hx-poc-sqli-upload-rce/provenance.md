# Provenance

- Sumber: exploit-db 52703 (pizzafy-1.0 SQLi + shell upload, nu11secur1ty, 10/12/2026).
  Halaman: https://www.exploit-db.com/exploits/52703 — berkas mentah diunduh, sha256 16 char: lihat hash di `sources/exploit-db/52703.txt`.
- Lisensi kode: GPLv2 (exploit-db) → skill ditandai GPL-SHAREALIKE.
- Diubah dan mengapa: PoC asli bergantung pada host `pwnedhost.com` + cookie PHPSSID; versi ini memakai lab lokal yang bisa dibangun ulang,
  menambah kriteria bukti mesin-terbaca (versi DB, `saved`, `uid=`), jebakan permission `uploads/`, dan urutan bypass ekstensi.
