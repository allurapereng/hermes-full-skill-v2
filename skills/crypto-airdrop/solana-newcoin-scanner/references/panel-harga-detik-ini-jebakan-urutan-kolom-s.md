# Panel: harga "detik ini" + jebakan urutan kolom SQLite

## Panel: harga "detik ini" + jebakan urutan kolom SQLite

- **`simpan_hidup_banyak` pernah menulis kolom bergeser satu** (SQL
  `mint,t,mcap,…` sementara tuple dikirim `mint,mcap,liq,vol,harga,t,…`):
  SELURUH cuplikan jadi sampah — kolom `harga` berisi timestamp, `mcap_usd`
  berisi angka likuiditas, dan `t` berisi mcap. Gejalanya: "% naik" dan mcap di
  panel ngawur/kelihatan kuno. **Urutan kolom WAJIB sama dengan urutan tuple**;
  periksa dengan membaca balik baris yang baru ditulis (`SELECT *` mengembalikan
  kolom sesuai URUTAN TABEL, bukan urutan INSERT).
- Penyegar latar 30s menyapu SEMUA koin jendela. Untuk permintaan panel, pakai
  `segarkan_kini()`: hanya koin terbaru (`LIMIT 90`), **tanpa GeckoTerminal**
  (untuk koin tanpa pool ia 429/timeout — pernah membuat permintaan panel
  menggantung 60 detik), plus `asyncio.wait_for(..., 10)`.
- Penyegaran dijalankan **di luar `_stream_lock`**, kalau tidak satu permintaan
  lambat memblokir semua tab.
- Koin Solana yang belum terindeks Dexscreener: harga dari **kurvanya sendiri**
  lewat `sol_audit.kurva_banyak()` (satu `getMultipleAccounts` untuk ~100 kurva).
  Alamat kurva disimpan di kolom `sol_curve` saat koin discan; koin lama diisi
  `_backfill_kurva()` (8 per putaran).

