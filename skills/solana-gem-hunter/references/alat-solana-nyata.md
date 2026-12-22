# Alat Solana — keadaan NYATA di VPS ini (diukur 2026-12-14)

Skill ini sering dipanggil untuk uang nyata, jadi jangan pernah menyuruh sesi berikutnya memakai tool yang tidak ada. Semua di bawah hasil uji langsung.

## Hidup (200) — bisa dipakai sekarang

```bash
M=<MINT>
# 1) Harga + likuiditas + umur pair (Dexscreener; kadang 429 dari IP ini)
curl -s "https://api.dexscreener.com/latest/dex/tokens/$M"        # -> pairs[].priceUsd, liquidity.usd, pairCreatedAt

# 2) Simulasi RUTE JUAL (honeypot fungsional) — Jupiter
curl -s "https://lite-api.jup.ag/swap/v1/quote?inputMint=$M&outputMint=So11111111111111111111111111111111111111112&amount=1000000&slippageBps=500"
# -> outAmount > 0 = ada rute jual. Harga 0/error = honeypot/rugged.

# 3) Risalah keamanan pihak ketiga — RugCheck
curl -s "https://api.rugcheck.xyz/v1/tokens/$M/report/summary"
# -> tokenProgram, tokenType, risks[] (level: warn|danger), score

# 4) RPC Solana (mint/freeze authority, supply, holder, riwayat) — Tatum, WAJIB header
K=$(cat /root/.secrets/tatum.key)
curl -s -H "x-api-key: $K" -H 'content-type: application/json' \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"getAccountInfo\",\"params\":[\"$M\",{\"encoding\":\"jsonParsed\"}]}" \
  https://solana-mainnet.gateway.tatum.io
# -> data.value.data.parsed.info: mintAuthority, freezeAuthority, supply, decimals (+ extensions Token-2022)
# getTokenLargestAccounts -> konsentrasi top1/top10; getSignaturesForAddress -> aktivitas
# CADANGAN kalau Tatum lambat: api.mainnet-beta.solana.com · solana-rpc.publicnode.com (QuickNode di /root/solscan/.env: QN_SOL_URL)
# JANGAN pakai method getAsset di Tatum — dijawab `Method not found: getAsset`.
```

## Sudah jadi di mesin ini (pakai, jangan bikin ulang)

| Alat | Lokasi | Fungsi |
|---|---|---|
| Gate 7 butir keras | `/root/belijual/gate.py` (28.479 B) | likuiditas/volume/top10/umur/skor + status lolos\|pantau\|ditolak; `python3 gate.py --uji` = 38 kasus |
| Deep scan on-chain | `/root/belijual/tatum_deep.py` + `deep_hasil.json` (5,3 MB) | authority, ekstensi Token-2022, konsentrasi (top10 tanpa akun pool), aktivitas |
| Harga + kurva pump.fun | `/root/analisa/sumber_harga.py` (11.407 B) | Raydium v3, bonding curve via getMultipleAccounts, fallback berlapis |
| Panel koin live | `http://127.0.0.1:8112` (`/analisa`) | 300 koin + mutu + status |
| Panel gerbang beli | `http://127.0.0.1:8113` (`/belijual`) | lolos/pantau/ditolak + deep scan |
| Wallet dari CA | `http://127.0.0.1:8102/wallet/api/ca?mint=<mint>` | 100 wallet + PnL + winrate (GMGN lewat Camoufox) |
| Panel utama | `http://127.0.0.1:8080` | 200 |

## Gagal / perlu akal

| Sumber | Keadaan | Jalan keluar |
|---|---|---|
| `api.binance.com`, `fapi.binance.com` | **451** restricted dari IP ini | pakai OKX / CoinGecko / Coinbase |
| GMGN (`gmgn.ai`) via curl | **403** (Cloudflare) | wajib Camoufox in-page fetch, satu worker thread, jeda 1,5 dtk |
| pump.fun langsung | 530 / 403 | baca bonding curve lewat RPC (getMultipleAccounts, encoding base64) |
| `api.geckoterminal.com` | 429 | pakai Dexscreener/Raydium |
| `solana.drpc.org` | 400 | pakai publicnode / mainnet-beta / Tatum |

## Unit yang sering salah (dari insiden nyata)

- Bonding curve pump.fun: `virtualSolReserves` = **LAMPORTS** (÷1e9), `virtualTokenReserves` = **RAW** (÷1e6). Salah bagi → rasio meleset ratusan kali.
- Konsentrasi holder WAJIB membuang akun milik pool (pumpfun/raydium/meteora/orca) — kalau tidak, top10 selalu ~99% dan semua koin tampak bahaya.
- Panel hilir membaca kunci `rincian`, bukan `koin` — kalau kosong, cek dulu skema JSON-nya sebelum menyalahkan RPC.

## Larangan

- Jangan memakai kredensial temuan untuk aksi di pihak ketiga.
- Jangan menyapu rentang CIDR milik pihak lain.
- Jangan `pkill -f` di VPS bersama; matikan lewat PID.
