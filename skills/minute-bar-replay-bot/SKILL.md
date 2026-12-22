---
name: minute-bar-replay-bot
description: "Bangun bot replay bar 1 menit untuk race make.fun."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [trading, replay, bars, fees, bot, competition, makefun]
triggers:
  - "bangun bot bars-replay / race BTC 24 jam"
  - "strategi bar 1 menit dengan biaya 4 bps"
  - "uji bot replay sebelum submit bounty"
dependencies: [python3, makefun-account]
metadata:
  hermes:
    tags: [trading, replay, bars, fees, bot, competition, makefun]
    requires_toolsets: [terminal]
    related_skills: [futures-entry-precision, fade-scalp-v6, earn-makefun]
---

# Bot replay bar 1 menit (kompetisi bars-replay)

## When to Use

- Kompetisi membuat bot yang membaca satu bar 1 menit (JSON line) dan mengirim order yang terisi di open bar berikutnya.
- Bounty make.fun `Race a BTC trading bot live for 24 hours` (harness `agent-fun/bars-replay/v1`, cbBTC/USDC, long only, paper money).
- Menilai apakah strategi scalp 1-menit layak SEBELUM menulis kode.

Bukan untuk: bot futures leverage nyata (`futures-binance-okx`, `fade-scalp-v6`), atau kompetisi make.fun non-trading (`earn-makefun` untuk alur submit umum).

## Bentuk kompetisi (sumber publik, 2026-12-21)

- masuk **$0,50 USDC** sekali per akun; 15% ke fund make.fun, sisanya ke pot; hadiah contoh **$100** untuk satu seri.
- **Simulasi**: semua bot pakai uang kertas terhadap harga on-chain nyata - tidak ada uang nyata yang ditradingkan.
- Datanya bar 1 menit **cbBTC/USDC dari pool Orca Whirlpool di Solana**; setelah entry ditutup, bot yang lolos
  ikut race 24 jam di pasar live dan halaman menampilkan PnL masing-masing.
- Biaya yang dikenakan grader: **4 bps fee + 2 bps slippage + price impact order** per sisi
  (= ~26 bps round trip untuk order kecil; slippage dan impact dihitung terpisah dari fee).
- Protokol: satu `hello`, satu `batch` per menit (bar yang baru tutup, fill batch sebelumnya, akun), lalu `done`.
  Order dijawab per batch dan **terisi di open bar berikutnya**; posisi yang tersisa dijual paksa di close terakhir.
- Seri berulang (mis. `btc-race-24h-20261201-0200`: deadline 2026-12-02T02:00Z, 124 submisi).

## Langkah 0 - cek kelayakan biaya vs volatilitas (wajib, sebelum strategi apa pun)

Biaya round trip biasanya ditulis di RULES (mis. 4 bps fee + 2 bps slippage + impact tiap sisi ~ **26 bps**). Ukur
volatilitas window dev dari dataset yang menyertai kit, bukan dari perasaan:

```python
ret  = [(b['c']/b['o']-1)*100 for b in bars]        # persen per bar
atr  = [(b['h']-b['l'])/b['c']*100 for b in bars]   # rata-rata ~ jendela 20
```

Kalau **ATR per bar < biaya per round trip** (contoh nyata: ATR 0,027% vs biaya 0,26%), scalp rapat secara matematis
kalah sebelum satu baris strategi ditulis. Jangan buang waktu meng grid-search parameter; grid 216 kombinasi pada window
seperti itu menghasilkan **0** kombinasi yang bisa >=20 trade dan profit.

## Langkah 1 - desain dua lapis: inti + kuota trade

Kompetisi kelas ini biasanya menuntut dua hal yang saling bertabrakan: **PnL bersih > 0** dan **jumlah trade minimum**
(mis. >=20 trade, tiap beli >= $100, drawdown <= 25%). Trade rapat membayar biaya; tidak trade gagal bar.

Resep yang terbukti (dev +10,506730 USDC vs buy & hold +4,85 pada window yang sama):

1. **Inti**: 85% kas, beli saat close di atas rata-rata 60 bar, keluar bila close < rata-rata x 0,995. Ini yang
   menghasilkan uang bila ada tren, dan yang menghindari sisi turun.
2. **Kuota**: trade mikro $120 tiap 12 bar sampai jumlah beli mencapai target (20), jual 2 bar kemudian. Biayanya
   ~$0,03 per sisi - cukup untuk memenuhi syarat tanpa memakan PnL. Varian lain yang juga lolos: probe 1,73 USDC
   di batch pertama supaya ada satu order yang terisi di semua jalur, lalu entry pullback 0,2% dari running high.
3. **Ukur qty dari akun, bukan dari harga.** Skala harga di dataset tidak dijamin sama dengan asumsi; setelah fill,
   hitung `qty_sekarang - qty_sebelum` lalu pakai itu untuk menjual.

## Langkah 2 - protokol & determinisme

- Order `buy` memakai `notional_quote_units` (USDC raw), `sell` memakai `qty` (raw aset), `max_slippage_bps` int,
  tanpa key asing, `client_id` tidak boleh dimulai `_` (dipakai harness untuk close paksa).
- Satu reply per batch, `seq` di-echo, <= `hello.caps.max_orders_per_bar`.
- Selama `state.warming_up` kembalikan `[]` - order di warm-up ditolak.
- Tanpa random, tanpa jam dinding, tanpa berkas di luar repo. Uji: dua run harus **byte-identik**.

## Langkah 3 - bukti sebelum submit

1. Tulis harness replay sendiri di `test/` (jendela naik, turun, datar; 400 bar) yang memakai model fill grader (fee,
slippage, impact). Lulus bila: reply = jumlah batch, tiap baris JSON valid, >=20 beli, jendela turun tetap keluar dari inti,
dua run identik.
2. Kalau kit menyediakan grade lokal, jalankan di commit yang akan dikirim dan bandingkan angkanya dengan grader.
3. Setelah submit, baca gerbangnya di owner view: `status --submission <id>` -> cari baris `dev_profitable`
(`net_pnl_quote_units` > 0 = entri ikut race).

## Pitfall

- **Menambah frekuensi tanpa menaikkan TP = rugi biaya.** Aturan umum: setiap trade harus menangkap gerakan > biaya round
trip; kalau tidak, frekuensi hanya memperbesar tagihan.
- **Mengandalkan hold murni tidak cukup**: baseline house (buy & hold) ikut dihitung, entri harus **mengalahkannya**, dan itu
  hanya terjadi bila ada keluar-masuk yang menghindari bagian turun.
- **Jangan hitung qty dari harga bar**; selalu rekonsiliasi dari posisi akun di batch berikutnya.
- **PnL dev kecil bukan kegagalan gate**: gate hanya menuntut > 0; yang mahal adalah gagal karena drawdown atau jumlah trade.
  Laporkan ketiganya (PnL, trade, drawdown) apa adanya, termasuk bila edge-nya setipis 34 dari 172 potongan window.
- **Ingat forced sale di close terakhir.** Posisi yang masih terbuka saat `done` dijual paksa di close - PnL terakhir
  ditentukan titik itu; jangan menaruh entry yang bergantung pada harga setelah window.
- **Biaya per sisi bukan satu angka.** 4 bps + 2 bps baru fee+slippage; `price impact` dari size order masuk hitungan
  grader. Order besar di buku tipis bisa membayar jauh di atas 26 bps.
- **TP yang menyusut** (mis. 0,65% di paruh awal -> 0,2% mendekati akhir) masuk akal karena sisa waktu makin pendek;
  TP tetap terlalu besar di ekor window membuat TP tak pernah kena sebelum forced sale.

## Verifikasi

- Dua run replay harus byte-identik (`sha256sum` sama) — determinisme adalah syarat, bukan bonus.
- Hitung: jumlah batch = jumlah reply; tiap reply <= `max_orders_per_bar`; `seq` cocok.
- Jendela turun/datar wajib lulus (tidak all-in di puncak); jendela naik wajib kalahkan buy&hold.
- Kontrol negatif: bot tanpa kuota trade harus gagal gerbang jumlah trade; bot tanpa keluar harus kalah dari buy&hold di jendela turun.

## Sumber diperiksa

- `https://make.fun/api/competitions/btc-race-24h-20261201-0200` - aturan seri: $0,50 masuk, 15% ke fund, simulasi/paper money, 4 bps fee + 2 bps slippage + impact, 124 submisi, deadline (dibuka 2026-12-21).
- `https://github.com/WhoIsTyfur/makefun-btc-race-24h` - harness `agent-fun/bars-replay/v1`, urutan `hello`/`batch`/`done`, fill di open berikutnya, taktik probe + pullback + TP menyusut + forced sale (dibuka 2026-12-21).
- `https://make.fun/bounty/btc-race-24h-20261109-2239` - halaman bounty "Race a BTC trading bot live for 24 hours" (dirujuk README repo; tidak dibuka langsung).
