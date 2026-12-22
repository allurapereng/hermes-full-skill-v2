# ADX/DMI + MFI untuk pemilihan long/short

Dua indikator pelengkap skor entry: ADX/DMI mengukur **kekuatan tren** (menyaring sideways), MFI mengukur **momentum berbobot volume** (lebih tahan tipuan daripada RSI). Keduanya dihitung dari klines yang sudah ada — tanpa request tambahan.

## Rumus yang dipakai

**ADX/DMI(14), Wilder smoothing**
```python
def adx_dmi(cs, n=14):
    if len(cs) < n * 3: return None
    trs, pdm, ndm = [], [], []
    for i in range(1, len(cs)):
        h, l, pc = cs[i][2], cs[i][3], cs[i-1][4]
        trs.append(max(h-l, abs(h-pc), abs(l-pc)))
        up, dn = h - cs[i-1][2], cs[i-1][3] - l
        pdm.append(up if (up > dn and up > 0) else 0.0)
        ndm.append(dn if (dn > up and dn > 0) else 0.0)
    def w(v):                      # Wilder: sum awal, lalu MA bertingkat
        out = [sum(v[:n])]
        for x in v[n:]: out.append(out[-1] - out[-1]/n + x)
        return out
    atr_w, pw, nw = w(trs), w(pdm), w(ndm)
    dxs, pdis, ndis = [], [], []
    for a, p_, n_ in zip(atr_w, pw, nw):
        if a <= 0: continue
        pdi, ndi = 100*p_/a, 100*n_/a
        pdis.append(pdi); ndis.append(ndi)
        dxs.append(100*abs(pdi-ndi)/(pdi+ndi) if (pdi+ndi) > 0 else 0)
    if len(dxs) < n: return None
    adx = sum(dxs[:n])/n
    for x in dxs[n:]: adx = (adx*(n-1) + x)/n
    return {"adx": round(adx,1), "di_plus": round(pdis[-1],1), "di_minus": round(ndis[-1],1)}
```

**MFI(14)** — typical price × volume, bandingkan dengan candle sebelumnya:
```python
def mfi(cs, n=14):
    if len(cs) < n+1: return None
    pos_f = neg_f = 0.0
    for i in range(len(cs)-n, len(cs)):
        tp = (cs[i][2]+cs[i][3]+cs[i][4])/3
        tp_prev = (cs[i-1][2]+cs[i-1][3]+cs[i-1][4])/3
        flow = tp*cs[i][5]
        if tp > tp_prev: pos_f += flow
        elif tp < tp_prev: neg_f += flow
    if pos_f + neg_f == 0: return 50.0
    return round(100*pos_f/(pos_f+neg_f), 1)
```

## Ambang dan pemakaian

| Kondisi | Tindakan |
|---|---|
| `ADX < 18` | **Tolak semua entry** (hard filter) — pasar sideways, ini sumber time-stop beruntun |
| `ADX 18–25` | +3 poin, tren sedang |
| `ADX ≥ 25` dan DI searah | +8 poin, tren kuat |
| SHORT + `MFI ≥ 70` | +7 poin (jenuh beli) |
| LONG + `MFI ≤ 30` | +7 poin (jenuh jual) |
| `MFI` ekstrem **di semua koin** | Bukan sinyal entry: pasar kelelahan satu sisi; tunggu pembalikan |

ADX **tidak punya arah** — arah selalu dari DI+/DI−, bukan dari tinggi-rendahnya ADX. ADX tinggi + DI− dominan = turun kuat; ADX tinggi + DI+ dominan = naik kuat; ADX rendah = jangan trading sama sekali.

## Pemasangan di mesin ini

1. **Screener semua koin** (`panel/futures_scan.py`): hitung `adx_dmi(c4)` dan `mfi(c4)` di `skor_koin`, masukkan field `adx`, `di_plus`, `di_minus`, `mfi` ke dict kandidat. Ambil dari klines 4H yang sudah ditarik.
2. **Skor engine** (`auto_uji.py::skor_entry`): tambah blok ADX/MFI **setelah** `mv` dihitung, dan hard filter `ADX < 18` di `kandidat()`. Naikkan ambang skor (65 → 72) setiap menambah ~15 poin, kalau tidak ambang lama berubah arti.
3. **BTC per TF** (`panel/multi_tf.py::analyze`): simpan ke `indicators.adx/di_plus/di_minus/mfi`; `live_engine` memuat `multi_tf` saat restart sehingga file `trade_tf.json` ikut terisi.
4. **Panel**: kolom `ADX` (dengan DI+/DI− kecil di bawahnya) dan `MFI` di tabel rekomendasi; baris `tf-ind` pada kartu timeframe BTC. Menambah kolom berarti menambah `<td>` di render **dan** menyesuaikan `colspan` baris kosong.

## Jebakan

- `adx_dmi` butuh ≥42 candle; kalau `len(cs)` kurang, kembalikan `None` dan skor harus menganggapnya netral — jangan `0` (itu terbaca sebagai ADX nol = sideways).
- Setelah menambah komponen skor, panggil `skor_entry` langsung terhadap `trade_futures.json` nyata sebelum restart; error di fungsi ini membuat daftar kandidat kosong tanpa log.
- Jangan pakai MFI sebagai pemicu tunggal: MFI rendah berhari-hari bisa berarti tren turun sehat, bukan reversal.
- Kalau `trade_tf.json` menampilkan `adx: None` padahal kode sudah dipatch, proses `trade-live` masih memegang modul lama — restart `trade-live`, bukan hanya `anazmedia`.
