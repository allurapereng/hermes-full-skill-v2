## 3. Pipeline (berurutan, fail-fast)

**Tahap 1 — Screen (gerbang keras).** Semua harus lolos, kalau tidak REJECT:
- Solana; MC $5K-$100K; likuiditas >$5K; belum naik +100% dalam 24 jam
- Ada TG/Discord aktif; website nyata (bukan template AI); use case tertulis

**Tahap 2 — Pola viral (0-100).**
- Narasi viral +30 · kecepatan boost +25 · umur <6 jam +20 · komunitas organik pra-pump +15 · kualitas eksekusi +10
- >70 keyakinan tinggi · >80 ALPHA ALERT

**Tahap 3 — Keamanan (gerbang, WAJIB dari data on-chain).**
Semua harus lolos, satu gagal = REJECT:
- Mint authority revoked · freeze authority revoked
- Token program standar (Token-2022: periksa ekstensi bahaya — transfer fee, permanent delegate, transfer hook, default frozen)
- LP terkunci/dibakar (cek pemilik akun LP)
- Ada rute JUAL (simpan quote Jupiter; kalau quote 0 atau error = honeypot)
- Tidak ada blacklist/pause tersembunyi · metadata tidak bisa diubah pemilik
- `rugcheck.xyz` risalah: tidak ada risiko level `danger`
- Catatan: **TokenSniffer tidak berlaku untuk Solana** (itu EVM). Pengganti terukur: `references/alat-solana-nyata.md`.

**Tahap 4 — Tokenomics.**
- Wallet terbesar <20% · top5 <50% · token tim terkunci + vesting
- Tidak ada unlock dalam 7 hari · tidak ada sniper whale >5% dari blok pertama · holder tumbuh organik

**Tahap 5 — Riset.**
- Wallet dev bersih, tanpa rug sebelumnya · use case berbeda · ada roadmap · marketing hidup

**Tahap 6 — Potensi CEX (0-100).**
- Probabilitas MEXC/Bitget/Binance dari pertumbuhan volume, kekuatan komunitas, keunikan narasi

