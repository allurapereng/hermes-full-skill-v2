# Provenance

Sumber acuan (teknik, bukan salinan utuh):
- PayloadsAllTheThings — `File Inclusion/README.md`
  URL: https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/File%20Inclusion/README.md
  SHA-256: ef8cf45b3453ecd8baea2413ccb0e400e33fe7ae86cd7bd731af342db2a892b5 (6721 byte, diambil 2026-12-19)
  Lisensi: MIT
- Kelas bug: CWE-98 (PHP File Inclusion) / CWE-22 (Path Traversal). Lab ditulis sendiri, bukan dari repo mana pun.

Yang diambil dari sumber: daftar teknik bypass (`....//`, wrapper `php://filter/convert.base64-encode`),
gagasan log poisoning lewat `User-Agent`.
Yang diubah/ditambah:
- Aplikasi lab minimal (`index.php` + `str_replace('../','')`) dibuat khusus; sumber tidak menyertakan kode ini.
- Prosedur diurutkan jadi rantai bukti ber-gate (baseline → gagal → bypass → filter → uid) dengan kontrol negatif.
- Konfigurasi `CustomLog` vhost, jebakan `\"` pada log Apache, dan `exit` yang menghentikan include
  berasal dari pengujian sendiri, bukan dari sumber.
- Semua perintah diverifikasi pada Docker `php:8.2-apache` (lihat `verification.md`).

Lisensi skill: MIT (selaras dengan sumber utama).
