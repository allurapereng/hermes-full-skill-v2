## Dua jebakan Authorize.Net yang bikin hasil uji menyesatkan

1. **`customer` dan `order` DITOLAK XSD** (E00003 "invalid child element"). Urutan sah di
   `transactionRequest`: `transactionType → amount → payment → billTo → shipTo → customerIP →
   transactionSettings`. Jangan kirim `customer`/`order`; email penagihan tidak diperlukan.
2. **`isTestMode` akun bisa `false`.** Cek dengan `getMerchantDetailsRequest`. Kalau false,
   transaksi menembak prosesor: kartu uji yang seharusnya APPROVED dijawab `2` (declined)
   atau `4` (held for review) — persis yang terjadi sebelum ini diperbaiki.
   Solusi tanpa login: kirim `transactionSettings.setting = [{settingName:"testRequest",
   settingValue:"true"}]`. Hasil setelah itu: `4007000000027` → `1` approved,
   `4222222222222` → `2` declined, `5424000000000015` → `1`.
   **Konsekuensi:** mode simulasi mengembalikan `avsResultCode=P` dan `cvvResultCode` kosong
   (tidak diproses), jadi AVS/CVV TIDAK bisa diuji lewat jalur ini. Untuk AVS/CVV nyata,
   Test Mode harus dinyalakan di Merchant Interface (butuh login pemilik akun).
3. `getMerchantDetailsRequest` juga menampilkan `merchantName`, `contactDetails`, `gatewayId` —
   pakai ini untuk memastikan kredensial yang ditempel memang milik akun operator.

