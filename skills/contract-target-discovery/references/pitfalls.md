## Pitfalls

- **Kontrak ber-`fallback` menelan semua selektor: `gasUsed ≈ 22.080` dan `logs` kosong.** Itu tanda "kosong", bukan temuan. Bukti sah hanya (a) log `Transfer` dengan penerima = wallet kita di receipt, atau (b) saldo **kita** naik sesudah blok. Saldo kontrak yang berubah TIDAK sah sebagai bukti — kontrak pool berubah tiap blok karena trader lain.
- Proxy mendominasi kontrak baru (SafeProxy dsb.) → tanpa resolusi implementasi hasilnya selalu 0 kandidat.
- `page=` di API listing Sourcify ditolak 400, `skip/offset/cursor/after` juga; volume besar hanya lewat dataset.
- Nama berkas dataset = rentang **id**, bukan tanggal → urutkan dengan `LastModified` dari listing S3.
- Kontrak baru mayoritas bersaldo 0; ambang terlalu tinggi (mis. 0,01) menyisakan nyaris nol target — turunkan, lalu saring di tahap fungsi.
- Saldo native kecil pun berarti bila ada ERC20 menumpuk: `eth_getBalance` **tidak** melihat token; cek `balanceOf` kontrak untuk token yang dikenal bila perlu.
- Fungsi tanpa penjaga ≠ otomatis bisa dipanggil: cek juga `require` di dalam badan (mis. `require(block.timestamp > end)`).
- Kandidat dari satu gelombang besar WAJIB diperiksa berurutan per kelas, bukan sekaligus: kontrak terkenal
  (WETH9 `withdraw`, Uniswap router) selalu muncul dan saldonya milik pengguna, bukan rampasan — tandai dan lanjut.
- `duckdb` harus ada di interpreter yang menjalankan skrip (bukan hanya di kernel): `python3 -m pip install duckdb`.
- **Baca saldo bisa balapan blok: delta NEGATIF maupun POSITIF palsu.** Baseline yang dibaca saat tx sebelumnya masih di mempool membuat tx lain terhitung milik kita — dua tx `sync()` sempat dilaporkan "BAYAR +2,326963 USDC" padahal saldo tetap. Aturan: baseline = MIN dua bacaan, delta = MIN dua bacaan sesudah jeda ~3 dtk, dan `BAYAR` hanya bila keduanya sepakat; jangan pakai `--async` lalu hitung langsung.
- **Sebuah alat bisa keluar tanpa suara karena ambang gasnya lebih tinggi dari saldo.** Ambang gas wajib di bawah saldo realistis (0,0008 ETH, bukan 0,0009) DAN cabang gagal harus mencetak alasannya; skrip yang `return` diam-diam terlihat "sudah jalan" padahal nol percobaan.

> lanjut: `references/pitfalls-2-2.md`
