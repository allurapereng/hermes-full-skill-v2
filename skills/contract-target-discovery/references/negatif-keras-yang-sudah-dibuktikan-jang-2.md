# lanjutan

- **"Tidak ada `onlyRole`" BUKAN celah otorisasi.** Otorisasi bisa dipindah ke key yang memuat `msg.sender` di dalam preimage (mis. `keccak256(abi.encode(TAG, assetOut, msg.sender, assetIn))`) dan hanya bisa ditulis role admin: pemanggil tanpa key revert `RateLimits/zero-maxAmount` sebelum satu token bergerak. Sebelum menulis temuan "fungsi pemindah dana tanpa penjaga", buktikan pemanggil acak benar-benar sampai ke transfer — dan periksa `docs/SECURITY.md` + suite test repo: sering desain itu memang didokumentasikan sebagai "permissioned through the rate-limit key".
- **Kendali level IMPLEMENTASI = kendali tanpa isi.** `initialize(address)` yang masih terbuka pada kontrak implementasi (walau `owner()` proxy sudah terisi) memang membuat `owner()` implementasi jadi kita — tapi storage proxy tidak ikut berubah dan implementasi biasanya tidak memegang saldo. Catat sebagai observasi, jangan sebagai temuan bernilai.
- **Argumen alamat untuk `claimFeesFor(address,uint256,uint256)` belum bisa ditebak dari kontraknya sendiri** — `pool()`/`token0()`/`token()` tidak ada di kontrak pemungut, jadi menebak lewat resolver lokal hanya menghasilkan `NotPool` berulang; butuh pemetaan pool manual sebelum dicoba lagi.


