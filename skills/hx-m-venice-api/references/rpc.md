# JSON-RPC proxy (`/crypto/rpc/{network}`)

Satu kunci untuk 27 jaringan; tanpa kunci per chain. HTTP only, tanpa state.

## Network

`GET /api/v1/crypto/rpc/networks` (daftar hidup; slug tak dikenal `400`). Jangan hard-code allowlist; slug saat ini mencakup `ethereum-*`, `base-*`, `arbitrum-*`, `optimism-*`, `polygon-*`, `bsc-*`, `avalanche-*`, `linea-*`, `blast-*`, `zksync-*`, `robinhood-*`, `starknet-*`, `solana-*` (mainnet/testnet/devnet/amoy/fuji/holesky).

Keluarga metode ditegakkan: `evm` (semua kecuali Starknet/Solana), `starknet`, `solana`. Metode lintas keluarga → `400`. Allowlist berisi nama metode eksplisit — `debug_*`/`trace_*` yang tak terdaftar ditolak walau namespace-nya didukung.

## Tak didukung (selalu `400`)

- Filter stateful: `eth_newFilter`, `eth_newBlockFilter`, `eth_newPendingTransactionFilter`, `eth_getFilterChanges`, `eth_getFilterLogs`, `eth_uninstallFilter` → pakai `eth_getLogs`.
- WebSocket: `eth_subscribe`/`eth_unsubscribe`, Solana `*Subscribe`/`*Unsubscribe`.
- Wallet/miner: `eth_sign`, `eth_accounts`, `eth_getWork`, `eth_submitWork`, `eth_mining`, `eth_hashrate`.
- DAS `getAsset*`, alias `getConfirmed*`.

## Limit

100 request/menit per user (yang ditolak `400` dan replay ikut dihitung). Proses satu per satu per user; konkuren menunggu ~0,5 s lalu `429 "Another request for this user is in flight"`. Batch ≤100 = **satu** request (naikkan throughput lewat batch). Timeout upstream 30 s.

## Harga

Kredit = `base[chain] × tier`: base 20 (EVM/Starknet), 30 (zkSync/Solana); tier 1× standar, 2× trace/debug/txpool, 4× replay/`txpool_content`/`getLargestAccounts`/`getSupply`; $0.0000007 per kredit. Item ber-`error` JSON-RPC atau upstream 4xx ditagih flat 5 kredit; upstream 402/429/5xx dan penolakan Venice = 0. Log `X-Venice-RPC-Credits`/`X-Venice-RPC-Cost-USD` (lewati `Idempotent-Replayed: true`).

## Kirim transaksi aman

Selalu `Idempotency-Key` (`[A-Za-z0-9_-]{1,255}`) untuk `eth_sendRawTransaction`, `eth_sendUserOperation`, Solana `sendTransaction`. Respons penuh di-cache 24 jam per (user, key); replay tidak ditagih, kunci sama + body beda = `400`, pola salah diabaikan diam-diam.

```bash
curl -sS https://api.venice.ai/api/v1/crypto/rpc/base-mainnet -H "Authorization: Bearer $K" \
 -H "Idempotency-Key: send-$(date +%s)" -H 'Content-Type: application/json' \
 -d '{"jsonrpc":"2.0","method":"eth_getBalance","params":["0x…","latest"],"id":1}'
```

## Error

`400` slug/body/batch/metode/idempotensi · `401` kredensial · `402` saldo/limit/kurang $0.10 (berisi instruksi top-up) · `429` cap atau konkuren · `500` upstream gagal (retry dengan kunci idempotensi sama) · status upstream lain diteruskan tersanitasi.
