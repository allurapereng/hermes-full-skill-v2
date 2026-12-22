# Panel live: akun, ROE, harga real-time, alasan penutupan

Tujuan: panel menampilkan saldo, uPnL, ROE, winrate, PnL/fee dari **bursa**, bergerak tiap detik tanpa menggantungkan server.

## Arsitektur: satu proses per irama

| Proses PM2 | Tanggung jawab | Keluaran |
|---|---|---|
| `live-bot` | buka/tutup posisi nyata, pasang SL/TP, trail | `live_ledger.jsonl` |
| `live-fast` | `positionRisk` + `openAlgoOrders` **paralel**, tiap ~2 dtk | `trade_pos.json` |
| `live-ws` | WebSocket ticker bursa (push ~0,3 dtk) + markPrice Binance tiap ~5 dtk | `trade_px.json` |
| `live-stats` | akun + income + `allOrders`, tiap **60 dtk** | `trade_live_akun.json` |

**Kenapa statistik dipisah:** satu siklus akun butuh 5–8 request Tor dan tiap request punya `max-time=25` dtk; proses yang mengerjakan semuanya berantai bisa >2 menit per siklus, berkas cache basi, dan panel tampak membeku walau kodenya benar. `live-stats` **membaca posisi/algo dari `trade_pos.json`** (tidak memanggil `positionRisk`/`openAlgoOrders` sendiri), dan `allOrders` di-cache per simbol 10 menit.

Server HTTP hanya `open()` berkas. Tidak ada panggilan jaringan di handler.

## Endpoint panel (tambahkan di `do_GET`)

```python
if u.path == "/trade/live/akun":
    try:
        with open("/root/TRADE/web/trade_live_akun.json") as f:
            data = json.load(f)
    except Exception as e:
        data = {"ok": False, "error": str(e)}
    return self._kirim(200, json.dumps(data).encode(), "application/json")

if u.path == "/trade/pos":
    with open("/root/TRADE/web/trade_pos.json") as f:
        return self._kirim(200, f.read().encode(), "application/json")

if u.path == "/trade/px":
    with open("/root/TRADE/web/trade_px.json") as f:
        return self._kirim(200, f.read().encode(), "application/json")
```

Jebakan: `/trade/live` **sudah** dipakai untuk harga BTC live — jangan pakai nama itu untuk akun. Di panel ini tidak ada `self._json`; memakainya mematikan koneksi (browser melihat HTTP 000).

## Isi `trade_live_akun.json`

```python
"posisi": [{"symbol": "CRVUSDT", "amt": -1497.0, "side": "short",
            "entry": 0.20026, "mark": 0.2001, "upnl": 0.24,
            "lev": "20", "margin": 15.0, "notional": 300.39,
            "roe_pct": 1.6}]
"stat": {"trades": 11, "menang": 5, "kalah": 6, "winrate": 45.5,
         "pnl_usdt": 5.722, "fee_usdt": -0.4971, "pnl_net": 5.2249}
"histori": [{"ts": ..., "symbol": "FILUSDT", "pnl": 1.4776,
             "pct": 9.85, "fee": -0.0141, "net": 1.4635, "alasan": "TP CEPAT"}]
```

`margin` = `isolatedMargin`, atau `|amt| × mark / leverage` bila bursa melaporkan 0 (one-way mode).
`stat` dihitung dari `GET /fapi/v1/income` `incomeType=REALIZED_PNL` + `COMMISSION`.

## Angka yang ditampilkan

- **PnL realisasi = NET setelah fee** (`pnl_net`). `Fee` tampil terpisah, `PnL kotor` dari `pnl_usdt`. Menampilkan gross sebagai "realisasi" membuat angka lebih besar dari yang masuk saldo — operator menyebutnya "PnL harus yang sudah dipotong fee".
- `uPnL = amt × (px − entry)`, `ROE% = uPnL / margin × 100`; `amt`/`entry` dari `positionRisk`, bukan persentase versi bot.
- Persentase muncul **dua tempat**: ROE per posisi terbuka dan % per baris histori (basis margin per trade). Tanda minus wajib terlihat — `Math.abs()` di fungsi format menghapus arah.
- Sumber harga ditulis kecil (`BN` / `OKX`) di bawah harga.

## Tick real-time di browser (0,5 detik)

```js
const p = okx[sym] || ((freshBn && bn[sym]) ? bn[sym] : null);   // tick = sumber tercepat
const upnl = amt * (p - entry);
const roe  = upnl / margin * 100;
// tulis ke sel .lv-mark / .lv-upnl / .lv-roe, jumlahkan ke kartu uPnL + equity
```

Baris tabel diberi `data-sym`, `data-amt`, `data-entry`, `data-margin` supaya tick tidak merender ulang seluruh tabel. **Jangan** memprioritaskan markPrice Binance (5 dtk) untuk tick: angkanya terlihat beku walau harga bursa sudah bergerak.

Interval yang terbukti: harga **0,5 dtk**, posisi + SL/TP **2 dtk**, statistik/histori **60 dtk** (batas Tor). Menurunkan semuanya ke 1 dtk hanya menumpuk antrean Tor dan membuat cache makin basi.

## Alasan penutupan: TUTUP PAKSA / TP / TP CEPAT / SL

Label generik (`MANUAL`, `UJI/LAIN`) ditolak operator. Frontend yang memetakan label tak dikenal ke `UJI/LAIN` juga salah — label harus datang dari backend sudah final.

**Sumber data**
- `sl` & `tp` yang benar-benar dipasang → ledger saat OPEN (`live_ledger.jsonl`, `detail.sl` / `detail.tp` / `detail.entry_px`).
- Harga eksekusi penutup → `allOrders?symbol=…&limit=50`, `status=FILLED` **dan** `reduceOnly=true`, `updateTime` terdekat (±240 dtk).
- Penanda penutupan manual → `manual_marks.json {symbol: epoch}`, ditulis di `tutup()`.

**Urutan penentuan**
```
1. manual_marks ada dan |mark − income.time| ≤ 10 mnt   → "TUTUP PAKSA"
2. tidak ada order penutup terdeteksi                  → tidak dikembalikan (baris uji disembunyikan)
3. tidak ada catatan OPEN bot                          → "TUTUP PAKSA"
4. |exit − tp| ≤ 0,15% dan lebih dekat dari sl:
      |tp − entry| / entry ≤ 0,6%  → "TP CEPAT"    (target 8% margin @20× = 0,4% harga)
      selain itu                   → "TP"
5. |exit − sl| ≤ 0,15%                                 → "SL"
6. sisanya                                             → "TUTUP PAKSA"
```

**TP CEPAT diukur dari jarak entry→TP, bukan dari harga eksekusi.** Memakai harga eksekusi sebagai basis membuat setiap TP 1R (1,3%) ikut terlabel "cepat" karena harga keluar memang menempel di TP.

Kolom: `Waktu · Koin · PnL USDT · % (margin) · Alasan`; TP/TP CEPAT hijau, SL merah, TUTUP PAKSA netral.

**Jebakan performa:** `allOrders` per baris histori = puluhan request Tor, siklus tidak pernah selesai. Cache per simbol sekali per siklus + cache label per `(symbol, menit)`.

## Statistik harus berasal dari baris yang ditampilkan

Satu posisi bisa menghasilkan beberapa `REALIZED_PNL` (TP1 50% + sisa). Agregasi `(symbol, menit)` sebelum menghitung:

```python
grup[(sym, time//60000)]["pnl"] += realized
grup[(sym, time//60000)]["fee"] += commission
baris = [g for g in grup if alasan(g)]        # hanya baris berlabel
menang = [b for b in baris if b["net"] > 0]
```

Hitung `menang/kalah/WR/PnL` dari `baris` yang sama dengan tabel. Kalau kartu memakai semua `income` sementara tabel menyaring baris tanpa label, angkanya bertentangan ("menang 4 kalah 3" padahal tabel 3 baris) dan operator langsung menangkapnya.

## Open Order (SL/TP) + tombol BATAL

Tabel terpisah dari posisi: `Koin · Tipe (SL/TP) · Trigger · Qty · Status · [BATAL]`, sumber `trade_pos.json` → `algo`.

```python
if path == "/trade/live/cancel":
    le.batal_satu(algo_id)                       # DELETE /fapi/v1/algoOrder
    open(f"/root/TRADE/uji/sl-off-{sym}", "w")   # hormati pembatalan manual
```

- Posisi tanpa `STOP_MARKET` diberi badge merah **⚠ TANPA SL**.
- `sl-off-<SYMBOL>` menghentikan auto-heal 30 menit; tanpa itu SL yang baru dibatalkan muncul lagi dalam ~2 dtk dan terbaca sebagai bug.
- Uji jalur cancel dengan `algoId`/posisi yang tidak ada.

## Tombol TUTUP posisi

`POST /trade/live/close {symbol}` → tandai `manual_marks.json`, batalkan algo, lalu MARKET `reduceOnly` sisi lawan. Uji dulu dengan simbol tanpa posisi (`ok:false, "tidak ada posisi"`).

Kalau tombol "tidak berfungsi": (a) endpoint membalas `module ... has no attribute 'tutup'` → fungsi hilang saat modul ditulis ulang; (b) `-1021 Timestamp outside recvWindow` → naikkan `recvWindow` ke 60000 untuk Tor; (c) handler menggantung → jangan panggil jaringan di handler.

## Anti-kedip (hilang–muncul)

- **Satu penulis per tabel.** `lvLoad` (statistik) hanya mengurus kartu + histori; `lvPosLoad` (2 dtk) satu-satunya penulis `#lv-pos`.
- Signature pembanding **struktural** (symbol, qty, entry, margin, lev, side, trigger SL/TP) — `upnl`/`mark` di signature = render ulang tiap 2 dtk.
- Respons yang bukan array **tidak boleh** mengosongkan tabel; nilai algo terakhir di-cache supaya kolom SL/TP tidak jadi `—` saat satu bacaan gagal.
- Kalau data benar-benar basi: cek mtime berkas + log error PM2 dulu (proses crash-loop), jangan menuduh frontend.

## Verifikasi

```bash
curl -s -m 10 localhost:8080/trade/live/akun | python3 -m json.tool | head -20
curl -s -m 5  localhost:8080/trade/pos
curl -s -m 5  localhost:8080/trade/px
# di browser: ambil .lv-upnl dua kali jarak 4 dtk, nilainya harus berubah
```

`curl` mengembalikan `000` = handler memanggil jaringan (Tor) langsung atau memakai `self._json`. Pindahkan pembacaan ke proses cache.

## Catatan provider

Tatum `GET /v3/tatum/rate/{SYM}?currency=USD` selalu membalas `basePair: "EUR"` dan tidak ada endpoint EUR→USD; selisih terhadap harga bursa USD adalah kurs, bukan data rusak. Untuk harga eksekusi pakai markPrice Binance; Tatum hanya relevan untuk RPC on-chain.
