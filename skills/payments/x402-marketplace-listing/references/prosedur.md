# Prosedur

## Prosedur

1. **Inventaris dulu, jangan kirim buta.** Untuk tiap host: `GET /llms.txt` (lalu `/llms-full.txt`) — di sana
   tertulis "Submit a service / Sell here / Register your endpoint" beserta URL dan schema. HTML beranda hampir
   selalu tidak memuat pintu yang sebenarnya (banyak form adalah Next.js server action).
2. **Klasifikasi tiap kanal** ke salah satu: `tulis-api` (ada endpoint POST), `tulis-berbayar` (listing
   berbayar), `tulis-browser` (server action/form), `baca-saja` (hanya index hasil crawl), `mati`.
   Direktori yang meng-index hasil crawl (Bazaar, x402mpp, 402atlas, x402-list) TIDAK punya pintu tulis —
   masuk-tidaknya ditentukan settlement nyata di fasilitator yang mereka baca.
3. **Kirim ke kanal `tulis-api` lebih dulu** (gratis, bukti langsung). Baru `tulis-browser` kalau memang perlu.
4. **`tulis-berbayar`: hitung dulu** harga × jumlah produk × frekuensi penerbitan ulang sebelum membayar.
5. **Verifikasi dengan membaca ulang** dari API katalog kanal tersebut (filter `payTo`) atau status listing.
   Hanya sebut "terdaftar" bila ada bukti 200/201/entri muncul.
6. **Catat state per kanal** (slug, id listing, status, waktu) supaya kiriman berikutnya tidak menduplikasi.
7. **Pantau, jangan kirim lalu lupa.** Tiap kanal punya cara baca-balik sendiri (tabel di
   `references/marketplace-channels.md`). Jalankan `scripts/pantau_kanal.py` per jam lewat loop `setsid`
   (PM2 diblokir penjaga lifecycle), simpan state JSON, dan kirim notifikasi HANYA saat status berubah.
   Status yang tidak berubah selama berhari-hari (mis. `active:false`, `pending`) adalah review manusia —
   jangan diklaim sebagai terdaftar, dan jangan kirim ulang produk yang sama kecuali kanal menyatakan gagal.

