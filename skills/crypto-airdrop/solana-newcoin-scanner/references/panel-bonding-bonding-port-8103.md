# Panel BONDING (`/bonding`, port 8103)

## Panel BONDING (`/bonding`, port 8103)

Aturan bos ku: tampilkan koin **bonding > 25%** yang **rilis ≤ 15 menit**; begitu
lewat 15 menit koin WAJIB hilang dari daftar (bukan disembunyikan).

- Proyek `/root/bonding` (PM2 `bonding`, proksi `/bonding` di `web/panel.py`
  solscan). Paket Python-nya bernama **`bnd`**, BUKAN `app`: kalau memakai nama
  `app`, `sys.path.insert(0,'/root/solscan')` akan membayangi paket sendiri dan
  impor jadi salah sasaran. Dengan `bnd`, `from app import robin, sol_audit`
  tetap menunjuk modul scanner.
- Sumber = tabel `koin` di `data/solscan.db` (baca saja), bukan API pihak ketiga.
  Bonding yang masih NULL dilengkapi dari rantai: Robinhood `quote_eth/3,9`,
  Solana `sol_audit.kurva()` (realSolReserves/85). Maksimal 14 koin per putaran.
- Penyegar latar 6 detik; UI menarik `/bonding/api/data` tiap 5 detik. Filter umur
  dijalankan di server (`umur > menit*60` -> `dibuang++`), jadi koin yang lewat
  batas otomatis keluar walau halaman tidak di-refresh.
- Kolom **SISA** = sisa waktu sebelum koin dibuang (mm:ss) — ini yang membuat
  aturan 15 menit kelihatan bekerja, bukan cuma klaim.
- **Nama kolom DB jangan ditebak**: `koin` TIDAK punya kolom `harga`/`graduated`
  (yang ada `ready_graduate`, `punya_pool`, `evm_phase`). Query yang menyebut
  kolom fiktif langsung gagal `sqlite3.OperationalError` di seluruh panel.
- **Solana WAJIB dicari dari PROGRAM, bukan dari basis data.** DB scanner bisa
  kosong berjam-jam sehingga panel bonding tampak "Robinhood saja". Ambil
  `getSignaturesForAddress` pada pump.fun (`6EF8rrect…`) dan pump-swap
  (`pAMMBay6…`), baca transaksi borongan, kumpulkan mint dari `preTokenBalances`
  DAN `postTokenBalances` (penjual yang menghabiskan saldo hanya muncul di pre —
  melihat post saja membuang separuh koin), lalu bonding dari `sol_audit.kurva()`
  dan umur dari tanda tangan TERTUA mint itu.
- **`maxSupportedTransactionVersion` WAJIB 1.** Rantai sekarang mengirim transaksi
  versi 1; meminta 0 menjawab `-32015 "Transaction version (1) is not supported"`
  untuk ~2/3 transaksi → panel terlihat kosong padahal RPC sehat. Terukur: versi 0
  = 4 dari 12 terbaca, versi 1 = 12 dari 12.
- **Jangan saring tanda tangan berdasarkan `err`.** Di pump.fun mayoritas tanda
  tangan terbaru adalah transaksi GAGAL (bot sniping): terukur 1 lolos dari 320
  setelah disaring, sehingga tidak ada koin yang ditemukan. Baca semuanya,
  transaksi gagal otomatis dilewati saat parsing (`meta.err`).
- **320 tanda tangan hanya beberapa detik** perdagangan. Pakai halaman berantai
  (`before`) — 5 halaman × 1000 untuk pump.fun — dan simpan hasil penemuan
  (cache 90 detik) supaya penyegar 6 detik tidak ikut menunggu 30-60 detik.
- `httpx` harus diimpor eksplisit di modul penemu; kalau lupa, `NameError`
  tertelan `try/except` dan hasilnya "0 koin Solana" tanpa pesan apa pun.
- Kurva pons mulai di ~40-43% bonding (1,68 dari 3,9 ETH), jadi hampir semua koin
  Robinhood baru memang > 25% sejak detik pertama — itu benar, bukan bug filter.

- **Skor & audit wajib DISALIN dari panel utama** (`GET http://127.0.0.1:8080/api/data`,
  cache 10 detik), BUKAN dihitung ulang di panel lain. Percobaan menghitung sendiri
  (`panel._d_skor` + `tampilan.cek_audit` + `skor2`) menghasilkan SELISIH SISTEMATIS:
  skor -4 dan audit -2 per koin (mis. 26/6 vs 22/8) karena panel utama memakai
  `_d_audit()` yang menyuntikkan harga HIDUP (`kini`, `liq_kini`) — 14 dari 14 koin
  berbeda. Setelah menyalin dari `/api/data` (termasuk `chips` 14 baris untuk detail),
  hasilnya 100% sama. Aturan: satu koin hanya boleh punya satu skor/audit.
- Detail yang ditampilkan di baris bonding: kolom **AUDIT** (x/14 + chip cek yang gagal)
  dan **SKOR** (x/100), klik baris membuka blok audit 14 baris + holders/top10/pajak/
  LP lock/bundler/dev/website/akun X/label/link. Simpan `chips` panel utama apa adanya
  supaya teks alasannya juga identik.
- **Link GMGN hanya untuk Solana** — `cfg.link_gmgn()` selalu membentuk URL `/sol/token/`,
  jadi untuk koin Robinhood link itu menyesatkan; sembunyikan, sisakan FOMO.

