# 1. Arah dari TF besar, pemicu dari TF kecil (hasil backtest, bukan selera)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 1. Arah dari TF besar, pemicu dari TF kecil (hasil backtest, bukan selera)

- **[PERINTAH OPERATOR — MENANG ATAS ANGKA BACKTEST] Arah WAJIB dari TREN BTC 1M + 5M + 15M.** `bias_btc()` di `sinyal_5.py` menghitung skor tiap TF (EMA13/35 ±30 · harga vs EMA13 ±20 · MACD hist ±15 · RSI ±10 · EMA20/50 ±10 · slope EMA13 ±8); skor ≥ +5 = LONG, ≤ −5 = SHORT, selain itu DATAR. Bias diputuskan fungsi `pilih_bias(b1, b5, b15)` di `sinyal_5.py`, **acuan utama 1M + 5M, 15M cadangan**: 1M & 5M searah → arah itu (walau 15M datar/melawan) · salah satu jelas & lainnya datar → yang jelas (5M menang) · 1M lawan 5M → ikut 15M bila jelas, kalau 15M datar → ikut 5M · **1M & 5M dua-duanya datar → ikut 15M; kalau 15M datar juga → TIDAK ADA ENTRY** (`paper_sinyal.py` melewati siklus saat bias datar). Semua entry koin maupun eksekusi wajib searah — “kalau 5 menit sudah long, ikut long; kalau short, ikut short; jangan lawan arah”.
- **1H bukan lagi pengunci arah.** Dulu `if (k1h > 0) != (arah == "long"): tolak`, sekarang hanya penalti kualitas 3 poin (`lawan_1h`). Arah sepenuhnya dari 1M/5M/15M; 1H/4H tinggal konteks.
- **Tabel keputusan arah diekstrak jadi fungsi MURNI dan diuji seluruh kombinasinya.** `pilih_bias(b1, b5, b15)` menerima tiga label (`long`/`short`/`datar`) dan mengembalikan `(bias, sebab)` tanpa menyentuh jaringan, jadi 27 kombinasi bisa diuji dalam satu perintah — termasuk yang tidak muncul hari itu (`long,long,datar` → ikut acuan 1M+5M · `long,short,datar` → ikut 5M · `datar,datar,datar` → DATAR/tidak entry). Membuktikan tabel keputusan lewat data pasar yang kebetulan sedang berjalan meninggalkan tepat kombinasi yang paling sering salah; pesan `sebab` juga dipakai di panel, jadi ia ikut teruji.
- **Bukti arah kedua: JARAK DARI PUNCAK (ATH jendela) — label TF saja tidak cukup.** Produsen analisa menulis
  `range.dari_puncak_pct = (harga − high jendela)/high jendela × 100` dan `range.dari_dasar_pct` per TF (jendela =
  semua candle yang ditarik, mis. 400), lalu menggabungkannya di payload konfluence. Aturan tekanan:
  **1M & 5M turun ≥ 0,30% dari puncaknya → TEKANAN JUAL (dukung SHORT)** · **1M & 5M naik ≥ 0,30% dari dasar →
  TEKANAN BELI (dukung LONG)** · selain itu "belum ada tekanan jelas". Kartu tren wajib mencetak angkanya
  (`jarak dari puncak (ATH jendela): 1M −2,5% · 5M −4,4% · 15M −4,4% → TEKANAN JUAL, dukung SHORT`) dan kartu TF
  menambah `turun x,xx% dari puncak TF` serta `+y,yy% dari dasar`. Alasan: label `side` per TF dan skor mesin sinyal
  bisa berbeda ambang, jadi saat harga jatuh jauh dari puncak operator menuntut angka itu disebut eksplisit sebagai
  bukti SHORT — panel yang hanya menampilkan kata "datar/short" dianggap tidak mengecek apa pun.- **Panel `#tfcard` wajib menampilkan tren 3 TF itu.** `multi_tf.py` menulis `confluence.{tren_1m,tren_5m,tren_15m,bias_wajib,bias_sebab,bias_searah_tf,bias_aturan,bias_sumber}`; blok `#tf-tren` (chip 1M/5M/15M + pill BIAS WAJIB) membacanya. `bias_sumber` memakai `sinyal.json` bila masih segar (<5 menit) supaya angka panel **identik** dengan yang dipakai mesin entry — dua perhitungan berbeda dengan ambang berbeda pernah membuat panel bilang `1M SHORT` sementara mesin bilang `1M datar`; satu sumber kebenaran menghapus kebingungan itu.
- **Bias wajib dihitung dari klines BTC mentah (`bias_btc()` membaca BTC-USDT-SWAP sendiri), BUKAN dari hasil
  analisa koin BTC.** Kalau BTC kebetulan gagal filter entry (ATR terlalu besar, volume tipis, ADX lemah), arah
  seluruh pasar tidak boleh ikut hilang: memakai `analisa(BTC)['arah']` sebagai bias membuat siklus mati dengan
  `KeyError: 'arah'` begitu BTC tersaring, dan daftar sinyal kosong tanpa penjelasan. BTC gagal filter = BTC tidak
  masuk daftar kandidat, bukan berarti tidak ada bias.
- Cadangan analitis (bukan pengganti aturan di atas): pada TP 0,5% vs SL 0,8% (impas WR **61,5%**), sinyal 15M per-koin hanya 50,9% (BTC) / 58,9% (ASTER)
  sedangkan 1H 64,7% / 61,4%. Memakai 15M sebagai dasar arah = bertaruh di bawah titik impas.
- BTC 5M/15M tetap dipakai sebagai konteks/bonus skor (+10), bukan pengunci sisi.
- Format laporan arah wajib menyebut dasarnya: `SHORT · yak 76% · dasar 1H+4H · 3/4 TF searah · pemicu 15M short`.
  Arah tanpa dasar TF dan tanpa angka akurasi tidak boleh disodorkan sebagai kesimpulan.
- **Susunan filter yang terbukti menaikkan WR: EMA13/35 (arah utama) + 1H searah + ADX ≥ 22 + harga di sisi VWAP
  + VOLUME relatif ≥ 0,70× rata-rata 20 candle.** Terukur 52,5% → 58,4% (EMBAR+1H+ADX+VWAP) → **61,1%** setelah
  filter volume (12 koin, 900 sinyal). Filter volume yang menolong; filter “dekat EMA13” dan “RSI wajar” justru
  menurunkan WR (57,1% / 55,9%) — jangan dipakai.
- **Gerbang mesin paper v8 (setelah skor): KEY_MIN 52 · KUAL_MIN 50 · SATU ARAH semua posisi · 1 buka/siklus ·
  jeda 480 s.** KUAL_MIN dicek SEBELUM pemanggilan harga — gerbang murah yang ditaruh setelah fetch harga membayar
  kuota data untuk kandidat yang sudah pasti ditolak.
- **Dua pagar anti-entry-kejauhan:** `ATR 15M ≤ 1,4%` (supaya SL 1,3×ATR maksimum ~1,8% harga) dan
  `|harga/VWAP − 1| ≤ 2,5%` (tolak koin overextended yang rawan mean-revert).
- **Urutkan kandidat dengan skor kualitas, bukan skor mentah:** `ADX×0,6 + vol_rel×8 + bonus ATR ideal − 2×jarak VWAP`.
  Skor mentah bisa tinggi karena satu komponen; kualitas memaksa semua syarat ikut menilai.
  Tabel varian V0–V5 + cara menghitung EV per trade ada di `references/validasi-sinyal.md`; tabel EV tiap kombinasi
  SL/TP ada di `references/ev-sl-tp.md`. Jangan menambah filter baru tanpa mengukur variannya lebih dulu dengan
  SL/TP dan daftar koin yang sama.

