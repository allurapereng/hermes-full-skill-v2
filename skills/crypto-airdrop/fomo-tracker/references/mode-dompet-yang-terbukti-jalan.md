## Mode DOMPET (yang terbukti jalan)
- Alamat `0x…` → rantai Robinhood; base58 → Solana (deteksi dari bentuk alamat).
- Solana: `getSignaturesForAddress(dompet)` + `getTransaction(jsonParsed,
  maxSupportedTransactionVersion: 1)`; hanya PEMBAYAR transaksi dihitung, dan
  hanya bila token & SOL bergerak berlawanan arah.
- Robinhood: pindai event kurva (`0xec36bf57…` beli, `0x8113d738…` jual) untuk
  token di basis data scanner, saring `topics[-1] == dompet`.
  **WAJIB potong `eth_getLogs` per 20.000 blok** — satu kueri 2 jam ditolak node
  dan kegagalannya senyap (fitur tampak "0 trade"). Cache alamat kurva per token.
- Interval 0,5 detik (default panel): Solana selesai ~2 detik per putaran;
  Robinhood ~8 detik untuk 40 token. Jangan menaikkan frekuensi tanpa mengukur —
  2 RPC per putaran per dompet sudah menjadi batas praktis.
- PnL dihitung biaya rata-rata; sisi BELI tidak punya PnL (masih terbuka).
- Notifikasi Telegram opsional memakai `TELEGRAM_BOT_TOKEN` dari `/root/solscan/.env`.
- Putaran pertama memakai jendela lebih lebar (2 jam) supaya riwayat langsung terisi,
  putaran berikutnya 15 menit; daftar dikosongkan saat target berganti.

