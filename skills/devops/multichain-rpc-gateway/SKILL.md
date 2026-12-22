---
name: multichain-rpc-gateway
description: 'Use when building a private multi-chain RPC gateway.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, rpc, caching, evm, latency]
triggers:
  - rpc gateway
  - rpc sendiri
  - cache rpc
  - failover upstream rpc
dependencies:
  - python3
  - nginx
  - curl
metadata:
  hermes:
    category: devops
---

# RPC satu pintu — banyak rantai, cache, latensi kecil

Membangun layanan RPC sendiri: satu URL melayani banyak rantai (EVM + Solana) di atas
hulu publik gratis, dengan cache + single-flight + koneksi hulu tetap, lalu diukur.
Target yang diterima: cache hit < 1 ms, panggilan hulu ~30–40 ms (bukan 60–130 ms),
ratusan permintaan identik = satu panggilan hulu.

## When to use

- Proyek (bot, panel, scanner, agen) butuh endpoint RPC sendiri dan limit/latensi RPC publik mengganggu.
- Banyak proses memanggil method sama (`eth_getBalance`, `eth_call`) dan bisa berbagi cache.
- Perlu failover otomatis ke hulu lain saat hulu gratis down/rate-limit.
- Perlu bukti terukur (p50/p95, hit ratio) sebelum memberi akses ke layanan lain.

Bukan untuk: transaksi on-chain (signing/broadcast) — itu urusan wallet/klien, bukan gateway;
archive node penuh (butuh hulu berbayar); atau menggantikan indexer (subgraph) untuk query log historis.

## Langkah kerja

1. Recon hulu: `scripts/recon.py` memilih hulu tercepat per rantai; catat hasilnya di config
   (`references/hulu-berbayar.md` untuk peta host Tatum/QuickNode).
2. Bangun gateway: `scripts/server.py` — cache kunci `(chain, method, params)` + single-flight
   (satu panggilan hulu untuk N permintaan identik) + koneksi hulu persisten.
3. Tambahkan header `X-Hulu` di respons (thread-local yang di-set `panggil_hulu`) supaya urutan
   hulu bisa dibuktikan dari luar, bukan hanya dari log.
4. Urutan hulu: GRATIS dulu, BERBAYAR di ekor (`references/urutan-hulu-gratis-dulu-berbayar-di-ekor.md`).
5. Ukur dengan `scripts/bench.py`; simpan angka p50/p95 cache, hulu, burst.
6. Uji failover dengan instance kedua yang dikonfigurasi rusak sengaja
   (`RPC_HULU=<cfg> RPC_PORT=8590`), lalu baca `X-Hulu`.
7. Kalau perlu akses dari luar VPS: taruh di belakang nginx TLS + kunci query (lihat bawah).

```bash
# jalankan gateway + benchmark
RPC_PORT=8588 python3 scripts/server.py &
python3 scripts/bench.py --url http://127.0.0.1:8588 --n 300
# bukti failover: hulu #1-#2 dimatikan
RPC_HULU=<cfg> RPC_PORT=8590 python3 scripts/server.py &
curl -s -D- -o /dev/null -X POST http://127.0.0.1:8590 -d '{"jsonrpc":"2.0","id":1,"method":"eth_getBalance","params":["0x..","latest"]}' | grep -i x-hulu
```

Pintu publik (opsional), kunci 0600 di `/etc/nginx/rpc.key`:

```nginx
location ^~ /rpc/ {
  if ($arg_k != "<kunci>") { return 403; }
  proxy_pass http://127.0.0.1:8588/;
  proxy_http_version 1.1;
  proxy_set_header Connection "";
}
```

## Bukti failover (pola yang diharapkan)

```
2 hulu gratis mati → hulu #3     p50 94,7 ms   X-Hulu: base-rpc.publicnode.com
semua gratis mati → berbayar     p50 58,8 ms   X-Hulu: base-mainnet.gateway.tatum.io
produksi normal (gratis #1)      p50 36,3 ms   X-Hulu: base.drpc.org
```

Selisih 94,7 vs 36,3 ms = biaya dua koneksi ditolak (~28 ms masing-masing); itu harga failover wajar.

## Edge case

- **Cache POST**: kunci harus dari body JSON-RPC (method+params), bukan URL; `id` jangan
  dimasukkan ke kunci. Jangan cache `sendRawTransaction`, `eth_sendTransaction`, `eth_sign`.
- **`latest` basi**: hasil `latest` berubah tiap blok — TTL sangat pendek (mis. 1–2 dtk) atau
  bypass cache; untuk `eth_call` pada blok tertentu cache boleh lebih panjang.
- **Hulu 429/timeout**: rotasi ke hulu berikutnya, tandai hulu sakit dengan backoff; jangan
  retry tanpa batas di hulu yang sama.
- **Chain ID salah**: beberapa hulu publik melayani banyak chain; verifikasi `eth_chainId`
  saat startup dan tolak hulu yang tidak cocok.
- **Single-flight bocor**: permintaan dengan parameter beda tidak boleh berbagi future; kunci harus lengkap.
- **Latensi TLS publik**: terminasi TLS di nginx menambah ~1–3 ms; ukur dari luar juga, bukan hanya loopback.
- **Hulu gratis membatasi** pada ratusan ribu panggilan/jam: hulu berbayar tetap di ekor, bukan prioritas.

## Guardrail

- Tanpa kunci, jangan pernah membuka port RPC langsung ke internet — relay `sendRawTransaction`
  jadi RPC publik gratis untuk siapa pun.
- Jangan mengklaim "tanpa batas" untuk hulu publik; tulis batas yang terukur.
- Jangan cache method non-idempoten; bila ragu, bypass cache.
- Jangan simpan kunci di query log/commit; file kunci 0600, rotasi bila bocor.

## Kriteria selesai

- [ ] Benchmark menunjukkan cache hit < 1 ms dan hulu ~30–40 ms (atau angka nyata dilaporkan).
- [ ] 200 permintaan identik terbukti hanya satu panggilan hulu (cek log/hulu counter).
- [ ] Failover terbukti dengan `X-Hulu` saat hulu #1/#2 dimatikan.
- [ ] Endpoint publik (bila ada) menolak tanpa kunci dan lolos dengan kunci.
- [ ] Angka p50/p95 dicatat di laporan.

## Sumber

- https://github.com/erpc/erpc/
- https://github.com/ethereum-optimism/infra/blob/main/proxyd/README.md
- https://docs.erigon.tech/fundamentals/modules/rpc-daemon
- https://nginx.org/en/docs/http/ngx_http_proxy_module.html

Referensi lokal: `references/prosedur.md`, `references/pitfalls-mahal-kalau-dilewatkan.md`,
`references/hulu-berbayar.md`, `references/urutan-hulu-gratis-dulu-berbayar-di-ekor.md`.
