# Panel grafik candle (canvas) — pola yang terbukti

Kelas: halaman yang menggambar candle + EMA + garis level (entry/SL/TP) dari JSON analisa,
dengan harga real-time, zoom, dan mode layar penuh. Dipakai untuk panel analisa satu koin
dan panel dua instrumen (koin + BTC) di satu halaman.

## 1. Kontrak data: satu modul analisa, bukan dua

Bangun JSON dari modul analisa yang sama dengan mesin bot (`futures_scan.py`/`multi_tf.py`),
lalu sajikan apa adanya. Jangan menghitung ulang indikator di JS: dua implementasi rumus
selalu menyimpang dan panel akan menampilkan angka yang tidak dipakai bot.

Bentuk payload minimum yang cukup untuk menggambar dan menjelaskan:

```json
{"ts":"…","koin":"ASTER","harga":0.5632,"chg24h":-0.67,"vol_juta":147.7,"sumber":"OKX perpetual",
 "candle":[[t,o,h,l,c],…200],
 "ema":{"ema20":[…],"ema50":[…],"ema200":[…]},
 "levels":{"zona":[lo,hi],"invalidasi":x,"tp1":x,"tp2":x,"hi10":x,"lo10":x},
 "analy":{"arah":"long","keyakinan":71.5,"skor":45,"trend":"datar","narasi":"…","alasan":["…"]},
 "indikator":{"rsi":…,"adx":…,"mfi":…,"atr_pct":…,"macd_hist":…,"stoch_k":…,"ichimoku":{},"squeeze":{},"supertrend":1}}
```

- Panjang array EMA harus **diselaraskan dengan candle** (`[None] * (len(cs)-len(e)) + e`), kalau tidak
garis bergeser ke kiri dan terlihat seolah EMA salah hitung.
- Sertakan `sumber` di payload dan tampilkan di header. Kalau bursa utama memblokir IP VPS (HTTP 451),
pakai bursa lain yang harganya identik dan **sebutkan di layar**; jangan menampilkan angka bursa lain
tanpa keterangan.

## 2. Presisi harga: WAJIB adaptif

Modul analisa sering membulatkan harga ke 1 desimal (`round(px, 1)`) — benar untuk BTC,
hancur untuk koin murah: ASTER 0,53 menjadi 0,6 sehingga zona entry mustahil dibaca.

```python
def rpx(x):          # 6 angka penting: 0,5622 → 0,5622 · 63755,7 → 63755,7
    return float(f"{float(x):.6g}")
```

Pakai `rpx()` untuk level, EMA, ATR, swing high/low, dan target — bukan `round(x, 1)`.
Uji dengan dua koin ekstrem (harga <1 dan >10.000) sebelum menyatakan selesai.

## 3. Menggambar (canvas, tanpa pustaka)

- `canvas.width = clientWidth * devicePixelRatio` lalu `ctx.setTransform(dpr,0,0,dpr,0,0)`; tanpa ini
garis terlihat kabur di layar retina.
- Skala harga: min/max dari **candle yang ditampilkan** + semua level + EMA, beri padding 6%.
- Urutan gambar: grid & sumbu → candle (wick dulu, body `fillRect` minimal 1,5 px) → EMA200/50/20 →
garis level (putus-putus) → garis harga terakhir + label sumbu kanan.
- **Setiap level wajib punya angka**: teks di garis (`ENTRY 0,54963`) DAN kotak harga di sumbu kanan.
Label tanpa angka memaksa operator menebak, dan itu keluhan pertama yang muncul.
- Ringkas angka level juga di toolbar (`ENTRY … · SL … · TP1 … · TP2 …`) supaya tetap terbaca saat di-zoom.

## 4. Zoom + layar penuh (diminta eksplisit)

- State per blok: `tampil` (jumlah candle digambar, 30–200, default 120). Tombol `−`/`+` mengubah 20,
`Auto` kembali ke 120.
- `Full`: tambah class `.full {position:fixed;inset:0;…}` **dan** panggil `requestFullscreen()` dengan
`.catch(()=>{})`. Di Chrome headless API fullscreen ditolak, jadi class CSS-lah yang membuatnya penuh —
tetap terukur membesar (contoh: 664×430 → 1239×802).
- Dengar `fullscreenchange` dan `resize` → gambar ulang; `Escape` melepas class `.full`.
- Untuk halaman multi-instrumen, kontrol harus **per blok** (`data-b="a|b"`), jangan satu kontrol global.

## 5. Real-time dua irama

- Harga: rute ringan `/nama/px?c=SYM` yang mem-proxy ticker bursa dengan cache server **1 detik**,
dipoll frontend tiap **1 detik**. Jangan tarik seluruh payload analisa tiap detik.
- Analisa berat (candle + indikator): proses PM2 loop **8–10 detik** menulis JSON, frontend poll **5 detik**.
- Cache di handler disimpan sebagai atribut instance (`self._pxcache = {k, t, …}`) dan divalidasi
`(kode koin, umur)`; tanpa kunci koin, ganti koin tetap menampilkan harga koin lama.

## 6. Verifikasi tanpa melihat gambar

1. `node --check` pada isi `<script>` (ekstrak dengan regex) — menangkap `SyntaxError` yang membuat
seluruh halaman kosong meski HTTP 200.
2. Hitung id yang dipakai JS vs id di HTML; selisih harus 0.
3. **Buktikan canvas benar-benar menggambar** dengan sampling piksel:

```js
const d = ctx.getImageData(0,0,cv.width,cv.height).data; let n=0; const warna={};
for (let i=0;i<d.length;i+=4*97){ const r=d[i],g=d[i+1],b=d[i+2];
  if(!(r<20&&g<30&&b<50)){ n++; const k=r+','+g+','+b; warna[k]=(warna[k]||0)+1; } }
```

Warna dominan harus cocok dengan palet (kuning EMA20, merah/hijau candle, hijau zona).
Canvas kosong tetap mengembalikan HTTP 200 — hanya uji piksel yang membedakan.
4. **Runtime.evaluate punya batas ~5 detik**: loop `for{…await sleep(1000)…}` di dalam satu `js()`
akan timeout. Sampling dari Python (beberapa `js()` terpisah + `time.sleep`) untuk mengukur pergerakan harga.
5. Ambil `capture_screenshot()` dan kirim path-nya ke operator sebagai bukti; jangan mengandalkan deskripsi.

## 7. Jebakan yang sudah memakan waktu

- **Deklarasi `const` ganda saat menambal JS** → `SyntaxError: Identifier 'z' has already been declared`,
halaman kosong total. Setiap tambalan JS: `node --check` dulu, baru restart panel.
- **Rute panel induk bertabrakan**: `/BENTUK` (huruf besar) dan `/bentuk` harus didaftarkan keduanya;
path bersaudara (`/BENTUK/data`, `/BENTUK/data_btc`) dicek dengan `grep -n 'u.path'` sebelum menambah.
- **Menambah blok kedua**: bungkus markup dalam fungsi `kartu(cfg)` dan JS dalam `BUKL`/`S` per prefix id
(`px-a`, `px-b`), bukan menyalin 200 baris HTML — salinan manual selalu meninggalkan satu id yang tidak cocok.
- **Narasi harus mengikuti sisi**: untuk SHORT tulis "zona jual ideal … batalkan bila tembus ke atas",
bukan kalimat long. Narasi yang salah sisi membuat analisa terbaca tidak konsisten dengan angkanya.
- **Handler yang dipasang sebelum markup ada = semua tombol mati, tanpa error apa pun.** Pola yang mematikan:
`document.querySelectorAll(".tools button").forEach(...)` dijalankan saat parse, sedangkan kartu dirakit
belakangan dengan `innerHTML = kartu(cfg)` — saat query berjalan, tombolnya belum ada, jadi nol handler terpasang.
Gejalanya menipu: HTTP 200, `errs: 0`, tombol tampil rapi, tapi tidak satu pun bereaksi (semua blok, bukan hanya blok kedua).
Perbaikan: **event delegation** di `document` (`ev.target.closest(".tools button")` lalu baca `dataset.b`/`dataset.act`),
atau pasang handler setelah `innerHTML` selesai. Verifikasi dengan klik programatik + baca perubahan state:
`document.querySelector('.tools button[data-act="zo"][data-b="b"]').click()` lalu pastikan penghitung candle naik
(150 → 200) dan blok lain tidak ikut berubah. Tombol yang “ada” bukan bukti tombol yang “bekerja”.
