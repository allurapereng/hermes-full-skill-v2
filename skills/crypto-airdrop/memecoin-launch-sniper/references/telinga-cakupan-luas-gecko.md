# Telinga cakupan luas (GeckoTerminal new_pools) — Solana + Robinhood

## Masalah yang dijawab
Tiap telinga cuma lihat SATU perilis per jaringan. Celah cakupan yang nyata:

| Jaringan | Telinga lama | Yang LOLOS |
|---|---|---|
| Solana | pumpfun(WS), pumpportal, stonkfun, dexscreen | Raydium standard, Meteora, Orca, moonshot, bags, boop |
| Robinhood | pons (Pons V2), rh-v2 (factory V2) | Uniswap V3/V4 — mis. pools.trade lewat LiquidityLauncher 0x00004c4c... |

DexScreener di lebar.py CUMA token yang bayar profil/boost — bukan semua peluncuran.

## Solusi: sniper/ears/gecko.py
Sumber gratis tanpa kunci, DEX-agnostic:

    GET https://api.geckoterminal.com/api/v2/networks/{jaringan}/new_pools?page=N

Jaringan yang didukung & terverifikasi: `solana` DAN `robinhood`
(keduanya balas 20 pool terbaru; pool_created_at beberapa detik lalu).

### Bentuk balasan (field yang dipakai)
- `attributes.name` -> "PUMPCARD / SOL" (simbol = bagian kiri)
- `attributes.address` -> alamat pool
- `attributes.reserve_in_usd`, `attributes.market_cap_usd` (mcap sering null)
- `attributes.pool_created_at`
- `relationships.base_token.data.id` -> "solana_<mint>" / "robinhood_0x..."
  (mint = potong prefix setelah `_`)

## Batas laju (PENTING)
Free tier GeckoTerminal ~30 permintaan/menit TAPI burst kecil sudah kena 429
(10 permintaan dalam 3 detik = 429). Setelan yang terbukti aman:

- `gecko_halaman: 2` per jaringan, `gecko_poll_sec: 60`
- jeda **2.5 detik** antar halaman (2 jaringan x 2 hal = 4 permintaan/menit)
- saat 429: backoff x2 (60s -> 180s -> 300s) lalu lanjut

Hasil live: siklus "3 koin baru · 0 kena-429" setelah tuning.

## Bukti kerja per telinga (hitung dari log)
    grep "\[MASUK\]" logs/out.log | grep -oE "\[(solana|robinhood)/[a-z0-9_-]+\]" | sort | uniq -c | sort -rn

Contoh nyata: pumpportal 10541, stonkfun 303, gecko 256, rh-v2 105,
gecko(RH) 80, dexscreen 65, pons 18.

## Catatan desain
- Telinga ini CUMA menemukan koin; seluruh penyaringan tetap di gerbang yang
  ada (skor, umur X/domain, pemegang, anti-rug, mcap, liq). Filter/notif tidak
  disentuh.
- Dedup sendiri: `data/gecko-seen.json` (jejak 24 jam, cap 80k -> simpan 40k).
- Ronde pertama = backfill besar (97 koin sekali), berikutnya cuma yang baru.

## Heartbeat (biar "hidup" bisa dibuktikan dari log)
- `[ear:pumpfun] ♥ ...` tiap 10 menit (msgs/creates/emitted/errors/connect)
- `[lebar:pumpportal] ♥ ...` tiap 10 menit
- `[ear:gecko] ♥ n koin baru · n skip · n galat · n kena-429`
- stonkfun/pons sudah punya heartbeat sendiri
