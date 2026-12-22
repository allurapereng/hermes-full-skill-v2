## Prosedur

1. **Recon hulu dulu, jangan pilih dari ingatan.** Ukur 5 panggilan `eth_blockNumber` (dan `getSlot` untuk Solana)
   per kandidat, ambil median, urutkan. Tipikal dari VPS Eropa/US: `*.publicnode.com` 120–133 ms,
   `base.drpc.org` 63 ms, `mainnet.era.zksync.io` 75 ms, `api.avax.network` 87 ms. Simpan hasil ke `recon.json`
   — server membacanya sebagai urutan hulu (tercepat dulu).
2. **Server**: satu proses stdlib (`ThreadingHTTPServer`) dengan rute `POST /<rantai>` (+ `?chain=`),
   `GET /health|/chains|/stats`. Alias rantai dipetakan (`eth`→`ethereum`, `sol`→`solana`, `arb`→`arbitrum`, …).
3. **Koneksi hulu dipakai ulang per hulu** (`http.client.HTTPSConnection` disimpan di objek `Hulu` + `threading.Lock`).
   Ini yang menurunkan panggilan kedua dari ~120 ms ke ~30 ms; tanpa ini semua cache miss tetap mahal.
4. **Failover**: coba hulu berurutan, tandai hulu gagal selama 30 dtk, dan sertakan daftar galat di pesan akhir.
5. **Cache TTL per metode** (jangan satu TTL untuk semua):
   `eth_chainId`/`net_version` 86400 · `eth_blockNumber`/`getSlot`/`getLatestBlockhash` 0,8 ·
   `eth_getBalance`/`getTransactionCount`/`eth_call` 1,5 · `eth_getLogs`/`getBlockByHash` 2 ·
   `eth_getTransactionReceipt` 3 · `getAccountInfo` 2 · `getHealth` 0,5.
   **Tanpa cache**: `eth_sendRawTransaction`, `sendTransaction`, `sendRawTransaction` — transaksi tak boleh dibekukan.
6. **Single-flight**: satu `Event` per kunci cache; peminta lain menunggu hasil yang sama. 200 permintaan identik
   = 1 panggilan hulu (terukur 61 ms total, 200/200 sukses).
7. **Batch**: body berupa array JSON-RPC diproses per item dan dijawab array.
8. **Ukur, jangan mengklaim**: `bench.py` mengukur cache hit, cache miss, campuran, burst serentak, dan
   pembanding hulu langsung. Angka yang harus dicapai: cache hit p50 ≤ 1 ms; miss p50 ≤ 50 ms; 0 galat burst 200.

