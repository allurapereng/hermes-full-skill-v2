# Provider saldo, batas, dan resep uji

## Provider (urut fallback) + batas paralel

| Chain | Utama | Cadangan | Cap |
|---|---|---|---|
| BTC | `blockchain.info/multiaddr?active=a\|b\|…` (≤100) | Esplora `mempool.space/api/address/<a>` | 4 / 6 |
| LTC | Esplora `litecoinspace.org/api/address/<a>` | `api.blockchair.com` | 5 / 2 |
| ETH | JSON-RPC batch `eth_getBalance` + `eth_getTransactionCount` di `ethereum.publicnode.com` | `1rpc.io/eth`, `eth.drpc.org` | 8 / 5 / 5 |
| SOL | `getMultipleAccounts` (≤100) `solana-rpc.publicnode.com` | Tatum (header `x-api-key`), `api.mainnet-beta` | 6 / 5 / 4 |
| TRON | `api.trongrid.io/v1/accounts/<a>` (opsional `TRON-PRO-API-KEY`) | — | 4 |

Saldo dibaca dalam satuan terkecil. `blockchain.info` memberi `final_balance` + `n_tx`; Esplora memberi
`funded_txo_sum - spent_txo_sum` + `tx_count`; ETH `int(result,16)` + nonce; SOL `lamports`/akun null; TRON `balance`.

## Klasifikasi & retry

- `funded` saldo>0 · `used_empty` nonce/tx>0 · `dead` nol semua · `unknown` eksepsi/429/5xx/timeout.
- `unknown` → `attempts+1`, `next_try = now + backoff(2^(n-1)) × jitter(0,6–1,4)`, batas 60 s, parkir pada 6.
- Konfirmasi `funded` WAJIB provider lain (BTC → mempool, ETH → 1rpc/drpc, SOL → tatum/mainnet). Tandai hasil
  `ok:<provider>` supaya bukti konfirmasi terlihat di DB.
- RPC publik menolak tanpa `User-Agent` (403) — selalu kirim UA. `eth_getLogs` tidak dipakai di sini.

## Resep uji

**Uji 429** (tanpa menyentuh jaringan): ganti `klien` dengan stub yang selalu 429 → pastikan state `unknown`,
`attempts=1`, `next_try>now`; ulangi 6× → tetap `unknown` (parkir, tidak hilang); kontrol negatif dengan provider
nyata → `dead/used_empty/funded`.

**Uji resume**: job `max_index=400`, `batch_size=25`; tunggu cursor ≥50; `SIGKILL` ke worker (cari PID lewat
`/proc/*/cmdline` yang `argv[1]`-nya `app.worker`, jangan `pkill -f`); setelah pulih periksa: cursor naik, baris = unik,
min..max rapat, nol duplikat.

**Uji funded nyata**: privkey hex dompet yang memang bersaldo (mis. dompet kerja sendiri) → baris `funded` muncul
dengan provider konfirmasi berbeda; jangan andalkan mnemonic vektor (alamatnya kosong sehingga hanya `used_empty`).

## Batas jujur

Derivasi puluhan ribu/detik; pengecekan 10–40 alamat/detik di provider gratis. Untuk >200/dtk perlu kunci berbayar
(Alchemy/Nownodes) dan naikkan cap. Sebut angka ini ke operator, jangan menjanjikan waktu dari harapan.
