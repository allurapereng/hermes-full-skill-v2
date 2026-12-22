# Detail references

## Detail references
- `references/tema-terang-dan-grafik.md` — tema putih + status hidup hijau/mati merah (kelas yang di-set JS), grafik sumbu ganda, header 390 px, verifikasi DOM
- `references/hosting-mandiri-php-routeros.md` — panel di hosting yang **mandiri dari VPS**: klien MCP cPanel
  (sesi, body kosong, Imunify360), jebakan mixed-content pada iframe, dan klien RouterOS API dalam **PHP**
  (login `!done` → array kosong yang menipu, `proplist`, cache 10 dtk, bukti kemandirian tanpa mematikan VPS)
- `references/diagnosa-koneksi-pelanggan.md` — pelanggan tidak bisa konek / "adakah setelan yang diubah":
  ukur rasio sesi, DIFF snapshot vs live, tanda tangan log per sisi, bentuk laporan yang diterima operator
- `references/jebakan-yang-sudah-memakan-waktu.md` — Jebakan yang sudah memakan waktu
- `references/pisah-layanan-antar-router.md` — memisahkan hotspot & PPPoE ke dua router (apa yang dipindah,
  transit, migrasi per kelompok POP, jebakan DHCP ganda & profil isolir)
- `references/alokasi-bandwidth-per-user.md` — alokasi BW per pelanggan (ukur jam padat, anggaran total,
  CIR/limit-at per paket, plafon agregat per subnet, prioritas HTB, batas jujur yang boleh dijanjikan)
- `references/audit-dns-routeros.md` — audit setelan DNS: acuan sehat, ambang MTU/TTL, pembatasan port 53,
  bug satu `dns-name` untuk banyak profil hotspot, perbaikan siap-tempel
- `references/prefiks-ip-dan-bentuk-daftar.md` — hitungan prefiks/jumlah IP + bentuk daftar subnet yang muat
  di satu pesan chat
- `references/menulis-obyek-ke-router-lewat-api-buatka.md` — Menulis obyek ke router lewat API ("buatkan setingannya via API")
- `references/kesehatan-data-anti-user-hantu.md` — Kesehatan data (anti "user hantu")
- `references/bungkus-panel-jadi-zip-permintaan-berula.md` — Bungkus panel jadi zip (permintaan berulang operator)
- `references/publikasi-panel-ke-hosting.md` — memublikasikan panel Python ke hosting operator
