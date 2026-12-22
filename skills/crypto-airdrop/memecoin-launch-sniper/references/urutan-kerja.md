# Urutan kerja

## Urutan kerja

1. **Recon dulu — pastikan platformnya masih HIDUP sebelum nulis satu baris kode.**
   Alamat kontrak dan domain dari dokumentasi / catatan lama / ingatan operator bisa BASI.
   - Domain: `https://dns.google/resolve?name=<d>&type=A` → `Status: 3` = NXDOMAIN (mati).
     Cek VARIAN TLD — satu varian bisa mati dan yang lain hidup (stonk.fun mati, stonkfun.xyz hidup).
   - On-chain: `getSignaturesForAddress(<program>)` lalu lihat `blockTime` signature terbaru.
     Program yang diam berjam-jam tidak akan memunculkan launch baru.
   - Launchpad lama bisa berhenti di blok tertentu dan digantikan kontrak baru. Factory yang
     "resmi" di docs tidak menjamin masih memproduksi event.
   WHY: bot yang menunggu event dari kontrak lega cuma bengong — mahal kalau ketahuan setelah dibangun.

2. **Temukan feed-nya.** Sniper butuh sumber koin-baru yang real-time. Urutan preferensi:
   - `logsSubscribe` langsung ke program launchpad (paling cepat, tanpa pihak ketiga)
   - JSON API launchpad-nya sendiri kalau ada (lihat `references/launchpad-detection-recon.md`)
   - API agregator pihak ketiga (paling lambat, paling rapuh)

3. **Tentukan gerbang masuk (entry gates) SEBELUM membeli.** Gerbang default yang biasa diminta:
   akun X token asli + umur ≤ N minggu · domain asli + umur ≤ N minggu · domain & handle X belum
   pernah dipakai di token mana pun · wallet dev hanya pernah deploy 1 koin. Sumber data per gerbang,
   lengkap dengan perintahnya, ada di `references/gate-data-sources.md`.

4. **Hitung ukuran posisi dari angka nyata**, bukan angka bulat. Rumus, tabel, dan titik optimalnya
   ada di `references/sniper-position-sizing.md`.

5. **Pasang mesin keluar sesuai perintah, jangan dikira-kira.** Aturan tipikal: TP di +100% → jual 50%,
   TP2 di +200% → jual 100%, stop-loss −30%, plus time-exit keras (mis. 2 menit di satu chain, 5 menit
   di chain lain). +100% = harga 2x dari entry. Frasa seperti "naik lagi 200%" ambigu (3x dari entry vs
   2x→6x) — tanyakan, jangan asumsikan.
   **Angka keluar tinggal di TIGA tempat — ubah ketiganya, jangan cuma config:** `config/<bot>.json`
   (yang dibaca proses hidup), blok default di orkestrator (dipakai kalau kunci config hilang), dan
   `RULE` di modul posisi (jatuhan untuk skrip/uji). Ubah config saja = uji lolos tapi bot bisa
   kembali ke angka lama begitu kuncinya hilang. Aturan tipikal yang dipetakan ke kunci:
   `tp1_pct`+`tp1_frac` (fraksi 1.0 = jual SEMUA), `window_tp1_sec` (belum TP → jual semua di pasar),
   `sl_pct`. Konsekuensi yang wajib disampaikan: **aturan dibaca LIVE tiap siklus**, jadi angka baru
   langsung berlaku ke posisi yang SEDANG terbuka, bukan cuma yang baru.
   **Jebakan `tp1_frac=1.0`:** penangan aksi `TP1` umumnya cuma menandai `tp1_done` lalu `return`
   (benar saat fraksinya 0.5 — masih ada sisa). Begitu fraksi jadi 1.0, posisi nyangkut **TERBUKA
   dengan 0 koin** dan nanti memicu jual-sisa di posisi kosong. Kalau `fraksi >= 1.0`, tutup posisi
   saat itu juga. Bukti rujukannya: modul mesin lama (mis. `engine.py` sisa template) sering masih
   ada tapi SUDAH TIDAK DIPANGGIL — pastikan dulu modul mana yang hidup (`search_files` impor di orkestrator)
   sebelum menyimpulkan ada dua mesin keluar yang bentrok.
   Uji deterministiknya (tanpa nunggu pasar): suntik umur + PnL buatan dan cetak putusannya per kasus —
   −24,9% tahan / −25,0% keluar · +49,9% tahan / +50,0% jual SEMUA · umur 179s tahan / 180s jual semua.
   Resep + jebakan batas float (angka PAS di ambang bisa lolos karena IEEE754) di
   `references/exit-rules-config-and-tp1-all.md`.

6. **Baru bangun.** Adaptasi kerangka yang sudah ada kalau operator menyodorkan satu; jangan rombak
   arsitekturnya. Tambah modul per-chain (`sol/`, `evm/`) alih-alih menulis dua bot terpisah —
   deteksi chain dari format CA (`0x`+40hex = EVM, base58 32–44 char = Solana).

