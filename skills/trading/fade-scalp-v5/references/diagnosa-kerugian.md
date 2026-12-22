# Diagnosa kerugian & verifikasi loop belajar

Resep untuk menjawab "kenapa rugi terus" tanpa menebak. Semua perintah dijalankan dari `/root/TRADE/uji`.

## 1. Agregasi per sebab, durasi, jam

```python
import json, statistics
from datetime import datetime
d = json.load(open('state.json')); T = d['trades']
F = "%Y-%m-%dT%H:%M:%SZ"
dur = lambda x: (datetime.strptime(x['tutup'], F) - datetime.strptime(x['buka'], F)).total_seconds()/60

def agg(rows):
    n = len(rows); w = [x for x in rows if x['pnl_net'] > 0]
    return n, (len(w)/n*100 if n else 0), sum(x['pnl_net'] for x in rows)

for key in {x['sebab'].split(' (')[0] for x in T}:
    print(key, agg([x for x in T if x['sebab'].startswith(key)]))
for lo, hi in ((0,3),(3,6),(6,10),(10,15),(15,25),(25,60)):
    print(f"{lo}-{hi}m", agg([x for x in T if lo <= dur(x) < hi]))
```

Yang dicari: satu `sebab` menyerap hampir semua minus (SL/time-stop), dan pita durasi dengan WR jatuh (mis. >15 menit).

## 2. Expectancy & WR per posisi

```python
w = [x for x in T if x['pnl_net'] > 0]; l = [x for x in T if x['pnl_net'] <= 0]
aw, al = sum(x['pnl_net'] for x in w)/len(w), -sum(x['pnl_net'] for x in l)/len(l)
wr = len(w)/len(T); print("E per trade", wr*aw - (1-wr)*al)

pos = {}
for x in T: pos[(x['symbol'], x['buka'])] = pos.get((x['symbol'], x['buka']), 0) + x['pnl_net']
print("WR posisi", sum(1 for v in pos.values() if v > 0)/len(pos)*100)
```

## 3. Verifikasi loop belajar masih hidup

```python
il = json.load(open('ilmu.json'))
print(il['trades_dianalisis'], len(json.load(open('state.json'))['trades']), list(il['adaptasi']['blocklist']))
```

Kalau angka pertama jauh lebih kecil, hook belajar gagal senyap. Cek bucket yang hilang:

```python
for k in ("per_koin","per_arah","per_skor","per_rsi","per_atr","per_jam","per_sebab",
          "per_move","per_rsi15","per_stoch15","per_bias"):
    print(k, k in il['stats'])
```

## 4. Backfill (mempertahankan pelajaran)

```python
import importlib.util as u
p = 'ilmu.json'; d = json.load(open(p)); pel = d.get('pelajaran', [])
d.update({"versi": 1, "trades_dianalisis": 0, "pelajaran": pel,
          "stats": {k: {} for k in ("per_koin","per_arah","per_skor","per_rsi","per_atr",
                                     "per_jam","per_sebab","per_move","per_rsi15","per_stoch15","per_bias")}})
d['adaptasi'].update({"min_skor": 30, "blocklist": {}, "arah_block": [], "margin_factor": 1.0})
json.dump(d, open(p, 'w'), indent=1)
sp = u.spec_from_file_location("b", "belajar.py"); m = u.module_from_spec(sp); sp.loader.exec_module(m)
for t in json.load(open('state.json'))['trades']:
    m.catat_trade(t)
```

Wajib backup `ilmu.json` dan `belajar.py` dulu. Setelah backfill, cek `trades_dianalisis`, `versi`, dan `blocklist` terisi.

## 5. Bot kosong / tidak membuka posisi

Periksa berurutan, jangan menebak:

```python
import json, time
s = json.load(open('state.json'))
print('paused', time.time() < s.get('pause_until', 0), 'breaker_at_n', s.get('breaker_at_n'))
print('kandidat', [(k['sym'], k['side'], k['skor']) for k in (s.get('kandidat') or [])][:6])
print('comp15', json.load(open('/root/TRADE/web/trade_tf.json'))['timeframes']['15M']['composite'])
```

- `paused True` berulang tiap siklus → breaker tanpa penanda jumlah trade (sudah diperbaiki; kalau muncul lagi, cek `breaker_at_n`).
- `kandidat []` + `comp15` positif → gerbang FADE benar: short dilarang, long butuh pullback. Jelaskan ke operator dengan angka.
- `kandidat` ada tapi tidak entry → cek `max_open`, `max_per_arah`, cooldown simbol, dan blocklist.

### 5b. Hitung alasan gugur per gerbang (wajib sebelum menyalahkan pasar)

```python
from collections import Counter
c = Counter()
for h in (sc['longs'] + sc['shorts']):
    t = h.get('trigger') or {}; mv = t.get('move_atr') or 0
    if not t.get('ok'): c['trigger'] += 1; continue
    if h.get('adx') is not None and h['adx'] < 18: c['adx<18'] += 1; continue
    if h['side'] == 'short' and mv < 0: c['mv<0 (short saat turun)'] += 1; continue
    if h['side'] == 'long' and mv > 0: c['mv>0 (long saat naik)'] += 1; continue
    c['lolos_gerbang'] += 1
print(c)
```

Satu gerbang yang menyerap hampir semua kandidat (mis. `trigger` 98/99) = pasar tidak menawarkan setup, bukan mesin rusak — sampaikan angka ini ke operator, bukan kata "sepi".

## 6. Cek beban fee

```python
print("fee", sum(x['fee'] for x in T), "gross", sum(x['pnl_gross'] for x in T), "net", sum(x['pnl_net'] for x in T))
```

Fee taker 0,05% ×2 pada notional besar bisa memakan sebagian besar gross; kalau fee > 40% gross, kurangi frekuensi (time-stop lebih tegas) atau naikkan target per trade, jangan menambah indikator.

## 7. Eksperimen pelonggaran: wajib punya pembanding

Jangan menyimpulkan "lebih longgar = lebih sering menang". Ukur dua jendela dengan setingan berbeda dan bandingkan WR, PF, dan equity:

| Setingan | Trade | WR trade | PF | Equity |
|---|---|---|---|---|
| Ketat (RSI 60/40, ADX≥18, ambang 72, tanpa mode tren) | 82 | 78,0% | 1,99 | $567,75 |
| Longgar (RSI 55/45, ADX≥15, ambang 66, mode tren ON) | 115 | 69,6% | ~1,5 | $549,37 |

Aturan: satu perubahan gerbang per jendela, ≥20 trade sebelum menilai, dan kembalikan ke setingan ketat kalau WR lebih rendah. Jalur tambahan (mis. "mode TREN": ADX≥40 + DI dominan 1,5× + MFI ekstrem) diperlakukan sebagai tersangka sampai terbukti — yang ini terbukti merugi (24 trade, WR 50%, −$13,06).

## 8. Audit konstanta absolut saat modal berubah

Modal turun ($500 → $50) sementara konstanta lama tetap = bot tidak pernah entry tanpa satu pun error:

```python
import json
s = json.load(open('state.json'))
for k in ('min_equity',):
    # nilai ini hidup di CFG modul, bukan di state; cetak dari modulnya
    import importlib.util as u
    sp = u.spec_from_file_location('a', 'auto_uji.py'); m = u.module_from_spec(sp); sp.loader.exec_module(m)
    print(k, m.CFG.get(k), 'vs equity', s['eq'])
```

Yang wajib diskalakan ulang: `min_equity`, `margin_min`/`margin_max`, clamp `eq*0,25`, `target_usd`, dan `risk_pct_eq`. Cek juga semesta simbol: kandidat OKX yang tidak ada di daftar Binance gugur senyap di `izin_koin` walau harganya tersedia di `tickers()`.
