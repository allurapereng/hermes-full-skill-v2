# Verifikasi

- Tembak: **5/5 pemicu memilih skill ini, 0/3 prompt mirip** (audit aksesibilitas, ssrf, nuclei tidak tertarik).
- Angka dork berasal dari sesi nyata 2026-12-20: 59 dork dijalankan, 25 memberi hasil, 26 nol; total 727 item, 156 repo unik.
- Kontrol: dork salah bentuk (`path:"/api/v1"`) = 0, bentuk benar (`path:api/v1`) = 1.046.528 — bukti bahwa sintaks menentukan, bukan keberuntungan.
- Mesin mati pada sesi itu dicatat di `references/mesin-status.md` (sourcegraph Cloudflare, grep.app 429, searchcode 404).
