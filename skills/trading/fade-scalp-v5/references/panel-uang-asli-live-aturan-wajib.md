## Panel uang asli (live) — aturan wajib
1. **Server hanya membaca berkas**; jangan panggil jaringan di handler (Tor ±3 dtk → browser melihat HTTP `000`). Panel ini tidak punya `self._json`; pakai `self._kirim(200, json.dumps(...).encode(), "application/json")`.
2. **Satu proses per irama**: `live-bot` (eksekusi) · `live-fast` (posisi+algo, 2 dtk) · `live-ws` (harga ~0,3 dtk) · `live-stats` (akun/income/histori, 60 dtk, membaca posisi dari `trade_pos.json`). Menyatukan semuanya → siklus >2 menit, panel beku.
3. **PnL realisasi = NET setelah fee** (`pnl_net`); `Fee` dan `PnL kotor` terpisah; ROE/% histori bertanda.
4. **Alasan penutupan spesifik** (toleransi level 0,15%): `TUTUP PAKSA` (dari `manual_marks.json`, prioritas) · `TP` · `TP CEPAT` (jarak **entry→TP** ≤0,6%) · `SL` · `TRAIL` · `BE`. Jangan kirim `MANUAL`/`UJI` — frontend memetakannya jadi `UJI/LAIN` dan itu dikeluhkan.
5. Statistik dihitung dari **baris yang sama yang ditampilkan**, satu penulis per tabel, signature struktural.

Detail lengkap (endpoint, isi JSON, rumus label, anti-kedip, verifikasi): `references/panel-live-realtime.md`.

