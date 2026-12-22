## 10. Menyusun daftar kandidat saat operator minta "kasih N koin layak short/long + alasannya"

1. **Saring kelayakan eksekusi DULU, baru skor.** Akun berjalan di Binance Futures; koin yang hanya ada di bursa
   sumber analisa (OKX) tidak bisa ditembak. Cocokkan `BASE + "USDT"` dengan daftar simbol Binance sebelum masuk peringkat.
2. **Tulis yang dikecualikan + alasannya** (tidak ada di Binance · ATR > batas · sudah turun/naik terlalu dalam ·
   ADX terlalu lemah). Daftar tanpa pengecualian membuat operator mempertanyakan koin yang skornya lebih tinggi.
3. **Tiap kandidat wajib membawa angka eksekusi**, bukan hanya skor: candle OHLC, `close_pos`, slope EMA60, ATR%,
   RSI/ADX/MFI, jarak ke high10/low10, lalu entry · SL · TP dalam harga.
4. **Urutkan dari kepatuhan aturan, bukan skor mentah.** Kandidat yang melanggar satu syarat wajib (mis. ATR > 0,58%)
   ditaruh terakhir dengan label pelanggarannya, walau skornya tertinggi.
5. **Jangan menyimpulkan arah dari satu TF.** Sertakan komposit BTC 5M+15M sebagai konteks; bila bias BTC melawan
   pola candle, pola candle menang untuk sisi, BTC hanya bonus skor.
6. **Operator memerintahkan buka posisi sementara filter menolak (pasar volume-tipis) → kerjakan, tapi tandai sebagai
   keputusan sadar.** Ambil kandidat dengan STRUKTUR terbaik (ADX tinggi + harga di tepi range yang benar + ATR sehat),
   tulis di laporan bahwa syarat volume dilonggarkan beserta angkanya (mis. `vol_rel 0,0–0,2×` padahal syarat 0,70×),
   dan sebut konsekuensinya: di pasar tipis SL lebih mudah kena wick. Jangan menyembunyikan pelonggaran itu — laporan
   pertama yang menyebut "ditolak filter" lalu tiba-tiba membuka posisi tanpa penjelasan membuat operator kehilangan
   kepercayaan pada angka berikutnya.
   **Teknik kerjanya: jangan mengarang angka — buat skrip mandiri yang memakai `analisa()` mesin dengan gerbang
   dilonggarkan lewat injeksi source.** `inspect.getsource(s5.analisa)` → `replace('and pos100 > 40.0','and False')`
   (matikan HANYA gerbang lokasi) + longgarkan ambang secara eksplisit ber-komentar (vol ≥0,25× · ADX ≥19 · ATR ≤1,6%)
   → ranking arah bias → buka N teratas dengan menulis posisi langsung ke `paper_state.json` secara atomik
   (tmp+rename) memakai bentuk dict yang sama dengan `buka()` — tanpa restart proses (mesin memuat ulang state tiap
   siklus). Keyakinan/kualitas/SL/TP tetap dari rumus asli; tiap posisi diberi label `BYPASS-PERINTAH-OPERATOR`
   supaya jejak audit jelas. Verifikasi lewat log mesin (`posisi N · equity ...`) dan file state SETELAH satu siklus
   penuh, bukan segera setelah tulis.
