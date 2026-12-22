# Eksekusi & evaluasi — detail yang mahal kalau salah

## 1. SL/TP Binance Futures (bentuk yang benar)

`/fapi/v1/order` menolak `STOP_MARKET`/`TAKE_PROFIT_MARKET` dengan
`-4120 Order type not supported ... use the Algo Order API`. Yang benar:

```
POST /fapi/v1/algoOrder
  algoType=CONDITIONAL
  symbol=BTCUSDT
  side=SELL
  type=STOP_MARKET
  triggerPrice=64100.5
  workingType=MARK_PRICE
  reduceOnly=true
  priceProtect=TRUE
  quantity=0.002
  clientOrderId=<ms + acak, WAJIB unik>
```
- Balasan sukses memuat **`algoId`**, bukan `orderId`. Simpan `algoId`.
- Daftar: `GET /fapi/v1/openAlgoOrders?symbol=...`.
- Batal: `DELETE /fapi/v1/algoOrder` dengan `algoId`.
- `clientOrderId` yang sama untuk SL dan TP membuat salah satu ditolak —
  variasikan.
- `-2021 Order would immediately trigger` = trigger sudah terlewati; geser
  bertahap, jangan menyerah.

## 2. Filter presisi

`GET /fapi/v1/exchangeInfo` (±1 MB) → per simbol:
`PRICE_FILTER.tickSize`, `LOT_SIZE.stepSize`/`minQty`, `MIN_NOTIONAL.notional`.
Cache ke berkas (`state/exchange_filters.json`); request ulang tiap order pernah
membuat bot macet karena JSON terpotong lewat jalur lambat.

Aturan pembulatan:
- qty: **floor** ke `stepSize` (lebih sedikit selalu aman).
- harga SL untuk LONG: floor; TP untuk LONG: floor; cermin untuk SHORT.
- validasi `price × qty ≥ minNotional` **setelah** pembulatan.

## 3. Format CSV evaluasi

```csv
pnl,fee,mae,mfe
7.20,0.80,0.30,1.00
-5.85,0.80,0.78,-0.10
```
- `pnl` = hasil bersih per posisi (sudah dipotong fee).
- `fee` = total fee posisi itu (positif).
- `mae` = jarak terburuk ke arah rugi (harga), `mfe` = laba maksimum.
- Satu baris = satu posisi. Kalau strategi memakai TP1+BE+sisa, gabungkan jadi
  satu baris (kalau tidak, WR terlihat dua kali lebih baik daripada kenyataan).

`python3 scripts/exec_check.py --eval dagang.csv` mencetak expectancy, PF,
porsi fee, MAE/MFE median, dan WR impas; exit 1 = hentikan setelan.

## 4. Temuan lapangan yang mengubah setelan

| Temuan | Angka | Perubahan |
|---|---|---|
| Fee memakan laba | 52 trade: gross +$24,83, fee −$23,70, net +$1,10 | TP tunggal (bukan TP1 50% + BE) |
| Margin lebih besar = rugi | $15 → 68 trade WR 100% +$154; $30 → 64 trade WR 29,7% −$108 | kembali ke margin kecil |
| TP terlalu dekat | W_BE 72% saat TP 0,5R | TP ≥ 1,9×ATR (W_BE ~54%) |
| SL di dalam noise | SL 0,2–0,3% pada ATR 0,6% | SL ≥ 1,3–1,5×ATR |
| Jam tertentu selalu rugi | jam 04 & 08 UTC WR 0% (historis) | blokir jam itu |
| Mengejar dump | short setelah dump −1,5%/6 jam | larang entry searah dump |
| Posisi tanpa SL | state tidak dimuat ulang setelah restart | rekonsiliasi wajib saat start |
| Koin mikro | satu insiden −687% margin (harga < 1e-6) | tolak harga < 1e-6 |

## 5. Batas platform dari VPS ini (diverifikasi)

- `fapi.binance.com` & `api.binance.com` → **HTTP 451** (region diblokir).
- `testnet.binancefuture.com` → 200.
- Request bertanda tangan harus lewat jalan keluar lain (kami memakai SOCKS lokal
  + exit yang di-whitelist); latensi lewat jalur itu ±3 detik/permintaan, jadi
  jangan menaruh loop 25 request per siklus di jalur itu.
- OKX `api/v5` → 200 langsung dari VPS (sumber harga/indikator alternatif).

## 6. Yang tidak boleh dilakukan bot

- Menutup/mengubah posisi yang dibuka manusia tanpa perintah eksplisit.
- Menghapus SL/TP saat pembacaan posisi gagal (lebih baik tidak menyentuh).
- Menganggap error pembacaan posisi sebagai "posisi penuh" (bot diam total).
- Memakai `pkill -f` untuk membersihkan proses sendiri (pernah memutus shell
  lain); matikan lewat PID.
