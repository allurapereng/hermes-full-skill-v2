# Lane NAIK dimatikan — fokus scan ke koin LULUS gerbang

Perintah operator 11 Okt 2026: matikan notif "NAIK TIDAK LAYAK BELI", koin
naik-tidak-layak jangan di-scan aman/anti-rug (bikin lambat), fokus scan hanya
koin LAYAK BELI, koin yang gugur gerbang dibuang.

## Peta lane (hoodsniper) supaya tahu apa yang boleh dimatikan

| Lane | Modul | Sumber koin | Dikasih apa | Saklar |
|------|-------|-------------|-------------|--------|
| NAIK (tidak layak beli) | `gates/naik_awal.py` | `naik.daftar()` dari `orchestrator._on_token` | pantau mcap 5s + hitung pemegang saat naik -> `_notif_naik_awal` (di dalamnya 2x scan wallet jahat) | `naik_enabled`, `naik_notif` |
| JOS (koin LAYAK naik) | `gates/jos_naik.py` | `jos.daftar()` LANGSUNG dari orkestrator (baris ~2936), bukan dari naik_awal | notif koin layak yang naik >= `jos_naik_pct` | `jos_enabled` |
| LAYAK BELI | `gates/layak_beli.py` | `layak.daftar()` dari orkestrator | notif + tanda AMAN/JAHAT + cek jahat segera | `layak_cek_sec` |
| Perekam dump | `orchestrator._sweep_pumpdump` (fungsi SENDIRI) | `pantau_scan` + `_muat_lolos()` | tandai wallet jahat dari pola pump&dump | `pumpdump_aturan` |

**Jangan salah matikan:** `_notif_naik_awal` dan `_sweep_pumpdump` adalah fungsi
BERBEDA (cek batas `async def` sebelum mematikan salah satu). Mematikan notif
NAIK tidak mematikan aturan dump.

## Cara matikan dengan aman (3 titik)

1. `config/sniper.json`: `naik_enabled: false` + `naik_notif: false`.
   `naik_enabled=false` bikin `NaikAwal.loop()` PULANG lebih awal (satu log
   "[NAIK] scan naik-awal MATI") dan `daftar()` langsung `return` -> nol polling,
nol RPC buat koin gugur gerbang. Ini yang menghemat paling banyak.
2. `gates/naik_awal.py`: helper `notif_nyala()` + pagar sebelum memanggil
   `_notif_naik_awal` (jadi kalau lane dihidupkan lagi tanpa `naik_notif`,
   koin gugur tetap dibuang tanpa scan).
3. `orchestrator._notif_naik_awal`: pulang awal kalau `naik_notif` mati —
   pagar kedua supaya scan wallet jahat di dalamnya tidak mungkin jalan.

## Verifikasi (wajib, jangan cuma "sudah dipatch")

- `[NAIK] scan naik-awal MATI (naik_enabled=false)` muncul sekali di log.
- Hitung `[NAIK] notif` SESUDAH stempel waktu restart -> harus 0.
- `[JOS] scan JOS-NAIK HIDUP` masih muncul + `[LAYAK] notif` tetap jalan.
- `[PUMPDUMP] ON` + `jejak dimuat N koin` tetap muncul.

## Jebakan waktu mematikan lane

- **Antrean notif hilang saat restart**: `asyncio.Queue` hidup di memori; kalau
  ada bantasan Telegram panjang, restart malah MENGHAPUS notif yang mengantre.
  Biarkan proses jalan, jangan restart, sampai bantasan lewat.
- **Jangan hapus docstring saat menempel pagar**: menyisipkan kode di antara
  baris pertama docstring dan penutupnya membuat sisa teks jadi kode ->
  `SyntaxError` (kasus nyata: pesan error menunjuk fungsi LAIN, bukan yang
  diedit). Setelah patch, WAJIB `py_compile` sebelum `pm2 restart`.
