# SKILL: ops-runbook

## 1. STRUKTUR DIREKTORI
agent/
  souls/hermes-btc.md
  skills/*.md
  config/params.yaml
  config/watchlist.json
  state/ledger.sqlite
  state/positions.json
  logs/{app,signal,order,risk}.log
  reports/{harian,mingguan}.md
  data/parquet/...
  backtest/results/...

## 2. LOOPS
| Loop | Interval | Tugas |
|---|---|---|
| ingest | streaming + 1m | tarik data, validasi, tulis Parquet |
| regime | 4 jam | klasifikasi rejim BTC + simbol |
| scan | 5 menit | skor kandidat, susun watchlist |
| signal | 1 menit | evaluasi setup, jalankan gate expectancy |
| exec | event | kirim order, pasang SL/TP, amend |
| reconcile | 60 detik | bandingkan state lokal vs bursa |
| risk | 30 detik | cek batas, circuit breaker, kill switch |
| report | harian/mingguan | metrik, expectancy, biaya, DD |
| backup | 6 jam | dump ledger + config terenkripsi |

## 3. STATE MACHINE GLOBAL
BOOT → SYNC → RUN_NORMAL → (PAUSE_LOSS|PAUSE_DATA|PAUSE_MANUAL) → RUN_CONSERVATIVE → SYNC
Setiap transisi dicatat dengan alasan yang bisa diaudit.

## 4. CONFIG (contoh params.yaml)
```yaml
risk:
  per_trade: 0.005
  total_open: 0.03
  max_positions: 3
  daily_loss_stop: 0.02
  weekly_loss_stop: 0.05
  dd_throttle: 0.10
  dd_stop: 0.15
fees:
  binance: {maker: 0.00018, taker: 0.00045}
  okx:     {maker: 0.00020, taker: 0.00050}
gates:
  min_sl_pct: 0.008
  min_rr: 2.0
  min_winrate_margin: 0.08
  max_f_cost_R: 0.35
  min_setup_score: 7
exec:
  entry_mode: maker_first
  sl_type: stop_market_mark
  partial: [0.4, 0.3, 0.3]
  be_at_R: 1.0
  trailing_atr_mult: 1.5
sessions:
  priority: [london, new_york]
  off_hours_size: 0.7
  weekend_size: 0.5
  news_blackout_min: 15
```

## 5. CRON
```json
{
  "agent": "hermes-btc",
  "soul": "souls/hermes-btc.md",
  "skills": ["expectancy-breakeven","risk-guardrails","regime-filter",
             "exch-binance-futures","exch-okx-futures","exec-order-toolkit",
             "edge-library","portfolio-correlation","data-ingest",
             "backtest-lab","ops-runbook","incident-response"],
  "cron": {
    "scan": "*/5 * * * *",
    "regime": "0 */4 * * *",
    "btc_report": "0 7,13,19 * * *",
    "weekly_review": "0 8 * * 1",
    "backup": "0 */6 * * *"
  },
  "mode": "live",
  "fallback": "SYNC lalu RUN_CONSERVATIVE bila data tidak lengkap",
  "kill_switch": "state/KILL file ada -> flatten + cancel all"
}
```

## 6. PROMPT PEMICU
- Harian: `/hermes price-action scan watchlist, jalankan gate expectancy, eksekusi maksimal 3 setup, lapor R dan f.`
- Reviu: `/hermes expectancy per strategi 7 hari, PF vs PF_min, biaya total, DD, rekomendasi size.`
- Insiden: `/hermes rekonsiliasi paksa, flatten bila drift, laporkan penyebab.`

## 7. LOG WAJIB
Setiap keputusan menulis: timestamp, simbol, skor setup, $d_{SL}$, $f$, $W_{BE}$,
$W_{real}$, RR, size, alasan lolos/tolak, order id, hasil, R tercapai.
Tanpa ini, tidak ada evaluasi — hanya cerita.

---
