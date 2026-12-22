# Sumber harga token Solana saat API publik memblokir VPS

Diuji 11 Des 2026 dari VPS Oracle (IP datacenter) — hasil per sumber, apa adanya:

| sumber | hasil | catatan |
|---|---|---|
| `api.dexscreener.com/latest/dex/tokens/<mint>` | **429** `error code: 1015` | blokir per-IP, bukan salah kode |
| `api.jup.ag/price/v3` | 429 | |
| `lite-api.jup.ag/price/v2` | 404 | API v2 dimatikan |
| `gmgn.ai/defi/quotation/...` | 403 | Cloudflare |
| `frontend-api.pump.fun/coins/<mint>` | 530 / v2 403 | |
| **`api-v3.raydium.io/pools/info/mint?mint1=<mint>&poolType=all&poolSortField=default&sortType=desc&pageSize=5`** | **200** | harga + tvl + volume24h |
| **RPC Solana** (Tatum `x-api-key` / `api.mainnet-beta`) | **200** | getTokenSupply, getMultipleAccounts |
| **OKX** `market/ticker?instId=SOL-USDT` | **200** | dipakai mengubah SOL→USD |

## Jalur harga yang dipakai (urut)

1. Dexscreener bila tidak 429 (paling murah untuk pool umum).
2. **Raydium v3** — baca `data.data[]`, pilih pool terbesar yang memuat WSOL:
   `11111111111111111111111111111111`.
   - bila mintA=WSOL → harga_usd = sol_usd / price
   - bila mintB=WSOL → harga_usd = sol_usd * price
   - `tvl` = likuiditas USD; `day.volume` = volume 24 jam
3. **Bonding curve pump.fun on-chain** (untuk koin yang belum punya pool AMM):
   - PDA: `find_program_address([b"bonding-curve", mint], 6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P)`
     → butuh `pip install solders` (tanpa itu, hitung manual: sha256(seed+bump+program+"ProgramDerivedAddress")).
   - `getMultipleAccounts` (encoding base64, maks 50 alamat/panggilan), offset 8 byte discriminator:
     virtualTokenReserves u64 · virtualSolReserves u64 · realTokenReserves u64 · realSolReserves u64 · tokenTotalSupply u64 · complete u8
   - **SATUAN (pernah salah → mcap 850× terlalu besar):**
     `harga_sol = (virtualSolReserves/1e9) / (virtualTokenReserves/1e6)`
     `mcap = harga_sol * (tokenTotalSupply/1e6) * sol_usd`
     `likuiditas ≈ (realSolReserves/1e9) * sol_usd`
   - pemeriksaan: mcap awal kurva pump.fun harus sekitar $1.500–1.700 (30 SOL × supply 1e9).

## Aturan kejujuran data (jangan dihapus)

- Panel HARUS menerbitkan berapa harga yang benar-benar baru vs memakai nilai terakhir
  (`mcap_segar: {diminta, segar, basi, raydium, pump_onchain, lama_ms}`).
- Bila semua sumber gagal, tulis `segar 0 · basi N` apa adanya — jangan tampilkan snapshot seolah live.
- Koin yang murah/baru: mcap dari kurva on-chain lebih dipercaya daripada pair AMM tipis
  (pool $18 bisa menyepong harga 4×).

## Skrip siap pakai

`/root/analisa/sumber_harga.py` — `python3 sumber_harga.py uji <mint>...` mencetak hasil
per jalur (raydium & pump_curve) beserta mcap/liq. Dipakai server /analisa sebagai lapis
cadangan setelah Dexscreener (maks 60 mint/siklus).
