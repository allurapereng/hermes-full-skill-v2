# OPS UJI PAPER & EKSEKUSI — resep yang sudah terbukti

Pendamping `SKILL.md` §3d–§3e. Semua angka di sini dipakai bot uji `/root/TRADE/uji/` dan screener
`/root/TRADE/analisa bitcoin/panel/futures_scan.py`.

## 1. Bentuk state & metrik

`state.json` minimal:
```json
{"eq":500.0,"modal_awal":500.0,"peak":500.0,"open":[],"trades":[],
 "cfg":{"margin_per_trade":100.0,"leverage":20,"sl_pct_margin":0.25,"rr":2.0,"fee_taker":0.0005},
 "bias_btc":{},"kandidat":[],"last_cycle":null,"reset_at":null}
```

`metrics` (dihitung ulang tiap siklus; panel hanya membaca):
```
eq · upnl_open · equity_total = eq + upnl_open · pnl_total_all = equity_total − modal
pnl_total_all_pct · margin_open · notional_open · leverage · margin_per_trade
trades · wins · losses · winrate · profit_factor · avg_win · avg_loss · drawdown_pct · fee_total · per_koin{}
```
`per_koin` = `{SYMBOL: {n, pnl, win}}` diurutkan PnL menurun — operator menilai dari "untung di koin apa".

`histori.jsonl` append-only; tiap baris `{ts, event: OPEN|CLOSE, symbol, side, entry, exit?, sl, tp, margin,
notional, pnl_gross?, fee?, pnl_net?, r?, sebab?, skor?}`.

## 2. Filter semesta simbol

```python
BLOCK = top10_dinamis | {"USDT","USDC","DAI","FDUSD","TUSD","USDE","PYUSD"} | {"MSTR","SOXS","COIN","HOOD"}

def izin(base, bursa_syms):
    if base in BLOCK: return False
    return any(s in bursa_syms for s in (base+"USDT", "1000"+base+"USDT", "1000000"+base+"USDT"))
```
Bias BTC dibaca dari berkas analisa yang sama dengan panel (`trade_tf.json`), bukan dihitung ulang di engine —
dua perhitungan = dua angka berbeda di layar yang sama.

## 3. Reset bersih (permintaan "bersihkan history, reset PnL")

```bash
pm2 stop auto-uji
TS=$(date -u +%Y%m%d-%H%M%S); mkdir -p arsip
cp state.json arsip/state-$TS.json; cp histori.jsonl arsip/histori-$TS.jsonl
# tulis state segar: eq=modal, trades=[], open=[], reset_at=now
: > histori.jsonl
pm2 start auto-uji
```
Verifikasi: `metrics.trades == 0`, `eq == modal`, `open` berisi posisi yang dibuka SETELAH reset, dan
`histori.jsonl` hanya memuat baris `OPEN` baru. Kalau baris lama masih ada, JSONL belum terpotong.

## 4. Urutan uji order (sebelum uang nyata)

1. `GET /fapi/v1/time` → offset jam (wajib; tanpa ini `-1021`).
2. `GET /fapi/v1/exchangeInfo` → `tickSize`, `stepSize`, `minQty`, `minNotional`; **truncate** qty/price ke step,
   jangan round.
3. `POST /fapi/v1/order/test` entry LIMIT jauh dari harga (validasi tanpa menyentuh book).
4. `POST /fapi/v1/order/test` SL `STOP_MARKET` + `workingType=MARK_PRICE` + `priceProtect=true`.
5. Cek `GET /fapi/v2/positionRisk` dan `balance` — akun harus aktif (`-4109` = belum aktivasi dompet Futures).
6. Baru `POST /fapi/v1/order` dengan `--ya` eksplisit dan nominal mikro; SL dipasang di bursa **segera** setelah fill.

## 5. Laporan hasil uji ke operator

Wajib memuat: modal & parameter (margin, lev, SL, TP, fee) · equity realisasi · uPnL · equity total · PnL total
($ dan %) · jumlah trade · win rate · profit factor · drawdown · fee terpakai · posisi terbuka lengkap dengan
Lev/Margin/ROE · tabel histori (waktu, koin, arah, Lev, Margin, entry, exit, PnL net, R, sebab) · PnL per koin ·
dan satu baris **win rate minimum** (`W_BE`) yang membuat uji ini tidak rugi.
