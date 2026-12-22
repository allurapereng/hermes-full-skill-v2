## Panel TEMBAK: depan publik, setelan terkunci

- `publik.py` (PM2 `tembak-publik`, 127.0.0.1:8098) = gerbang publik: login server-side memakai
  sandi dari `data/akses_panel.txt` (600), lalu menyajikan `/api/publik` yang **membuang
  `setelan`, `aturan`, `eksekusi`, `pindai`, `preset`**. Halaman: `web/publik.html`.
- Proksi 8080 (`solscan/web/panel.py`) memetakan: `/tembak` + `/tembak/api/publik` → 8098,
  sisanya → 8099 (panel asli, wajib login); `/tembak/setingan` dan `/tembak/panel` diarahkan ke `/`.
- Alasan dibuat proses terpisah: bot tembak (8099) sedang memantau posisi — menambah rute di sana
  berarti restart bot. Gerbang publik berdiri sendiri, bot tetap jalan (bukti: `ps -o etimes=`).
- Sandi panel diganti = `pm2 restart tembak-publik` (bukan bot); kalau tidak, login gerbang gagal 401.

