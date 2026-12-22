# SKILL: exec-order-toolkit
Tujuan: eksekusi termurah, paling sedikit slippage, bebas duplikasi.

## 1. HIERARKI ROUTING (dari termurah)
1. Entry limit post-only di harga dalam 0,05% order book → biaya maker saja
2. Entry limit GTC biasa → biaya maker, risiko tidak terisi
3. Entry optimal_limit_ioc / IOC di best bid/ask → campuran
4. Entry market → taker + slippage (cadangan untuk breakout)
5. Exit TP pakai limit post-only
6. Exit SL pakai market/stop_market (jangan kompromi kecepatan)
Aturan: biaya taker hanya "wajar" untuk SL dan breakout momentum.

## 2. IDEMPOTENSI & ANTI-DOBEL ORDER
- `newClientOrderId` (Binance) / `clOrdId` (OKX) deterministik:
  `hermes-{strategi}-{symbol}-{tf}-{ts}-{seq}`
- Sebelum kirim: cek openOrders untuk id yang sama.
- Setelah kirim timeout: JANGAN retry buta — query by clientOrderId dulu.
- Simpan setiap order di ledger lokal dengan status: PENDING_SEND → SENT → ACK → FILLED/CANCELLED/REJECTED.
- Hanya satu writer ke ledger (single-threaded event loop).

## 3. STATE MACHINE POSISI
FLAT → PENDING_ENTRY → ENTERED (SL & TP terpasang) → PARTIAL (SL ke BE setelah 1R)
→ TRAILING → CLOSED
Aturan absolut: **tidak boleh ada state ENTERED tanpa SL aktif di bursa.**
Verifikasi ulang SL 5 detik setelah entry; bila gagal → tutup posisi dengan market.

## 4. PENANGANAN SL/TP
- SL: STOP_MARKET + mark price + priceProtect (Binance) / trigger mark (OKX).
- TP: split 3 tahap: 40% di 1R (lalu SL ke break-even), 30% di 2R, 30% trailing ATR.
- Setelah SL ke BE: pastikan biaya masuk sudah tertutup. Break-even sejati:
  $$P_{BE} = P_{entry} \pm \frac{\text{fee}_{in}+\text{fee}_{out}+\text{slippage}}{\text{qty}}$$
  Jangan sebut "BE" sebelum harga ini terlampaui.
- Trailing: `TRAILING_STOP_MARKET` callbackRate atau `move_order_stop` OKX,
  berbasis ATR: callback ≈ 1,2–2,0 × ATR(TF eksekusi).

## 5. EKSEKUSI BESAR (≥ 3 × kedalaman best level)
- TWAP/iceberg untuk entry/exit pelan.
- Split ladder: 3–5 order di rentang 0,2–0,5 ATR.
- Wajib: hitung slippage ekspektasi, masukkan ke mesin expectancy sebelum eksekusi.

## 6. HYGIENE
- Truncate presisi lewat helper, jangan round.
- Hormati `minNotional` (Binance) dan `minSz` (OKX) — order kecil ditolak.
- Batasi jumlah amend: `amend` lebih baik dari cancel+new (hemat rate limit).
- Setelah setiap fill: sinkronkan posisi, margin, dan SL.
- Matikan bot → cancel semua order → set countdownCancelAll.
