# Mekanisme mesin yang wajib benar (paper/live)

## Mekanisme mesin yang wajib benar (paper/live)

- **Circuit breaker harus idempoten.** Breaker "N loss beruntun" yang hanya memeriksa N trade terakhir menyala ulang
  setiap siklus setelah jeda habis (trade terakhir masih loss) → bot terkunci di jeda abadi dan tampak "tidak mau
  entry". Simpan `breaker_at_n = len(trades)` saat menyala, dan syaratkan `breaker_at_n != len(trades)`.
- **Partial TP mengubah arti winrate.** TP1 50% + sisa = dua catatan trade untuk satu posisi. Simpan `fraksi` di tiap
  catatan, laporkan **dua** angka (per trade dan per posisi = group by `symbol`+`buka`), dan ambil keputusan strategi
  dari **per posisi**.
- **R dihitung dari risiko awal posisi** (`risk_usd` saat buka), bukan notional sisa setelah partial — kalau tidak,
  TP1 1R tercatat 0,45R dan rasio menang/kalah terlihat lebih buruk dari kenyataan.
- **SL persentase tetap terlalu sempit untuk alt volatil.** 1,0% harga = noise. Pakai SL struktural (swing ±0,5 ATR)
  dengan batas 0,8–2,0% dan fallback 1,3%.
- **Sizing berbasis risiko, dibatasi margin.** `margin = risiko/(SL%)`, clamp ke rentang margin yang diminta operator,
  lalu turunkan bila risiko > ~1,8% equity. Jangan biarkan SL lebar + margin maksimum = risiko 3× lipat.
- **Trail arm ≥ separuh jarak TP**, dan time-stop profit hanya untuk `r_now < 0,25R`. Trail rapat (0,22R/0,10R)
  memotong pemenang di +0,12R sehingga avg win < avg loss walau WR tinggi.

Resep angka + potongan kode (skor entry berarah, breaker idempoten, metrik per posisi):
`references/09-filter-arah-dan-mesin-paper.md`.

