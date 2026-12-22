# Momentum scanner pump.fun — jalur GRATIS + uji tembak kertas

Proyek terpisah `/root/momentum-scanner` (PM2 `momentum-rec`), NOL menyentuh bot sniper
yang sudah jalan. Tujuan: ganti patokan "layak beli" jadi **pembeli nyata di detik 0-3**.

## Jalur trade gratis (pengganti PumpPortal)

`subscribeTokenTrade` PumpPortal **berbayar** (API key wajib berisi ≥0.02 SOL). Yang dipakai:

```
logsSubscribe({mentions:[6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P]}, commitment=processed)
```

Satu koneksi membawa SEMUA create + trade (~10-340 pesan/detik). Discriminator anchor
dihitung di klien: `sha256('event:'+nama)[:8]`

| event | discriminator | isi |
|---|---|---|
| CreateEvent | `1b72a94ddeeb6376` | mint, symbol, uri, dev, bonding_curve |
| TradeEvent | `bddb7fd34ee661ee` | mint, isBuy, user, solAmount, virtualToken/SolReserves |

**mcap kurva = `vsol / vtok * 1e15`** (vtok 6 desimal). Launch pump.fun = **28,0 SOL persis**.

## Pitfall yang wajib diingat

1. **`Program log: Instruction: Create` itu AMBIGU** — program ATA (bikin token account) memakai
   teks yang sama, jadi mint USDC/WSOL ikut terekam. Deteksi create harus lihat TUMPUKAN INVOKE
   (lihat `ada_create_pump(logs, pump_program)`); uji 3 kasus: create pump=True, create ATA=False,
   beli biasa=False.
2. **Tx dari sungai `processed` belum masuk ledger** → `getTransaction` balas null → mint tak
   ketemu (gejala: `gagal` naik, `rpc` nol). Fix: coba ulang 5x + `commitment: confirmed`, dan
   simpan trade 60 detik di penyangga memori untuk **sulam** trade 0-3s saat jendela dibuka telat
   (hasil nyata: `sulam 32 trade`, dt pertama 0ms).
3. **~45% create pakai format event baru** yang belum terurai (`bde95db9…`, `67f4521f…`) → mint
   diambil dari `postTokenBalances` hasil getTransaction.
4. **Baris kembar per mint** harus didedupe; **koin ke-detect telat** (`mc_sol_awal > 34`) bukan
   koin baru — patokan launch tetap 28,0 (kalau tidak, koin mcap 200 dipakai sebagai "launch").
5. `float(cfg.get(x) or 2000)` MENELAN nilai 0 → pakai `2000 if x is None else x` kalau ingin 0 valid.

## Uji tembak kertas (sim) di dalam perekam

`lib/sim.py` — dievaluasi **tiap trade masuk (sub-detik)**, bukan per snapshot 1/2/3s:

- masuk: umur ≤3s, `mc ≤ launch*1.20`, ≥3 beli, ≥2 wallet unik, rasio ≥1.5; batal kalau >launch*1.50;
  lewat 3s = dilewat (jangan telat). Latency masuk tercatat (terbukti 0-1596ms).
- keluar: TP1 +50% jual separuh, TP2 +100% jual semua, jendela N detik jual semua
  (+ `tick()` menutup posisi walau tak ada trade lagi; tandai `nyangkut` kalau tak ada trade 15s).
- modal/slot: `sim_modal_usd // sim_per_tembak_usd` (mis. $200/$10 = 20 posisi bareng), target tembakan.
- state `data/sim-uji.json` + jurnal `data/sim-uji.jsonl` (baca ulang untuk rekap).
- notif DM via `lib/tg.py`; tema tampilan `lib/eye.py` (kepala/bagian/baris/anak/kaki/pita),
  tombol GMGN + FOMO: `gmgn.ai/solana/token/<CA>`, `fomo.family/tokens/solana/<CA>`.

Backfill: `tools/cari_aturan.py` (ambang dari rekaman), `tools/sim_uji.py` (replay uji tembak),
`tools/analisa_sinyal.py` (bedah sinyal).

## Temuan strategi (rekaman sendiri, 13 Okt 2026, 436 mint unik)

**Penentu utama = mcap saat masuk, bukan jumlah pembeli.**

| mcap masuk (SOL) | n | menang 60s | median |
|---|---|---|---|
| ≤32 (dekat launch) | 65 | 40,0% | 0,99x |
| 32-36 | 12 | 8,3% | 0,88x |
| 36-45 | 26 | 26,9% | 0,85x |
| 45-60 | 19 | 21,1% | 0,72x |
| ≥60 | 28 | 17,9% | 0,72x |

Ambang populer "≥6 beli / ≥4 wallet / 3:1 di 3 detik" **SALAH ARAH**: koin yang jatuh <0,7x
rata-rata punya beli LEBIH BANYAK (6,18) dan rasio lebih tinggi (3,19) daripada yang naik ≥1,5x —
artinya 6 pembeli dalam 3 detik = harga sudah 45-60 SOL = beli di puncak (Cheremsha 27B/27 unik →
0,54x; Wojack 34B/10S → 0,55x). Aturan yang bertahan: **masuk murah (≤ launch+20%) + permintaan
nyata (≥3 beli, ≥2 wallet, rasio ≥1,5)** dan tembak seketika.

Uji tembak kertas: menang hampir selalu dari **TP2 cepat** (contoh MUSK 1,80x dalam 3 detik);
winrate mentah 25-50% tapi P&L plus → **ukur dengan P&L, bukan winrate**. Fee 3% masuk + 4% keluar.
