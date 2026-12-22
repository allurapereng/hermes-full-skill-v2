# 3h. GUARD MASUK + LANTAI TP — **guard bergantung pada MODE entry**

## 3h. GUARD MASUK + LANTAI TP — **guard bergantung pada MODE entry**
Jangan mencampur dua mode: aturannya berlawanan arah dan pernah membuat bot berhenti entry sama sekali.

| Mode | Pemicu | Guard yang benar |
|---|---|---|
| **FADE** (default operator sekarang) | SHORT saat rally, LONG saat dump | RSI/Stoch **15M tinggi** = pemicu short; guard 4H hanya menolak ekstrem (RSI < 18 / > 82). VWAP24 = informasi, bukan syarat. Skor koin ≥ 30 |
| KONFIRMASI (chasing, lama) | tunggu pembalikan (cross dari puncak) | tolak SHORT bila RSI < 35 / Stoch < 25; LONG bila RSI > 65 / Stoch > 75; wajib searah VWAP24; skor ≥ 45 |

Memakai guard mode KONFIRMASI pada entry FADE = bot menolak setiap rally yang justru sinyalnya (0 kandidat terus-menerus);
memakai pemicu FADE tanpa guard ekstrem = short di dasar/long di puncak absolut. Pilih satu mode, tulis di header panel.

Lantai TP (operator: TP cepat tidak boleh di bawah 5% **margin**): `rr_eff = max(rr, tp_min_margin_pct / sl_pct_margin)`
→ 5%/25% = 0,2R. Tampilkan TP dalam **% margin + $ net**, bukan hanya % harga. Tabel bukti + resep: 
`references/scalp-dan-indikator-timing.md` §7.

> Dipindah ke `references/3i-rumus-entry-timeframe-pendek-15m-1h-fade-buka.md` — detail topik ini tidak lagi memakan konteks tiap muat.

> Dipindah ke `references/3j-order-live-sltp-wajib-lewat-algo-order-api.md` — detail topik ini tidak lagi memakan konteks tiap muat.

> Dipindah ke `references/4-panel.md` — detail topik ini tidak lagi memakan konteks tiap muat.

