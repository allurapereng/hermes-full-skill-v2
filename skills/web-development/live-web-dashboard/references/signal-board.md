# Signal board: kartu keputusan berwarna + notifikasi perubahan-saja

Kelas: halaman yang menampilkan N instrumen dengan arah (LONG/SHORT), keyakinan, dan level eksekusi, diperbarui berkala,
dan mengirim notifikasi hanya ketika rekomendasinya berubah.

## Kontrak payload (ditulis proses PM2, bukan oleh handler HTTP)
```json
{
  "ts": "2026-11-18T19:19:33Z",
  "sumber": "OKX perpetual (harga = Binance)",
  "catatan": "SL 1,3×ATR · TP1 1,1×ATR · TP2 2,2×ATR · keyakinan dikalibrasi maks 68%",
  "daftar": [
    {
      "koin": "BTC", "arah": "short", "keyakinan": 63.3, "skor": -62.0, "harga": 62815.6,
      "zona": [62844.6, 62946.3], "sl": 63193.1, "tp1": 62496.2, "tp2": 62176.8,
      "rr1": 0.85, "rr2": 1.69, "atr_pct": 0.46,
      "indikator": {"rsi": 35.5, "adx": 14.9, "mfi": 33.2, "bb_pctb": -0.11,
                    "vwap": 64386.0, "poc": 64120.0, "divergence": 0,
                    "supertrend": -1, "ichimoku": "bawah", "squeeze": false,
                    "komp_1h": -100, "komp_4h": -70},
      "alasan": ["EMA20/50 bearish", "harga di bawah VWAP (64386)", "BB %B -0.11", "..."]
    }
  ]
}
```
Aturan kontrak:
- `arah` selalu `long`/`short` (huruf kecil) — frontend memakai nilai ini langsung sebagai class CSS.
- Semua harga untuk instrumen sama memakai presisi adaptif (`float(f"{x:.6g}")`), jangan `round(x, 1)`.
- `keyakinan` sudah **dikalibrasi** (dibatasi akurasi backtest + margin); jangan tampilkan skor mentah sebagai "keyakinan".
- Urutan `daftar` = prioritas (instrumen acuan pasar selalu nomor 1).

## Susunan kartu
```html
<div class="kartu long">                      <!-- atau .short -->
  <div class="rr">skor -62</div>
  <div class="koin"><div class="nama">🟩 MMT</div><div class="arah">LONG</div></div>
  <div class="harga">0,2485</div>
  <div class="yak">keyakinan 68% · komposit 1H 70 / 4H 100</div>
  <div class="bar"><i style="width:68%"></i></div>
  <div class="lvl">
    <div>ZONA ENTRY<b>0,24305</b><b>0,24729</b></div>
    <div class="sl">STOP LOSS<b>0,23275</b><b>4,88% ATR</b></div>
    <div class="tp">TARGET 1<b>0,26183</b><b>RR 0,85</b></div>
    <div class="tp">TARGET 2<b>0,27516</b><b>RR 1,69</b></div>
  </div>
  <ul class="alasan"><li>...</li></ul>
</div>
```
CSS kunci:
```css
.kartu{border-left:6px solid var(--line)}
.kartu.long{border-left-color:#22c55e;box-shadow:0 0 0 1px rgba(34,197,94,.18) inset}
.kartu.short{border-left-color:#ef4444;box-shadow:0 0 0 1px rgba(239,68,68,.18) inset}
.long .arah{background:rgba(34,197,94,.16);color:#22c55e;border:1px solid rgba(34,197,94,.45)}
.short .arah{background:rgba(239,68,68,.16);color:#ef4444;border:1px solid rgba(239,68,68,.45)}
.lvl{display:grid;grid-template-columns:1fr 1fr;gap:7px}
.lvl .sl b{color:#ef4444}  .lvl .tp b{color:#22c55e}
```
Grid kartu: `grid-template-columns:1fr 1fr` di desktop, 1 kolom ≤760 px.

## Notifikasi perubahan-saja
```python
sig = {d["koin"]: (d["arah"], round(d["keyakinan"])) for d in daftar}
baru = [k for k in sig if k not in terakhir or terakhir[k][0] != sig[k][0]]
if baru:
    kirim(...)          # hanya koin baru / arah berbalik
terakhir = sig
```
- Jangan kirim bila hanya `keyakinan` bergeser 1–2 poin; itu bukan perubahan keputusan.
- Kirim satu pesan ringkasan berisi SEMUA instrumen (bukan satu pesan per koin).
- Sediakan saklar berkas (`SINYAL-STOP`) agar bisa dihentikan tanpa mematikan PM2 lain.

## Mode satu-kali untuk verifikasi
```python
if "--sekali" in sys.argv:
    for d in daftar:
        print(d["koin"], d["arah"], d["keyakinan"], d["zona"], d["sl"], d["tp1"], d["tp2"])
    break
```
Tanpa mode ini, verifikasi payload harus menunggu satu siklus penuh atau mematikan loop produksi — keduanya buruk.

## Verifikasi (bukan hanya 200 OK)
```javascript
[...document.querySelectorAll('.kartu')].map(c => ({
  kelas: c.className,
  border: getComputedStyle(c).borderLeftColor,   // harus rgb(34,197,94) / rgb(239,68,68)
  arah: c.querySelector('.arah').textContent.trim(),
  level: [...c.querySelectorAll('.lvl div')].map(d => d.textContent.replace(/\s+/g,' ').trim())
}))
```
Cek terakhir: jumlah kartu === jumlah instrumen di payload, `window.__errs` kosong, lalu `capture_screenshot()`.
Jangan menyatakan selesai dari `curl 200` saja — warna dan level diuji dari computed style + screenshot.
