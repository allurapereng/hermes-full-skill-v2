# 3j. ORDER LIVE — SL/TP WAJIB LEWAT ALGO ORDER API
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 3j. ORDER LIVE — SL/TP WAJIB LEWAT ALGO ORDER API

`POST /fapi/v1/order` masih menerima `MARKET`/`LIMIT`, tetapi **menolak `STOP_MARKET` dan `TAKE_PROFIT_MARKET`**:
`-4120 Order type not supported for this endpoint. Please use the Algo Order API endpoints instead.`
Akibatnya entry MARKET bisa hidup **tanpa SL/TP** kalau kode lama dipakai apa adanya — posisi telanjang dengan uang asli.

Benar:
```
POST /fapi/v1/algoOrder
  symbol, side=<lawan posisi>, positionSide=BOTH, quantity=qty,
  algoType=CONDITIONAL, type=STOP_MARKET|TAKE_PROFIT_MARKET,
  triggerPrice=<harga SL/TP>, workingType=MARK_PRICE,
  reduceOnly=true, priceProtect=TRUE
GET  /fapi/v1/openAlgoOrders?symbol=X      # verifikasi: dua entri, algoStatus NEW
DELETE /fapi/v1/algoOrder?algoId=<id>      # saat tutup posisi
```
- Respons sukses memuat **`algoId`, bukan `orderId`** — pengecekan status yang mencari `orderId` akan melaporkan
  "SL gagal" padahal terpasang.
- TP yang memakai `triggerPrice` milik SL dibalas `-2021 Order would immediately trigger`; hitung TP dari jarak R.
- `newClientOrderId` harus unik per order (ms + acak). Id berbasis detik membuat SL dan TP bertabrakan.
- Urutan tutup: `DELETE allOpenOrders` → batalkan algo → `MARKET reduceOnly`. Algo reduceOnly yang tertinggal
  menggantung dan bisa memicu error saat trigger tanpa posisi.
- Uji jalur ini dengan posisi minimum nyata (ETH 0,001–0,017, biaya ±$0,03) setiap kali kode eksekusi berubah.
  Resep lengkap ada di skill `fade-scalp-v5` (berkas live-binance-algo-orders).

**Penjaga posisi telanjang — hanya untuk posisi yang DIBUKA ENGINE.** Bila salah satu algo gagal terpasang setelah
entry MARKET yang dibuat engine, **tutup posisi itu** (`MARKET reduceOnly` lawan sisi) dan kembalikan `ok=False` — jangan
biarkan berjalan tanpa SL. Setelah setiap entry, verifikasi `openAlgoOrders`: harus ada pasangan STOP_MARKET **dan**
TAKE_PROFIT_MARKET dengan qty = qty posisi.

**Batas kewenangan atas posisi milik operator.** Posisi yang dibuka operator sendiri di aplikasinya **hanya boleh
dipantau dan dilaporkan**: dilarang menutup, mengubah qty, mengubah leverage, atau membatalkan SL/TP tanpa perintah
eksplisit — termasuk alasan "posisi telanjang/berisiko". Yang wajib dilakukan: hitung risikonya dalam $ dan % saldo
(`SL% harga × notional`, bandingkan dengan saldo), sebut pelanggaran aturannya (mis. leverage 106–150× vs batas 20×,
SL 0,35% saat ATR 0,28–0,40% = SL di dalam noise), lalu biarkan operator memutuskan. Saklar penegas: berkas
`PANTAU-SAJA` di direktori kerja mesin = mode baca-saja. Aturan lengkap: skill `fade-scalp-v6` §5 dan §12.

**TP terlalu dekat = `-2021`.** TP dihitung dari entry, sementara harga sudah bergerak: `4% margin` (0,2% harga pada 20×)
sering sudah terlewati sehingga ditolak `Order would immediately trigger`. Perbaikan yang bekerja: coba bertahap
×1,0 → ×1,5 → ×2,5 → ×4,0 dari jarak target sampai bursa menerima, lalu **laporkan persentase sebenarnya** ke operator
(jangan klaim TP 4% kalau yang terpasang 6,8%).

**Respons error yang menyamar sebagai data.** `posisi()` bisa mengembalikan **dict** (`{"_raw": …}` / pesan error)
alih-alih list. Memperlakukannya sebagai daftar kosong atau "penuh" membuat mesin berhenti entry tanpa sebab yang terlihat:
retry sekali, dan hanya simpulkan dari `isinstance(list)`. Fungsi indikator (`adx_dmi`, `stoch_rsi`, `supertrend`)
mengembalikan **dict** — ambil fieldnya (`.get("adx")`, `.get("k")`, `.get("arah")`); unpack langsung menghasilkan
`TypeError: '>' not supported between instances of 'dict' and 'int'` yang mematikan seluruh siklus.

**Auto-heal SL/TP tidak boleh mengarang level.** Penjaga posisi yang memasang ulang SL/TP dengan persentase sendiri
pernah menimpa SL di puncak (0,19% jadi 1,3%) dan TP cepat jadi 1R. Sumber kebenaran = level asli di ledger entry
(`live_ledger.jsonl`, event OPEN, field `sl`/`tp`); fallback persentase hanya bila ledger tidak punya catatan.

**Alasan penutupan tidak bisa dibaca dari `origType`.** Order algo yang tereksekusi muncul di `allOrders` sebagai
`MARKET`/`origType=MARKET`, jadi label TP/SL tidak bisa dibedakan dari tipe order. Klasifikasikan dari **harga eksekusi
vs level**: ≤0,15% dari TP → `TP` (atau `TP CEPAT` bila jarak entry→TP ≤0,6% harga), ≤0,15% dari SL → `SL`, dekat
entry setelah trail → `BE`/`TRAIL`, dan penutupan manual ditandai penanda waktu → `TUTUP PAKSA`. Baris tanpa rujukan
ledger (uji teknis) tidak ditampilkan sama sekali.

