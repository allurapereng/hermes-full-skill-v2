# SCANNER v2 CEPAT (5 Nov, /root/solscan — pipa tahap pertama)

## SCANNER v2 CEPAT (5 Nov, /root/solscan — pipa tahap pertama)
- `sol_audit`: SATU `httpx.Client` bersama (keep-alive) untuk RugCheck+Jupiter+RPC (dulu tiap panggilan bikin klien baru = TLS handshake ulang). `laporan` ∥ `ringkas_rug` dan `dev-hold` ∥ `lp_lock` ∥ `bundler` lewat `ThreadPoolExecutor` bersama (`_pelaksana()`, 8 benang) — waktu = yang paling lama, bukan jumlah.
- `mesin._proses`: metadata ∥ `pasar` ∥ `dexpaid_cek` bersamaan sejak langkah 1 (dulu berurutan 1-4 dtk/koin). Pakai `dexpaid_cek_aman` supaya tugas yang tak pernah di-await tak melog "Task exception never retrieved".
- Batas tunggu dipangkas: bundler 30/40→12 dtk, lp_lock 25→12, RugCheck 18/15→12 — satu koin lambat tak menahan seluruh auditnya.
- `bundler._sigs` kini mengembalikan TUPLE `(tanda, awal_terjangkau)`; 2 halaman penuh = awal riwayat TAK terjangkau → `ok=False`, info "koin terlalu ramai · awal riwayat tak terjangkau" (dulu menjawab pakai transaksi awal-dari-yang-terakhir = MENYESATKAN).
- HASIL TERUKUR: audit internal 0,25-1,6 dtk (dulu ~1,3-3,5); koin baru distempel `t_audit` pada umur 1,2-4,7 dtk cek 14/14 (dulu lewat sapu: 47-56 dtk); bundler koin 1,3 juta holder 2.143 → 247 ms.
- PROFIL KECEPATAN: `mesin._profil_catat` → `data/scan_profil.json` (tulis atomik tiap 5 koin; rata-rata tahap onchain/sisa/berat/total + min/maks JENDELA 200 koin terakhir — jangan min/maks seumur hidup, satu koin lambat bikin angka nyangkut). Panel membaca di `data()` → `stats.profil` → blok "KECEPATAN SCAND v2".
- JANGAN naikkan pekerja mesin >6: tiap audit memakai sampai 3 panggilan RPC paralel; proxy RPC lokal menolak saat ≥24 benang serentak.

