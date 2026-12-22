## Kecepatan deteksi (terukur, bukan klaim)
- Interval di panel **DETIK**, bukan milidetik: 2s = 2 detik = 2000 ms. Sekarang
  minimal **0,5 detik** (0,5 = 500 ms). 20 ms tidak mungkin: 50 cek/detik per dompet,
  sedangkan satu cek = `getSignaturesForAddress` + `getTransaction` (2 round-trip RPC
  ≈ 300-400 ms) dan blok Solana sendiri ~400 ms.
- **Hasil ukur nyata** (dompet bot aktif, interval 0,5 s, ~130 cek/2 menit): jeda
  deteksi rata-rata **2,0 detik**, min **1 s**, maks **6 s**. Pada interval 2 s:
  ~3 detik.
- **`x-segar: 1` WAJIB** untuk `getSignaturesForAddress` dan batch `getTransaction`
  pada proxy 8547. Tanpa itu jawabannya dari cache (TTL belasan detik) dan transaksi
  baru baru terlihat **10-12 detik** kemudian — itulah penyebab utama "pantau terasa
  lambat" meski interval dikecilkan.
- Jalur yang lebih cepat dari 1 detik hanya **WebSocket push** (`logsSubscribe` per
  dompet). Endpoint WS publik Solana menolak sambungan dari VPS ini, jadi butuh WS
  pribadi (QuickNode/Helius). Selama belum ada, 0,5 s poll adalah batas praktis.
- **Target harus ALAMAT dompet** di mode DOMPET. Username FOMO (mis. `ColdXericFish`)
  ditempel ke mode dompet → RPC `Invalid param` dan panel tampak kosong tanpa sebab.
  Sekarang ada validasi + pesan yang menyuruh pindah ke mode PROFIL.

