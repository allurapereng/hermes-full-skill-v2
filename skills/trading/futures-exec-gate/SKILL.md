---
name: futures-exec-gate
description: "Gerbang ukuran, SL/TP, dan evaluasi futures."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, futures, binance, risk, position-sizing, sl-tp]
triggers: ["hitung qty dan SL futures", "pasang TP/SL algo order", "evaluasi strategi futures", "posisi tanpa SL setelah restart"]
dependencies: [python3, binance-futures-api, exchangeInfo-cache]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal]
---

# Futures Execution Gate

Dua gerbang yang menahan uang: **sebelum order** (ukuran, presisi, pelindung) dan **sesudah trade** (apakah strategi ini benar-benar untung setelah fee).

Detail endpoint Binance/OKX ada di `futures-binance-okx`; skill ini memutuskan "boleh entry" dan "strategi ini layak dilanjutkan".

## When to use

- Mau membuka posisi (paper atau uang asli) dan harus menentukan qty/SL/TP.
- Hasil beberapa hari memburuk dan harus diputuskan: perbaiki atau hentikan.
- Bot baru hidup / baru restart dan posisi lama mungkin tanpa pelindung.
- Order TP/SL ditolak (`-4120`, `-2021`) atau muncul SL ganda.

Bukan untuk: memilih arah/lokasi entry (`fade-scalp-v6`), menghitung presisi tick/lot (`futures-entry-precision`), atau membangun modul bot/panel (`futures-binance-okx`).

## 0. Tiga angka wajib sebelum order

1. **Risiko dalam dolar**: `risk$ = equity × risk%` (mis. $50 × 2% = $1).
2. **Jarak SL vs noise**: `SL_dist ≥ 1,5 × ATR` timeframe eksekusi. Di 20×, SL 0,2% = di dalam noise → hampir pasti kena.
3. **Fee round-trip** dalam dolar: `2 × fee_sisi × notional`. Taker Binance 0,05%/sisi → 0,10% notional; di notional $300 = $0,30 sekali putar.

Kalau salah satu tidak bisa dihitung, jangan entry.

## Langkah kerja — prosedur eksekusi (urut, jangan lompat)

1. **Filter exchange** (cache sekali): `tickSize`, `stepSize`, `minNotional`. `exchangeInfo` ±1 MB dan sering gagal di-parse lewat jalur lambat — simpan ke berkas, jangan minta tiap order.
2. **Ukuran**: `qty = risk$ / |entry − SL|`, lalu `qty` dibulatkan **ke bawah** ke `stepSize`; harga SL/TP dibulatkan ke `tickSize` (SL long ke bawah, TP long ke bawah; cermin untuk short).
3. **Cek margin & likuidasi**: `notional = qty × entry`, `margin = notional / leverage`, dan `|entry − SL| < 0,5 × |entry − liq|` (likuidasi ≈ `entry × (1 − 1/lev + mmr)` untuk long).
4. **Tolak** bila `qty × price < minNotional`, bila jarak SL > 3%, atau bila TP < 1 × ATR.
5. **Entry** MARKET, lalu **segera** pasang SL/TP lewat endpoint algo: `POST /fapi/v1/algoOrder` dengan `algoType=CONDITIONAL`, `type=STOP_MARKET|TAKE_PROFIT_MARKET`, `triggerPrice`, `workingType=MARK_PRICE`, `reduceOnly=true`, `priceProtect=TRUE`. Balasan sukses memuat **`algoId`**, bukan `orderId`.
6. **Verifikasi**: `GET /fapi/v1/algoOrder` (per `algoId`) atau `GET /fapi/v1/openAlgoOrders` → SL dan TP ada untuk simbol itu. Bila salah satu tidak terpasang setelah 1× ulang → tutup posisi (posisi telanjang > 1 detik = kegagalan).
7. **Setelah restart**: `GET /fapi/v2/positionRisk` + `openAlgoOrders`, rekonsiliasi sebelum trade baru. Batal algo lama sebelum pasang yang baru (`DELETE /fapi/v1/algoOrder`), kalau tidak menumpuk duplikat/yatim.

## 2. Fakta endpoint algo (per Des 2026)

Dokumen Binance USDⓈ-M futures, "New Algo Order (TRADE)":

- `POST /fapi/v1/algoOrder` menerima `type`: `STOP_MARKET`, `TAKE_PROFIT_MARKET`, `STOP`, `TAKE_PROFIT`, `TRAILING_STOP_MARKET` (plus `LIMIT`/`MARKET` di enum).
- **Bobot**: 1 pada rate limit order 10 detik (`X-MBX-ORDER-COUNT-10S`), 1 pada rate limit 1 menit (`X-MBX-ORDER-COUNT-1M`), **0 pada bobot IP** (`x-mbx-used-weight-1m`). Artinya algoritma SL/TP tidak menghabiskan kuota IP, tetapi tetap memakan kuota order.
- `GET /fapi/v1/algoOrder` (Query Algo Order) bobot IP **1**; balasan memuat `algoId`, `algoStatus`, `triggerPrice`, `actualOrderId`, `actualPrice`, `workingType` (default `CONTRACT_PRICE`), `priceProtect`, `reduceOnly`.
- Retensi query: order `CANCELED`/`EXPIRED` tanpa fill hilang setelah **3 hari**; semua order algo hilang setelah **90 hari**.
- `reduceOnly` **tidak boleh** dikirim di Hedge Mode dan tidak boleh bersama `closePosition=true`. Di Hedge Mode pakai `positionSide` yang benar.
- `priceMatch` hanya untuk `LIMIT`/`STOP`/`TAKE_PROFIT`, tidak boleh bersama `price`.

## 3. Sizing yang bertahan di 20×

- Leverage **hanya** menentukan margin, bukan risiko. Menaikkan leverage tanpa mengecilkan qty = mempercepat likuidasi.
- Untuk akun kecil, satu posisi = satu risiko. Bukti lapangan: margin $15 per entry → 68 trade, WR 100%, +$154; margin $30 → 64 trade, WR 29,7%, −$108.
- Cap kerugian per posisi (mis. −140% margin) dan tolak simbol dengan harga < 1e-6.
- Jangan menambah posisi pada simbol yang sama sebelum cooldown (mis. 2 jam + 5 simbol lain).

## 4. Disiplin evaluasi

Ukur per 30–50 trade, bukan per trade:

| Metrik | Rumus | Ambang sehat |
|---|---|---|
| Expectancy | `WR×avgWin − (1−WR)×avgLoss` | > 0 setelah fee |
| Win rate impas | `risk / (risk + reward)` dengan fee | WR aktual ≥ W_BE + 10 pp |
| Porsi fee | `totalFee / grossProfit` | < 25–30% |
| MAE | median jarak terburuk sebelum TP | ≤ 0,5 × jarak SL |
| MFE | median laba maksimum | ≥ 1,5 × jarak SL |

Bukti lapangan: 52 transaksi → gross **+$24,83**, fee **−$23,70**, net **+$1,10**. Fee memakan 95,4% laba kotor; akarnya TP1+BE yang membayar fee sampai 4× per posisi. Perbaikan: TP tunggal 1,9×ATR, SL 1,3×ATR (W_BE ~54% → WR 61% = EV positif).

Aturan henti: expectancy negatif setelah 50 trade berurutan pada satu setelan → matikan setelan, jangan "tambah filter" tanpa angka.

## 5. Mode gagal (gejala → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| `-4120 Order type not supported` | `STOP_MARKET` dikirim ke `/fapi/v1/order` | pakai `/fapi/v1/algoOrder` (`algoType=CONDITIONAL`) |
| `-2021 Order would immediately trigger` | TP terlalu dekat harga sekarang | geser TP bertahap (×1, ×1,5, ×2,5, ×4) atau tunggu |
| Dua SL/TP untuk satu posisi | algo lama tidak dibatalkan | `DELETE /fapi/v1/algoOrder` sebelum pasang baru |
| Posisi tanpa SL setelah restart | state bot tidak dimuat ulang | rekonsiliasi `positionRisk` + `openAlgoOrders` saat start |
| Bot diam total | `min_equity` > modal, atau breaker tanpa penanda | `min_equity` ≤ modal; breaker butuh `breaker_at_n` |
| Semua order gagal dari VPS | IP 451 (Binance memblokir region) | jalur keluar lain untuk request bertanda tangan; testnet tetap 200 |
| `exchangeInfo` gagal di-parse | 1 MB terpotong lewat jalur lambat | cache filter per simbol ke berkas |
| `reduceOnly` ditolak | Hedge Mode | pakai `positionSide`, bukan `reduceOnly` |

## 6. Perintah

```bash
python3 ~/.hermes/skills/trading/futures-exec-gate/scripts/exec_check.py --hitung --entry 100 --sl 98.7 --tp 102.6 \
  --equity 50 --risk-pct 2 --lev 20 --tick 0.01 --step 0.001 --fee 0.0005
python3 ~/.hermes/skills/trading/futures-exec-gate/scripts/exec_check.py --filtr --harga 100.037 --qty 0.0137 --tick 0.01 --step 0.001 --min-notional 5
python3 ~/.hermes/skills/trading/futures-exec-gate/scripts/exec_check.py --eval dagang.csv
curl -s -H "X-MBX-APIKEY: $K" "https://fapi.binance.com/fapi/v1/openAlgoOrders?symbol=BTCUSDT&timestamp=$TS&signature=$SIG"
```

## Contoh

Entry 100, SL 98,7 (1,3%), TP 102,6 (2,6%), equity $50, risk 2%, lev 20×:
`risk$ = $1`; `qty = 1 / 1,3 = 0,769` → dibulatkan ke step 0,001 → `0,769`; notional $76,9; margin $3,85;
fee round-trip = 0,10% × $76,9 = $0,08. Jarak SL 1,3% < 0,5 × jarak likuidasi (~5% di 20×) → lolos. Bila minNotional $5 → lolos (76,9 > 5).

## Edge case

- SL sangat dekat (< 0,5×ATR) → kena noise; tolak meski risiko dolar terlihat kecil.
- Simbol baru dengan `minNotional` tinggi → qty hasil risk$ bisa 0 setelah pembulatan; tolak, jangan naikkan risiko diam-diam.
- Order algo tidak muncul di `openOrders` biasa — hanya di `openAlgoOrders`/`algoOrder`.
- Retensi 90 hari: riwayat algo lama tidak bisa di-query untuk audit; simpan CSV sendiri.
- `priceProtect` false default di endpoint; set `TRUE` untuk STOP_MARKET.

## Guardrail

- Jangan pernah mengirim order tanpa SL terpasang dan terverifikasi.
- Jangan menambah ukuran untuk "menyelamatkan" posisi rugi.
- Uang nyata hanya setelah paper/fork setuju; testnet untuk uji endpoint.
- API key tidak dicetak; signing di lokal; IP whitelist bila tersedia.

## Kriteria selesai

- Tiga angka (risk$, SL vs ATR, fee) dihitung sebelum order; salah satu tidak bisa → tidak entry.
- `algoId` diterima dan SL+TP terlihat di `openAlgoOrders` sebelum posisi dianggap terlindungi.
- Evaluasi memakai ≥30 trade dan ambang di tabel; keputusan lanjut/henti ditulis dengan angka.

## Referensi

- `references/execution-and-eval.md` — contoh balasan algoOrder, tabel filter, format CSV evaluasi.
- `futures-binance-okx` — modul bot, gate order, panel.
- `futures-entry-precision` — kerugian akibat satu tick & bobot fee.
- `fade-scalp-v6` — aturan arah/lokasi entry yang mengikat untuk mesin kita.
