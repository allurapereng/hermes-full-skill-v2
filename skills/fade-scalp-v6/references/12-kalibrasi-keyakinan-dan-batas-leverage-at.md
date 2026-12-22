## 12. Kalibrasi keyakinan dan batas leverage (aturan keras)
- **Keyakinan yang ditampilkan tidak boleh melebihi akurasi terukur + 3 poin.** Contoh: backtest 1H BTC 64,7% → cap 67,7%;
  ASTER 61,4% → cap 64,4%. Angka keyakinan yang lebih tinggi dari akurasi adalah klaim palsu yang membuat operator masuk
  dengan ukuran/leverage berlebihan — ini pernah menghabiskan 92% saldo.
- **Leverage maksimum 20×.** Permintaan/posisi di atas itu wajib ditolak atau dilaporkan sebagai pelanggaran dengan hitungan:
  `notional = qty × harga`, `SL% harga × notional = kerugian $`, lalu bandingkan dengan saldo. Contoh nyata: lev 106–150×
  membuat SL 0,35% = kerugian $12 dari saldo $30 (39% akun) sementara ATR BTC 0,28–0,4% per candle → SL berada **di dalam noise**.
- **SL wajib ≥ 1,4–1,5× ATR timeframe entry.** Kalau tidak muat, jangan entry — pilih koin ber-ATR lebih kecil, bukan
  mempersempit SL. Dasar terukur: pada 51 trade nyata, SL **1,0×ATR** kena **26×** tanpa satu pun menang (−$226,64),
  sedangkan SL 1,4×ATR bertahan; SL di dalam ATR = SL di dalam noise, bukan salah arah.
- Setiap saran entry wajib memuat tiga angka dalam dolar: risiko (SL), target (TP), dan % saldo yang dipertaruhkan.

