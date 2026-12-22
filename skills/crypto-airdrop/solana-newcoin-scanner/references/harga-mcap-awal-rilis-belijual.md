# Harga/mcap awal rilis (belijual)

## Harga/mcap awal rilis (belijual)

`_bahaya()` memberi skor terpisah dari sinyal; **BAHAYA >= 3 poin, HATI-HATI >= 2**.
Faktor tren (EMA/RSI/drawdown) TIDAK dihitung di sini — itu sudah jadi sinyal JUAL/CUT LOSS.

| Gejala | Poin |
|---|---|
| mcap >= $90K dalam <= 60 menit pertama rilis (lonjakan instan/bundler) | 1 |
| lonjakan $<10K -> >=$90K di candle pertama | 2 |
| satu candle jatuh >= 30% | 2 |
| satu candle jatuh >= 15% | 1 |
| likuiditas < 12% mcap | 2 |
| likuiditas < 22% mcap / < $10K | 1 |
| top-10 pegang >= 70% / >= 50% supply | 2 / 1 |
| harga beku setelah lonjakan (plateau) | 1 |
| harga liar (rentang >= 25%, net <= 10%) | 1 |
| gagal bertahan (<= -12% dari puncak 6 candle) | 1 |
| volume 1 jam < 3% mcap | 1 |

BAHAYA memaksa sinyal jadi `HINDARI (BAHAYA)`.

**Jebakan data penting:** Dexscreener mengembalikan `liquidity: null` untuk pool kurva pump.fun.
`liq or 0` membuat semua koin terlihat “likuiditas nol” (pernah menandai 368/384 koin BAHAYA).
Selalu bedakan **None (tidak diketahui, jangan dihitung)** vs **0 (benar-benar nol)**.

- **Harga posisi bisa "tidak terbaca" walau poolnya hidup**: `/latest/dex/tokens/<mint>` kadang TIDAK
  mengembalikan pair (terbukti: Y2oJGE7…, 3QyBpfxM…) → pct nyangkut 0% dan aturan jual mengambil
  keputusan dari data kosong. Cadangan wajib: `/latest/dex/pairs/solana/<pool>` (pool disimpan di
  kolom `curve`), lihat `harga.harga_pool_banyak()`.
- **Satu koin bisa punya 2 pool** (kurva pump.fun + pumpswap setelah migrasi) dengan `pairCreatedAt`
  berbeda; kalau memilih pool berdasar likuiditas, `priceChange.h24` berubah-ubah (+26,9% ↔ −12,1%).
  Ambil perubahan harga dari pool TERTUA, dan mcap/likuiditas dari pool terbesar.
- Koin **merah** (di bawah harga rilis) tidak boleh diberi sinyal `BELI SEKARANG` — paksa
  `TUNGGU (MERAH)`, walau EMA/RSI sedang naik.
- Panel admin: `/api/posisi` ringan + polling **0,5 detik** untuk harga/pct/pnl, indikator
  “harga live HH:MM:SS”. Jangan polling `/api/data` 0,5 dtk — itu menghitung statistik + RPC.

