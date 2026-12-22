# Eksekusi LIVE Binance Futures (uang asli)

Alat: `/root/TRADE/futures binance okx/tools/{live_exec.py,binance_exec.py,cek_live.py,setup_live.py}`.
Akses: IP VPS dibalas **451** oleh Binance, jadi semua panggilan bertanda tangan harus lewat Tor (`127.0.0.1:9052`, PM2 `tor-binance`).

## 1. Cek akun dulu (read-only)
```
python3 tools/cek_live.py
```
Yang harus dilihat: `totalWalletBalance`, `availableBalance`, `canTrade: true`, `dualSidePosition` (one-way vs hedge), 0 posisi terbuka, dan fee taker.
Kalau `canTrade` false atau `-4109 account inactive`, jangan lanjut — akun futures belum aktif.

## 2. Setel simbol sebelum entry
```
POST /fapi/v1/leverage   {symbol, leverage}
POST /fapi/v1/marginType {symbol, marginType: ISOLATED}   # kode 200 / -4046 'No need to change' = ok
```

## 3. Entry + SL/TP — endpoint yang benar
- Entry: `POST /fapi/v1/order` `type=MARKET` (ini masih didukung).
- **SL/TP: `POST /fapi/v1/algoOrder`**, bukan `/fapi/v1/order`. Endpoint lama membalas:
  `-4120 Order type not supported for this endpoint. Please use the Algo Order API endpoints instead.`
  Parameter: `symbol, side (lawan posisi), positionSide=BOTH, quantity, algoType=CONDITIONAL,
  type=STOP_MARKET|TAKE_PROFIT_MARKET, triggerPrice, workingType=MARK_PRICE, reduceOnly=true, priceProtect=TRUE`.
  Respons sukses memuat `algoId` (BUKAN `orderId`) — pengecekan status harus memakai `algoId`.
- `TP` yang memakai harga SL akan dibalas `-2021 Order would immediately trigger` → pastikan `triggerPrice` untuk TP dihitung dari jarak R, bukan dari SL.
- `newClientOrderId` harus unik per order (mis. `h<ms%10^10><random 3 digit>`); id berbasis detik membuat SL dan TP bertabrakan.
- **`recvWindow=60000`** untuk semua panggilan bertanda tangan. Default 5–10 dtk terlalu pendek ketika request lewat Tor: order tiba setelah window lewat dan dibalas `-1021 Timestamp for this request is outside of the recvWindow`, gejalanya tombol TUTUP/entry "tidak berfungsi" padahal jalur kodenya benar.
- **TP cepat dihitung dari % margin**: `tp_pct_harga = tp_margin_pct / leverage`. TP 8% margin @20× = **0,4% harga**; risiko per posisi tetap `margin × lev × sl_pct`. Jangan memakai `tp_r` (1R) untuk mode TP cepat — 1R = 1,3% harga, 3× lebih jauh dan mengubah seluruh statistik exit.

## 4. Verifikasi wajib sebelum meninggalkan posisi
```
GET /fapi/v1/positionRisk?symbol=X      → positionAmt != 0, entryPrice terisi
GET /fapi/v1/openAlgoOrders?symbol=X    → dua entri (STOP_MARKET + TAKE_PROFIT_MARKET), algoStatus NEW
```
Kalau salah satu algo tidak ada, posisi sedang **telanjang** — tutup segera, jangan menunggu.

## 5. Tutup posisi
```
DELETE /fapi/v1/allOpenOrders?symbol=X
DELETE /fapi/v1/algoOrder?algoId=<id>       # batalkan algo sisa
POST   /fapi/v1/order  side=lawan, type=MARKET, reduceOnly=true, quantity=abs(positionAmt)
```
Tanpa pembatalan algo, order reduceOnly menggantung dan bisa memicu error saat trigger tanpa posisi.

**Jalur TUTUP dari panel** hidup di modul terpisah (`live_api.tutup(sym)`): tandai `manual_marks.json` → batalkan algo → MARKET reduceOnly → verifikasi `positionRisk` kembali 0. Setelah menulis ulang modul itu, pastikan `def tutup` dan blok `__main__` masih ada; kalau hilang, endpoint membalas `module ... has no attribute 'tutup'` dan tombol di UI diam tanpa error.

## 6. Uji jalur dengan uang asli minimum
`python3 tools/live_exec.py --uji-nyata` membuka posisi sekecil mungkin (ETH 0,001–0,017), memasang SL+TP, mencetak `openAlgoOrders`, lalu menutup. Biaya satu siklus ±$0,03–0,06. Lakukan ini **setiap kali** kode eksekusi berubah, sebelum menyalakan bot.

## 7. Sebelum menyalakan bot live
1. Bot paper harus sudah positif dengan aturan yang sama (minimal 10 posisi tertutup).
2. `min_equity` harus di bawah saldo nyata (pernah 150 dengan modal 50 → bot tidak pernah entry).
3. Risiko per posisi = `margin × leverage × SL%`; pastikan ≤1,8% equity dan total semua slot ≤8%.
4. Siapkan kill switch: hentikan PM2 + tutup semua posisi + batalkan algo.
Jangan pernah menjalankan live lewat Tor untuk jangka panjang — exit node bisa mati di tengah posisi. Tor hanya untuk verifikasi/diagnostik; produksi butuh IP di region yang diizinkan Binance.

## 8. Proses bot live (terpisah dari mesin paper)
- PM2 sendiri (`live-bot`, siklus 30 dtk) yang **membaca kandidat dari modul screener** lalu mengeksekusi lewat `live_exec.buka()`. Jangan mencampur eksekusi nyata ke dalam `auto_uji.py`: satu bug di jalur paper tidak boleh bisa mengirim order.
- Tiap entry: `buka(sym, side, margin, lev, sl_pct, tp_r)` → MARKET + SL algo + TP algo, lalu catat ke `live_ledger.jsonl` (`event: OPEN|CLOSE|GAGAL|HALT`).
- **Saklar berhenti berbasis berkas** (`LIVE-STOP`): siklus berikutnya membaca berkas itu, menutup semua posisi, membatalkan algo, mencatat `HALT`, lalu keluar. Jangan andalkan `pm2 stop` — mematikan proses meninggalkan posisi berjalan tanpa manajemen.
- Karena SL/TP tinggal di bursa, matinya VPS/Tor **tidak** membuat posisi telanjang; yang berhenti hanya trailing/TP1 parsial dan pembukaan posisi baru. Sizing tetap harus mengasumsikan manajemen bisa mati kapan saja.
- Statistik live dibaca dari `income` (REALIZED_PNL + COMMISSION) lewat proses `live-stats`, bukan dari ledger bot — ledger mencatat niat, bursa mencatat hasil.
- **Entry manual atas perintah operator** ("entri 1 kandidat"): pilih kandidat dari screener + skor, tampilkan alasan indikator, lalu (a) `pm2 stop live-bot` sebentar agar tidak dobel pada simbol yang sama, (b) panggil `live_exec.buka(...)`, (c) tulis `event: OPEN` ke `live_ledger.jsonl` (tanpa itu statistik tidak bisa memberi label TP/SL), (d) tulis cooldown `{sym: {until: now+2j, seq}}`, (e) `pm2 start live-bot`, (f) verifikasi `openAlgoOrders` menunjukkan dua algo dengan `triggerPrice` sesuai rumus TP yang berlaku.
- Jangan menyalakan live pada simbol yang tidak ada di bursa tujuan: screener boleh multi-bursa (OKX), eksekutor wajib memfilter daftar simbol bursa eksekusi (`wajib_binance`).
