# Model Health Audit & Combo Rebuild (9router)

Trigger: operator minta "test semua provider/model satu-satu, buang yang mati, bikin combo berisi yang hidup".
Auth flow + cookie jar: lihat SKILL.md ("Auth Flow").

## Procedure

1. **Login** → cookie jar `/tmp/9r_cookies.txt`, pakai `-b` di semua panggilan berikutnya.
2. **Tarik katalog LIVE per koneksi**: `GET /api/providers/{connectionId}/models` untuk tiap koneksi dari `GET /api/providers`.
   Jangan andalkan `GET /api/models` saja — itu cuma model yang sudah terdaftar di combo/katalog internal, bisa beda dari yang upstream benar-benar layani.
3. **Dump kombinasi yang ada**: `GET /api/combos` + `GET /api/settings` (strategi ada di `settings.comboStrategies`, bukan di objek combo).
4. **Test harness**: `POST /v1/chat/completions` dengan DUA header sekaligus — `Cookie: auth_token=<jwt>` DAN `Authorization: Bearer <key>`.
   Key diambil dari tabel SQLite `apiKeys` kolom `key` (baca via `python3 -c "import sqlite3..."`, binary `sqlite3` biasa tidak ada di PATH).
   Kenapa dua-duanya: middleware menolak request polos (401), dan klien tanpa header kustom kadang resolve ke `::1` sehingga aturan peer-auth lokal tidak cocok.
   Prompt kecil (`"Sebutkan ibukota Indonesia. Jawab 1 kata."`), `stream:false`, `max_tokens` besar (1500–2500).
5. **Klasifikasi hasil** (jangan vonis dari satu sinyal):

   | Hasil | Arti | Tindakan |
   |---|---|---|
   | 200 + konten | hidup | masukkan ke pool |
   | 200 + konten kosong, `finish_reason=length`, `reasoning_tokens` ≈ budget | reasoning habiskan seluruh budget | **bukan mati** — retest dengan `max_tokens` lebih besar |
   | 403 "Model not permitted" | key tidak punya akses model itu | mati untuk key ini, jangan di-retry |
   | 401 | key invalid/expired | provider mati → ganti kredensial |
   | 402 `payment_required` | gateway butuh tagihan | provider mati |
   | 502 / timeout | transient | retest sekali |
   | gagal ~0 detik (instan) | proxy/gateway LOKAL yang mati, bukan upstream | cek port/proses dulu |
6. **Agregasi**: dedupe per model — status AKHIR yang menang, dan satu saja OK berarti HIDUP. Jangan menumpuk hasil round mentah, model bisa muncul di dua daftar sekaligus (gagal di round 1, lolos di round 2).
7. **Rebuild combo**: sisihkan yang mati, urutkan yang cepat/stabil di depan dan model reasoning di BELAKANG (urutan list = urutan fallback), pad sampai panjang minimum (~6), lalu `PATCH /api/settings` set `comboStrategies` tiap combo ke `fallback`.
8. **Prune provider mati**: WAJIB cek dulu `GET /api/combos` tidak ada yang menyebut `prefix/` provider itu — kalau masih ada, combo itu patah diam-diam. Baru `DELETE /api/providers/{id}`.
9. **Verifikasi**: 1 request per combo, baca `response.model` untuk memastikan model yang benar-benar menjawab.

## Pitfalls

- **HTTP 200 dengan konten kosong ≠ model mati.** Model reasoning menghabiskan seluruh `max_tokens` untuk chain-of-thought sehingga jawaban kosong; vonis "mati" dari budget kecil membuang model yang sehat.
- **Konsistensi kuota**: audit model boleh paling banyak SATU request kecil per model per audit. Provider bertipe trial/bonus dilarang dites berulang lewat CLI — pakai endpoint test provider atau satu panggilan tunggal, lalu berhenti.
- **Hapus provider = tindakan permanen yang bisa merusak combo** — selalu lintasi daftar combo dulu (langkah 8) sebelum `DELETE`.
- **Aggregasi ganda**: menggabungkan beberapa file hasil test tanpa dedupe menghasilkan model yang tercatat hidup DAN mati sekaligus; siapkan dict verdict per model sebelum lapor.
