# Playbook copy-trader: kapan masuk, kapan keluar (angka terukur)

Sumber: leaderboard copy-trading publik OKX + riwayat posisi tertutup, dipanen 2026-11-30 dari VPS.
Semua angka di sini berasal dari berkas mentah `/root/TRADE/uji/copy/` (bukan dari halaman iklan bursa).

## 1. Endpoint yang benar-benar hidup (dan yang mati)

| jalur | status | catatan |
|---|---|---|
| `GET https://www.okx.com/api/v5/copytrading/public-lead-traders?instType=SWAP&sortType=pnl&limit=20&page=N` | **200** | nama endpoint `public-lead-traders`, BUKAN `public-leaderboard` |
| `GET https://www.okx.com/api/v5/copytrading/public-subpositions-history?instType=SWAP&uniqueCode=<kode>&limit=100` | **200** | riwayat posisi tutup: openTime/closeTime/openAvgPx/closeAvgPx/pnl/pnlRatio/lever/margin/posSide |
| `.../public-current-subpositions?uniqueCode=` | 200 | posisi yang masih terbuka |
| Binance `bapi` leaderboard (langsung / Tor) | 403 | bot wall; `api.binance.com` & `fapi` = 451 dari VPS |
| Bybit `api.bybit.com/fapi/beehive/...` | 403 | "CloudFront ... block access from your country" |
| Bitget `/api/v2/copy/mix-trader/trader/list`, `/mix-leader/trader/list` | 404 | path mati |
| Gate `fx-api.gateio.ws/api/v4/copy_trading/lead_traders` | 404 | openresty |
| BingX `api/copytrading/v1/trader/list` | 401 | butuh auth |
| MEXC `contract.mexc.com/api/v1/copytrading/leaderboard` | 404 | path salah |

Quirk wajib: `limit` lead-traders maks **20** (`limit=50` → `51000 Parameter limit error`); `sortType` sah hanya
`pnl`/`aum` (`winRatio`/`pnlRatio` → 51000); riwayat posisi memakai `uniqueCode`, `leaderId` dibalas
`50014 Parameter uniqueCode can not be empty`. `winRatio` di daftar = klaim bursa → **selalu hitung ulang** dari riwayat.

Skrip panen: `panen_okx.py` (9 halaman × 20, dedup per `uniqueCode`) → `panen_posisi.py` (limit 100 riwayat/trader)
→ `konteks_atr.py` (ATR/EMA/VWAP dari candle 15M pada saat entry, cache `candle15b/`).

## 2. Statistik trader WR-tinggi (460 posisi, 6 trader PnL positif)

| trader | n | WR | PnL USDT | durasi med | menang med | kalah med | kalah gerak | menang gerak |
|---|---|---|---|---|---|---|---|---|
| dai | 100 | 88.0% | +1,150 | 332 mnt | 298 mnt | 540 mnt | −0.74 ATR | +2.17 ATR |
| Ail.Wang | 100 | 87.0% | +18,292 | 147 mnt | 112 mnt | 1093 mnt | −0.08 ATR | +1.77 ATR |
| HWAN100 | 100 | 87.0% | +9,401 | 812 mnt | 812 mnt | 28 mnt | −0.21 ATR | +3.23 ATR |
| chenyuan | 100 | 99.0% | +719 | 300 mnt | 300 mnt | 2 mnt | +0.21 ATR | +1.44 ATR |
| Decisive-MFI-Herb | 45 | 82.2% | +40,803 | 33 mnt | 27 mnt | 121 mnt | −0.90 ATR | +0.52 ATR |
| Scary-Llama | 15 | 73.3% | +338,409 | 42 mnt | 14 mnt | 430 mnt | −3.73 ATR | +1.05 ATR |

Agregat: durasi p10/p25/med/p75/p90 = **17 / 49 / 230 / 814 / 2624 menit**; ditutup ≤30/60/120/240 mnt =
17% / 28% / 38% / 50%. Gerak saat kalah **med −0.46 ATR** (p25 −1.02, p75 −0.14); saat menang **med +1.81 ATR**
(p25 +1.06, p75 +3.00). Entry jam 13–17 UTC = 43% (tersering 15, 14, 16, 13, 17). Searah tren BTC = 49% (koin-flip).
Sisi long 279 / short 181.

Bacaan: mereka **memotong rugi di 0,1–1,0 ATR** dan **membiarkan menang sampai 1,8–3,0 ATR**, dengan durasi menang
beberapa jam — bukan scalp 5–15 menit. WR tinggi bukan dari entry ajaib, tapi dari rasio potong-cepat/biarkan-jalan.

## 3. Aturan entry/exit yang lolos uji di data sendiri

Backtest: kandidat nyata mesin (`sinyal_5.analisa` + `paper_sinyal.buka`), candle OKX 15M ter-cache, band ATR 0,30–0,80%
aktif (`bt_copy.py`, `bt_copy_port.py`, `bt_copy_band.py`).

Entry-level (n besar): semua jam EV **−$0.57±0.30** (n=383, WR 38,1%) vs **jam 08–18 UTC EV +$1.30±0.47** (n=195,
WR 53,3%, PF 1,51) vs **jam 19–07 UTC EV −$2.51±0.29** (n=188, WR 22,3%).

Portofolio (margin $30, lev 20×, maks 4 posisi, fee 0,05%/sisi): baseline semua jam EV +$0.61±0.79 · PF 1,22 · DD 22,3%;
**jam 08–18 EV +$1.55±1.04 · PF 1,61 · DD 9,6%** · dua paruh waktu +2,06 / +1,07.

### 3b. Ulang pada jendela 31 hari (1.374 kandidat, portofolio, band ATR aktif)

`BT_PAGES=31 python3 bt_diagnostik_jam.py` → `bt_diagnostik_jam.json`:

| varian | n | WR | EV/trade | PF | DD | paruh A / B |
|---|---|---|---|---|---|---|
| seluruh jam | 182 | 55.5% | $+1.36±0.52 | 1.52 | 18.0% | +1.97 / +0.56 |
| **jam 08–18** | 130 | 61.5% | **$+2.20±0.63** | 1.92 | 11.9% | **+2.21 / +2.17** |
| band ATR saja | 130 | 55.4% | $+1.14±0.52 | 1.51 | 16.7% | +1.84 / +0.28 |
| band ATR + jam 08–18 | 93 | 60.2% | $+1.80±0.63 | 1.87 | **8.0%** | +2.02 / +1.48 |

Jendela jam = pengungkit utama; band ATR tidak menaikkan EV di luar noise tetapi memangkas DD → dipakai sebagai
penekan drawdown, bukan sumber EV.

### DIPAKAI

- **Jendela entry 08:00–18:59 UTC.** Bukan satu jam keberuntungan: dari 24 jendela 7-jam bergeser, peringkat 1/2/3
  adalah mulai 08h (+2.86), 07h (+2.39), 12h (+2.24); SEMUA jendela 19h–05h negatif. Portofolio 31 hari: EV +$2.20
  vs +$1.36, WR 61,5% vs 55,5%, DD 11,9% vs 18,0%, dua paruh +2,21/+2,17. Di `paper_sinyal.py`: `JAM_IZIN = (8, 18)`.

### TIDAK DIPAKAI (terukur, jangan diulang tanpa bukti baru)

- **Time-stop pendek (≤60 mnt):** EV turun (+$0.07 vs +$0.20). Median pemenang trader 230 menit → time-stop memotong pemenang.
- **SL 0,8–1,0 ATR + TP 2,4–2,6 ATR:** di entry-level tampak menaikkan EV, tetapi di portofolio dengan band ATR aktif
  hasilnya kalah dari TP 1,9 (+$1.12 vs +$1.55) dan DD lebih tinggi (17,4% vs 9,6%).
- **Wajib searah tren BTC:** trader jago hanya 49% searah BTC → tidak ada dasar menambah gerbang ini.
- **Jarak entry ke VWAP sebagai gerbang:** median −0,84 ATR tapi sebaran −2,94…+1,48, belum diuji sebagai aturan.

## 4. Batas kejujuran

- Sampel portofolio kecil (n=48, SE ±$1.04); kekuatan utama ada di entry-level n=195 (SE 0,47).
- `subpositions-history` mencatat SUB-posisi tutup → trader yang menutup sebagian tampak banyak "menang kecil"; WR
  mereka cenderung terlalu tinggi. PnL USDT per posisi tetap asli.
- 100 posisi terakhir per trader (jendela hari–bulan), bukan seluruh karier; candle 31–62 hari, satu rezim pasar.
- Laporan lengkap + tabel: `/root/TRADE/uji/copy/LAPORAN-COPY-TRADER.md`.
