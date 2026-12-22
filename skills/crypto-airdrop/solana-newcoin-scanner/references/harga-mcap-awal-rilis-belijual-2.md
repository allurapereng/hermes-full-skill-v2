## Harga/mcap awal rilis (belijual)

- **Jangan** pakai snapshot pertama sendiri sebagai “harga awal” — snapshot baru ada setelah scanner
  melihat koin, jadi bisa sudah naik 10x.
- Cara benar tanpa indexer: Dexscreener `priceChange.h24` untuk pool berumur **< 24 jam** = perubahan
  **sejak pool dibuat**, jadi `mcap_rilis = mcap_kini / (1 + h24/100)`. Untuk pool > 24 jam rumus ini
  tidak berlaku → jatuh ke snapshot pertama dan **tulis sumbernya di UI**.
- Konsistensi wajib: kalau “naik dari awal” memakai mcap Dexscreener, maka “mcap kini” dan level
  TP/SL juga harus memakai mcap Dexscreener (bukan close candle terakhir) — kalau tidak, muncul
  angka mustahil seperti mcap $111K tapi “−95,6% dari awal $38K”.

