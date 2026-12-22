# Eksekusi order Binance Futures dari VPS (lewat Tor)

Semua panggilan bertanda tangan harus lewat SOCKS5 Tor karena IP VPS kena HTTP 451.
Helper rujukan: `/root/TRADE/futures binance okx/tools/{live_exec.py,binance_exec.py}`.

## SL/TP: wajib Algo Order API
- `POST /fapi/v1/order` dengan `STOP_MARKET` ditolak **`-4120`** ("use the Algo Order API").
- Yang benar: `POST /fapi/v1/algoOrder` dengan `algoType=CONDITIONAL`, `type=STOP_MARKET|TAKE_PROFIT_MARKET`,
  `triggerPrice`, `workingType=MARK_PRICE`, `reduceOnly=true`, `priceProtect=TRUE`.
- Sukses dibaca dari field **`algoId`** (bukan `orderId`). Batal: `DELETE /fapi/v1/algoOrder {algoId}`.
  Daftar: `GET /fapi/v1/openAlgoOrders`.
- Sebelum pasang SL/TP baru, batalkan yang lama (`batal_algo`) — kalau tidak, order duplikat/yatim menumpuk.
- `clientOrderId` harus unik (ms + acak), kalau tidak SL dan TP saling bentrok.

## Jebakan ukuran dan harga
- **`-2019 Margin is insufficient`**: cek `availableBalance` dulu. Dua posisi $18 dari saldo $42 menyisakan $6 — masih cukup; margin $20 dari saldo $42 gagal di posisi kedua.
- **`-2021 Order would immediately trigger`**: TP terlalu dekat (di bawah harga mark untuk long). Naikkan TP bertahap (×1,0 → 1,5 → 2,5 → 4,0 dari jarak target) sampai bursa menerima, lalu laporkan persentase sebenarnya.
- qty dibulatkan ke `stepSize`, harga ke `tickSize`. Tanpa pembulatan, order ditolak `-1111`/`-4014`.
- **Leverage tinggi mempersempit SL dalam persen harga, bukan memperkecil risiko.** Posisi yang dibuka operator
  bisa memakai 100×+ sehingga SL 0,35% harga = kerugian 35–40% saldo walau terlihat "SL rapat". Selalu hitung
  `risiko_$ = qty × jarak_SL × harga` lalu bandingkan dengan saldo dan aturan (16% margin); sebut angkanya dan
tawarkan qty yang patuh aturan. Jangan menganggap leverage operator sebagai keputusan yang harus diterima diam-diam.
- `recvWindow` harus **60000** — latensi Tor 3–10 dtk memicu `-1021 Timestamp outside recvWindow`.

## filters(): cache wajib
`GET /fapi/v1/exchangeInfo` berukuran ±1 MB dan **terpotong** lewat Tor → `json.decoder.JSONDecodeError`.
Simpan hasil parsing ke `state/exchange_filters.json` dan baca cache lebih dulu; kalau fetch gagal, pakai cache.

## Respons error yang menyamar sebagai data
- `posisi()` bisa mengembalikan **dict** (`{'_raw': ...}` / pesan error) alih-alih list. Jangan memperlakukannya sebagai "posisi penuh" — retry sekali, baru simpulkan.
- `adx_dmi()`, `stoch_rsi()`, `supertrend()` mengembalikan **dict**, bukan skalar. Ambil field (`.get("adx")`, `.get("k")`, `.get("arah")`); unpack langsung menghasilkan `TypeError: '>' not supported between instances of 'dict' and 'int'`.
- **Filter keras di dalam fungsi skor tidak boleh memakai `continue`** — fungsi skor bukan loop, hasilnya
  `SyntaxError: 'continue' not properly in loop`. Kembalikan sentinel (`return -99`) dan pemanggil wajib
  `if not isinstance(hasil, tuple): continue`; tanpa pengecekan itu muncul `TypeError: cannot unpack non-iterable int`.
- **Variabel modul tidak boleh dipakai sebagai nama modul**: `F = mod(F, "f")` → `UnboundLocalError` karena `F`
  dianggap lokal. Simpan path di konstanta terpisah (`F_PATH`) dan beri nama modul lain.

## Verifikasi setelah entry (wajib)
1. `positionRisk` → qty dan entryPrice sesuai.
2. `openAlgoOrders` → ada STOP_MARKET **dan** TAKE_PROFIT_MARKET, qty = qty posisi, status NEW.
3. Kalau salah satu tidak ada → tutup posisi (jangan biarkan telanjang) dan catat kegagalan.
   **Pengecualian:** posisi milik operator yang sudah punya SL tapi belum punya TP — pasang TP dari rencana analisa
   (reduceOnly, qty penuh) dan laporkan; menutup posisinya bukan wewenang agen, sedangkan menambahkan target
   melindungi profit tanpa mengubah arah taruhannya.
4. Tulis SL/TP asli ke ledger (`live_ledger.jsonl`, event OPEN, field sl/tp) — auto-heal membaca ini.

## Label alasan penutupan (panel)
Order algo yang tereksekusi tercatat di `allOrders` sebagai **MARKET** dengan `origType=MARKET`, jadi `origType`
TIDAK bisa membedakan TP vs SL vs tutup manual. Klasifikasikan dari **harga eksekusi vs level**:
- ≤0,15% dari TP → `TP` (jarak entry→TP >0,6% harga) atau `TP CEPAT` (≤0,6%)
- ≤0,15% dari SL → `SL`
- dekat entry setelah trail → `BE` / `TRAIL`, manual punya penanda waktu → `TUTUP PAKSA`
- tidak ada referensi ledger (uji teknis) → jangan tampilkan.

## Operasional proses
- PM2: `HOME=/root`. Path berspasi (`/root/TRADE/futures binance okx`) dipecah PM2 — pakai symlink atau `--interpreter python3` dengan path script eksplisit.
- Jangan `pkill -f`/`pgrep -f`: pernah memutus shell proses lain. Matikan per PID.
- Skrip loop yang memanggil Tor: beri `try/except` per siklus dan tulis hasil sebagian, karena satu request lambat (25 dtk) menahan seluruh siklus.
