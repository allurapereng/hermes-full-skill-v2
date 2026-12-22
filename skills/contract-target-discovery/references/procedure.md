## Procedure

1. **Pilih sumber target yang benar**: dataset (deployment terbaru) hanya berguna untuk menyapu VOLUME; kontrak
   baru mayoritas kosong/proxy tanpa saldo. Untuk yang berpeluang berisi dana, pakai **mode blok**: ambil `tx.to`
   ber-`value` dari N blok terakhir (`eth_getBlockByNumber` dengan transaksi penuh), dedup. Saldo diperiksa dulu,
   kode `<80` byte dibuang (EOA).
2. Cek saldo native paralel (`eth_getBalance`, 12-16 worker, ambang ≥0,0003 native). Saldo 0 → buang.
3. **Bila kode = proxy** (`eth_getCode` cocok pola delegasi / slot EIP-1967 terisi): resolusi implementasi
   (`eth_getStorageAt` slot `0x360894…382bbc`) lalu periksa sumber **implementasi**, bukan proxy.
4. Deteksi fungsi uang tanpa penjaga: `withdraw|claim|sweep|rescue|collect|emergencyWithdraw|harvest|withdrawAll|drain|take`
   yang TIDAK memuat `onlyOwner/onlyRole/auth/hasRole/require(msg.sender)` dan badannya memakai `msg.sender`
   sebagai penerima. `selfdestruct(payable(msg.sender))` dihitung sendiri.
   **Presisi wajib:** fungsi harus benar-benar bisa dipanggil dari luar (`external`/`public`) dan bukan
   `internal|private|view|pure`; nama berawalan `_` dibuang. Tanpa saringan ini, fungsi internal seperti
   `_collectSrcERC20In` dan `_claim` memenuhi laporan dan menyembunyikan kandidat asli.
5. Kandidat yang masih butuh argumen (`uint` jumlah, `address` tujuan) **jangan dibuang** — tandai `perlu-argumen` dan
   turunkan nilainya dari state (`balanceOf(kontrak)`, `totalAssets()`); hanya fungsi berparameter `address`
   tujuan yang ditandai tidak-bisa-kosong.
6. **Bukti kendali tanpa gas**: baca slot admin EIP-1967 `0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103`;
   bila `0x0` proxy TANPA PEMILIK → panggil `upgradeTo(impl)` (`0x3659cfe6` + impl 32-byte) lewat `eth_call`
   dengan `from` = wallet kita. Diterima = kendali terbukti. Juga probe `owner()` (`0x8da5cb5b`) / `getOwner()`
   (`0x893d20e8`) = `0x0` sebagai penanda tanpa pemilik. Selalu lewat `scripts/uji_kendali.py`.
7. Susun calldata (`selector` + argumen) dan **estimasi gas**; simpan ke ledger kandidat.
8. Eksekusi hanya bila saldo gas wallet kita cukup di rantai itu; kalau tidak, tulis calldata siap-tempel.

