# Panel dengan angka real-time (WebSocket → snapshot → poll cepat)

Dipakai saat operator minta "refresh tiap 20 detik, kalau bisa real-time" pada panel yang menyajikan harga/status.
Pola ini sudah terbukti di `/trade` (harga BTC dari WS OKX bergerak ~1,5 detik saat analisa tetap 20 detik).

## Arsitektur: SATU pemilik koneksi, banyak pembaca berkas

```
proses panjang (PM2)  ──WS/REST upstream──▶  state kecil (trade_live.json, tulis ≤1×/detik)
                                                    │
handler HTTP panel.py  ──baca berkas──▶ /nama/live ─┘
browser                ──fetch tiap 1–2 dtk──▶ render angka
```

Aturan mati:

1. **Handler tidak boleh memanggil API upstream.** Handler yang menunggu API menggantung saat sumber lambat, dan
   tiap tab yang terbuka mengalikan jumlah request ke bursa. Handler hanya `open().read()` berkas snapshot.
2. **Satu proses pemilik koneksi.** Kalau dua proses berlangganan channel yang sama, keduanya menulis berkas yang
   sama dan angka bisa saling menimpa dengan timestamp berbeda.
3. **Tulis ke disk dibatasi (maks 1×/detik).** Feed tick bisa ratusan pesan/detik; menulis tiap pesan menghabiskan
   inode dan membuat panel tersendat. Simpan state di memori, siram ke berkas ber-jeda.

## Dua (atau tiga) tingkat kesegaran

| Data | Sumber | Irama |
|---|---|---|
| Harga, bid/ask, %24j | WebSocket ticker | tulis 1 dtk · browser poll 1,5 dtk |
| Indikator/skor/level | REST candle, dihitung ulang | 20 dtk |
| Kontrol (status bot, setelan) | berkas state | 20 dtk |

Menghitung ulang analisa tiap 1,5 detik tidak menambah informasi (candle belum berubah) dan hanya membakar rate limit.
Sebaliknya, menampilkan harga 60 detik sekali membuat panel terasa mati.

## Kerangka engine (Python, `websockets`)

```python
async with websockets.connect(WS_URL, ping_interval=20, ping_timeout=15) as ws:
    await ws.send(json.dumps({"op": "subscribe", "args": [
        {"channel": "tickers", "instId": "BTC-USDT-SWAP"},
        {"channel": "funding-rate", "instId": "BTC-USDT-SWAP"}]}))
    async for raw in ws:
        msg = json.loads(raw); arg = msg.get("arg", {}); data = msg.get("data") or []
        if data: update_state(arg["channel"], data[0])   # memori saja
        if time.time() - last_write >= 1.0: write_snapshot(); last_write = time.time()
```

- Reconnect dengan backoff 2→30 dtk; `last_ws` disimpan supaya loop utama tahu koneksi masih hidup.
- **Fallback REST wajib**: bila `time.time() - last_ws > 10`, ambil ticker REST tiap 2 dtk dan tandai `source: "rest"`.
  Badge di halaman menampilkan sumber (`real-time` hijau / `rest` kuning) supaya operator tahu angka masih hidup.
- Siklus analisa dijalankan di thread/loop utama proses yang sama, lalu **menyuntik harga live ke JSON analisa**:
  `d["live_price"]`, `d["live_ts"]`, `d["chg24h_pct"]`. Halaman memakai `d.live_price || d.price`.
  Tanpa suntikan ini, skor 20 detik dan harga 1,5 detik bisa bercerita beda waktu.

## Verifikasi (harus dijalankan, bukan diasumsikan)

```bash
A=$(curl -s http://<ip>:8080/<nama>/live); sleep 3; B=$(curl -s http://<ip>:8080/<nama>/live)
# harga atau timestamp WAJIB berbeda; kalau sama, WS belum menulis / fallback tidak jalan
pm2 logs <proses> --lines 5 --nostream   # cari baris "siklus 0,Ns · harga ... · sumber ws"
```

## Pitfall

- **Satuan field bursa jangan ditebak.** `volCcy24h` di OKX adalah volume dalam KOIN, bukan USD — kalikan harga
  sebelum diberi label `$`; kalau tidak, panel menampilkan "$166.590" untuk bursa yang sebenarnya $11,6 miliar.
- **Jangan pakai `<meta refresh>`** untuk efek live: halaman berkedip dan posisi scroll hilang. `fetch` + ganti teks.
- **Jangan buat interval browser lebih cepat daripada interval tulis snapshot** (poll 0,5 dtk pada tulisan 1 dtk = angka
  berhenti terasa berubah). Pasangan aman: tulis ≤1 dtk, poll 1,5–2 dtk.
- **Jangan menaruh loop pengambilan data di dalam `do_GET`** walau terlihat sederhana; satu request lambat menahan
  seluruh panel (server ini `ThreadingHTTPServer`, tapi tetap boros dan tidak punya cache).
- Kalau proses live harus diganti, **hapus dulu job lama** (`pm2 delete <lama>`) agar dua penulis tidak berebut berkas.
