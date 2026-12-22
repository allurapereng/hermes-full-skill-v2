# Telinga LEBAR: scan SELURUH jaringan (Solana + Robinhood Chain)

Tujuan: cakup semua koin baru, bukan cuma satu launchpad. Filter/gerbang TIDAK diubah —
telinga cuma sumber koin, semua penyaringan dikerjakan gerbang yang sudah ada.

## Solana (terverifikasi live)

| Sumber | Cara | Hasil uji nyata |
|---|---|---|
| `wss://pumpportal.fun/api/data` | kirim `{"method":"subscribeNewToken"}` | 24 koin baru/menit, ada symbol/name/mint/uri/traderPublicKey/bondingCurveKey |
| DexScreener `token-profiles/latest/v1` + `token-boosts/latest/v1` | poll, saring `chainId=='solana'` | ~25 koin Solana per batch |
| logsSubscribe pump.fun | sudah ada (telinga pumpfun) | — |
| Raydium LaunchLab (`LanMV9sAd...`) | sudah ada via stonkfun | 307 tx/25s (hidup, tapi sudah tercakup) |

Gagal/tidak dipakai: Meteora DBC `dbcij3LWUUnEPpm61MAG29MxRWZFXk7zyDSGGXGKYpQ` (0 tx/25s),
Boop `boop8hVGqehUK2JwyHRLFGWkThAHVMmc2eCWiX4cV` (0 tx/25s), Raydium REST
`api-v3.raydium.io/pools/info/list` (HTTP 500 "query poolSortField type error"),
Meteora `dlmm-api.meteora.ag/pair/all_with_pagination` (404).

Catatan: `pumpswap` (`pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA`) = 24.154 tx/25s
(tempat koin pump.fun setelah migrasi) — koin-nya sudah ketangkep di sumber pumpportal,
jadi tidak perlu dengar sendiri.

## Robinhood Chain (chainId 4663)

**Kunci: RPC publik MENOLAK `eth_getLogs` (error `-32602 Archive requests require a
personal token`) untuk rentang >~60 blok.** Jangan andalkan log untuk daftar koin.
Jalur yang lolos: **enumerasi factory V2 pakai `eth_call` biasa**.

- V2 factory: `0x8bceaa40b9acdfaedf85adf4ff01f5ad6517937f` (dibaca dari router
  `0x07E9002B1549bE8E5A4f94AD0c9CA586Cf7078a6` method `factory()` = `0xc45a0155`)
- V3 factory: `0x1f7d7550b1b028f7571e69a784071f0205fd2efa` — **tidak ada enumerasi**
  (`allPairsLength()` revert) → V3-only token butuh sumber lain.
- `allPairsLength()` `0x574f2ba3` → 103.312 pasangan; `allPairs(uint256)` `0x1e3dd18b`
  → alamat pair; `token0` `0x0dfe1681`, `token1` `0xd21220a7`
- Koin baru = sisi yang BUKAN WETH (`0x0bd7d308f8e1639fab988df18a8011f41eacad73`)
- Data pasar dibaca on-chain: `getReserves()` `0x0902f1ac`, `decimals()` `0x313ce567`,
  `symbol()` `0x95d89b41` (decode ABI string manual), `totalSupply()` `0x18160ddd`
  → liq = reserve WETH x2 x harga WETH; mcap = supply x harga
- Harga WETH/USD: DexScreener `latest/dex/tokens/0x0bd7d308…` saring `chainId=='robinhood'`
  (2 entri terlihat) → kalau gagal, pakai `rh_weth_usd` di config (0 = koin ditolak, aman)
- Alamat token RH sering vanity (`...7777`) = buatan launchpad.

GeckoTerminal **tidak** punya jaringan robinhood (dari 100 jaringan, nol cocok).

## Pelajaran penting

1. **Jangan kirim 103.000 pasangan lama.** Saat pertama jalan, set penanda
   `last = allPairsLength() - rh_lebar_mulai_dari` (default 5). Simpan `last` + `seen`
   ke file, tahan restart, dan mundur kalau `allPairsLength()` turun (reorg).
2. **Pagar anti-koin-ganda wajib** di `_on_token`: satu `chain:mint` diproses SEKALI per
   15 menit. Tanpa ini koin pump.fun yang datang dari telinga pumpfun DAN pumpportal
   bisa dobel masuk antrean beli.
3. Koin dari factory V2 **tidak punya data X/sosial** (bukan peluncuran Pons) → gerbang
   yang sama bakal lebih sering menolaknya. Itu perilaku benar, bukan bug: kalau mau
   lebih banyak lolos, harus tambah sumber metadata sosial, bukan melonggarkan gerbang.
4. Cek hidup telinga: baris `[ear:lebar]` / `[ear:rh-v2]` di log + hitung
   `[MASUK] …<sumber>]` = bukti koin benar-benar masuk gerbang (bukan cuma terdeteksi).
