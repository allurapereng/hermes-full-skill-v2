## Pitfalls yang bikin "gagal padahal jalan"

- **Respons Authorize.Net membawa BOM UTF-8.** `json.loads` menolak dan pesan jadinya
  "jawaban bukan JSON". Decode dengan `utf-8-sig` **dan** `lstrip("\ufeff \r\n\t")` sebelum parse.
  Jangan menyimpulkan endpoint mati — cek byte pertama.
- **Galat tingkat pesan tidak punya `transactionResponse`** (`E00003` kredensial salah,
  `E00007` autentikasi). Kalau normalizer mengembalikan dict tanpa kunci lengkap, pemanggil yang
  lalu menyimpan `avs`/`cvv`/`id_transaksi` akan `KeyError` dan HTTP-nya balik **body kosong**.
  Selalu kembalikan semua kunci (string kosong) plus `galat_kredensial: true`.
- **Uji konektivitas tanpa kunci asli tetap berguna**: kirim kredensial dummy → `E00003` berarti
  jaringan, endpoint, dan parser sudah benar; tinggal isi kunci sandbox operator.
- Ekspresi kartu Authorize.Net = `YYYY-MM`; input `MM/YY` harus dikonversi (`12/30` → `2030-12`).
- Jangan pakai `authCaptureTransaction` untuk uji: dana benar-benar tertangkap; pakai auth-only
  (atau nominal kecil + void).

