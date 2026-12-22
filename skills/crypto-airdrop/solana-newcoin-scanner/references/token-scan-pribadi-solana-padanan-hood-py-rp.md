# Token scan pribadi Solana (padanan `hood.py`) + RPC pribadi

## Token scan pribadi Solana (padanan `hood.py`) + RPC pribadi

- RPC publik Solana membatasi **per-metode**: `getTokenSupply` lolos, lalu
  `getTokenLargestAccounts` 429, setelah itu SELURUH endpoint 403. Jadi audit Solana WAJIB
  lewat RPC pribadi `web/sol_proxy.py` (PM2 `sol-cache`, port 8547, `SOL_RPC_URL` menunjuk ke
  situ) — cache TTL panjang + single-flight + failover.
- Sumber angka: `app/sol_audit.py` = RugCheck `https://api.rugcheck.xyz/v1/tokens/<mint>/report`
  (gratis tanpa kunci: `creator`, `token.mintAuthority/freezeAuthority`, `topHolders[]`,
  `totalHolders`, `totalMarketLiquidity`, `token_extensions`, `risks[]`, `markets[]`) +
  `/report/summary` -> `lpLockedPct` (bahan LP Ratio).
- **Koin super baru: RugCheck menjawab `HTTP 400 {"error":"unable to generate report"}` dan
  `getTokenLargestAccounts` mengembalikan 0 akun.** Itu BUKAN kegagalan kode — mint-nya belum
  punya pemegang. Jangan menandai koin rusak; isi angka itu nanti (panel `susulan_solana()
  mengulang audit tiap putaran penyegar untuk koin yang masih bolong — perbaiki juga
  `bonding_pct < 100` supaya kurva yang naik ikut disegarkan).
- **Kurva bonding pump.fun**: ambang graduasi 85 SOL; tata letak akun kurva = 8 byte
  discriminator + 5×u64 little endian. HANYA akun ber-`marketType` `pump_fun` yang boleh
  dibaca begitu — `pump_fun_amm` (pump swap) tata letaknya BEDA dan pernah menghasilkan
  "17 miliar SOL". Koin yang sudah punya pool: bonding = 100%.
- **`asyncio.create_task` hanya untuk korutin.** `audit()`/`kurva()`/`creator_rekam()` adalah
  fungsi SINKRON -> pakai `asyncio.to_thread(...)`. Kesalahan ini muncul sebagai
  `TypeError: 'NoneType' object can't be awaited` pada `h = await t_hold` ketika jalur
  pemegang di-nonaktifkan.
- `store.simpan_koin_tenang(**d)` hanya menerima argumen BERNAMA. Mengirimnya sebagai dict
  (`simpan_koin_tenang(ubah)`) melempar TypeError yang tertelan `except: pass` -> pelengkapan
  angka audit diam-diam tidak pernah tersimpan.

