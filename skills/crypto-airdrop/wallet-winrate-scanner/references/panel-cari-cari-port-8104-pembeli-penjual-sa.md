# Panel CARI (`/cari`, port 8104) — pembeli/penjual satu koin

## Panel CARI (`/cari`, port 8104) — pembeli/penjual satu koin

`/root/cari` (PM2 `cari`, paket Python **`cariapp`**, proksi `/cari` di panel solscan).
Masukkan CA → 100 dompet teratas: PnL USDT, PnL persen, waktu beli, market cap saat
beli, winrate & PnL 7 hari dompet, tombol GMGN (`https://gmgn.ai/<sol|eth>/address/<w>`).

- Sumber: Solana = `getSignaturesForAddress(mint)` (sampai 5 halaman) + transaksi
  jsonParsed; Robinhood = event kurva BUY/SELL (`eth_getLogs` sampai 24 chunk × 50k blok).
- **Tautan GMGN ditentukan dari RANTAI DOMPETNYA, bukan dari asal koin:** alamat
  `0x…` → `https://gmgn.ai/robinhood/address/<wallet>`, base58 →
  `https://gmgn.ai/sol/address/<wallet>` (contoh benar dari operator:
  `gmgn.ai/robinhood/address/0x3d31…0bb8`). Sebelumnya semua non-Solana diarahkan ke
  `/eth/address/` sehingga menunya salah rantai. Tautan hanya dibuka dari BROWSER
  operator — curl dari VPS dijawab 403 Cloudflare, itu bukan tanda URL salah.
- **Satuan WAJIB diseragamkan ke UI.** `d_tok` mentah (raw) dikali harga satuan membuat
  PnL fantastis: terukur **$128 juta untuk belanja $5**. Bagi dengan `10**decimals`
  (desimal dibaca dari `uiTokenAmount.decimals`), dan untuk Robinhood bagi `1e18`.
- **Dompet yang hanya MENJUAL tidak boleh diberi PnL.** Tanpa modal, seluruh hasil jual
  tampak laba (dan persen tak terhingga). Tandai `hanya_jual=True`, `pnl_usd=null`,
  urutkan di belakang — jangan mengarang angka.
- **Market cap saat beli** = (uang beli / token diterima) × supply UI. Supply dari
  `getTokenSupply` (bukan `supply_info` yang tidak ada); kalau kosong pakai 1e9 (pump.fun).
  Klaim hanya bila hasilnya masuk akal (100 ≤ mc ≤ 5e9) — selain itu `null`.
- **7 hari per dompet** (`cariapp/dompet7.py`): tanda tangan dompet (maks 500) → transaksi
  → pasangan beli/jual per mint → winrate & PnL persen. Satu dompet 5-12 detik, jadi
  hitung **pararel 5** untuk 20 dompet teratas; berurutan membuat panel menggantung
  beberapa menit. Untuk dompet EVM tampilkan **"EVM"** (riwayat 7 hari butuh indexer) —
  jangan tulis 0%.
- Kemasan harus bernama lain (`cariapp`): `sys.path.append("/root/solscan")` + paket
  bernama `app` membuat `from app import kumpul` menunjuk paket solscan
  (`ImportError: cannot import name 'kumpul'`). Sesudah rename, `patch` massal juga bisa
  merusak impor yang memang harus tetap `from app import …` — periksa satu per satu.
- Jejak galat thread: `analisa()` yang mati sebelum `STATE.update` membuat panel
  menampilkan "selesai" dengan 0 dompet. Pastikan impor modul di dalam `try`, dan
  `galat` selalu diisi dari `except`.

