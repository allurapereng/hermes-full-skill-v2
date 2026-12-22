## 5. Eksekusi: setiap posisi WAJIB punya SL/TP di bursa
- SL/TP lewat Algo Order API; detail perintah, cache filters, dan penanganan `-2021`/`-2019` ada di `references/eksekusi-binance.md`.
- **Batas kewenangan (WAJIB dibedakan):** posisi yang **dibuka mesin/agen** boleh ditutup agen bila SL/TP gagal terpasang
  (posisi telanjang = bahaya). Posisi yang **dibuka operator sendiri** hanya boleh **dipantau + dilaporkan** — dilarang menutup,
  mengubah qty, mengubah leverage, atau membatalkan SL/TP tanpa perintah eksplisit. Menutup posisi operator "demi keamanan"
  tetap pelanggaran mandat dan membuat operator kehilangan kendali atas uangnya; tulis risiko dalam $ lalu biarkan dia memutuskan.
  Saklar penegas: berkas `PANTAU-SAJA` di direktori kerja mesin — ada = mode baca-saja.
- Setelah entry, verifikasi `openAlgoOrders`: harus ada pasangan STOP_MARKET + TAKE_PROFIT_MARKET dengan qty sama.
- Auto-heal tidak boleh mengarang level: baca SL/TP asli dari ledger entry. Auto-heal yang memakai persentase sendiri pernah menimpa SL puncak jadi 1,3%.
- **Setelah posisi tertutup, algo SL/TP-nya tertinggal sebagai order yatim.** Saat `positionRisk` kosong, bandingkan
  `openAlgoOrders` dengan daftar posisi hidup lalu `DELETE /fapi/v1/algoOrder {algoId}` untuk simbol tanpa posisi.
  Order yatim tidak berbahaya (reduceOnly gagal trigger) tapi mengotori panel dan membuat verifikasi berikutnya ragu.
- **TP terlalu dekat ditolak `-2021`**; naikkan bertahap (×1,0 → 1,5 → 2,5 → 4,0 dari jarak) sampai bursa menerima —
  jangan biarkan posisi tanpa TP karena percobaan pertama gagal.

