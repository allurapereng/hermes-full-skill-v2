# Distribusi katalog & verifikasi pasca-perubahan

## Batas platform yang sudah terukur
- Bazaar `?payTo=<alamat>` memotong daftar di 100 entri secara default. Tambahkan `limit=200` sebelum menyimpulkan ada slug "hilang": dengan limit itu katalog memuat 190 item / 130 slug kita. Cap 100 adalah artefak kueri, bukan delisting.
- x402apis menemukan endpoint sendiri lewat crawl (openapi, well-known, Bazaar). Kiriman manual hanya perlu saat crawler belum menyentuh slug baru; balasan "That's a lot of submissions" berarti batas 13/jam, tunggu sejam, jangan buat akun baru.
- a2aregistry: `uptime_percentage` diperbarui saat kartu di-fetch, tetapi `task_conformance.checked_at` hanya bergerak di worker mereka. `passed:false` dengan `checked_at` lama berarti menunggu, bukan gagal. POST JSON-RPC ke akar domain harus 200 (`location = /` -> a2a.php).
- 402index: verifikasi domain memakai BERKAS, bukan DNS. Tulis hash dari `POST /api/v1/claim` ke `/.well-known/402index-verify.txt`, lalu `POST /api/v1/claim/verify {"domain": ...}`. Balasan `status:verified` menaikkan layanan lama ke `retroactively_approved` dan menghapus batas 20 registrasi/jam.

## Mengganti origin kanonik (sslip -> domain sendiri)
1. Backup direktori web dulu (`.bak-<nama>/`).
2. Ganti host di HTML/JSON/TXT/XML, TAPI kecualikan berkas dokumentasi yang NAMANYA memuat host lama.
3. Nama berkas tidak ikut berubah: tautan `/server/<host>.html` akan 404 — salin berkasnya ke nama host baru.
4. Bangun ulang manifest, openapi `servers`, llms/sitemap, lalu ukur ulang status katalog.
5. Alias lama tetap dilayani tanpa 301 pada endpoint berbayar: redirect bisa mengubah POST ber-`X-PAYMENT` menjadi GET di sebagian klien.

## Audit setelah perubahan
- Verifikasi manifest dengan pembacaan PENUH. Alat audit yang memotong respons (mis. `read(400000)`) melaporkan manifest 521 KB sebagai "JSON rusak" padahal utuh.
- Uji berurutan: semua endpoint harus 402 (demo 200, 429 rate-limit wajar), semua halaman produk 200, JSON-LD valid, sitemap 0 host lama, tautan internal 0 mati.
- Pengukur status wajib mengirim contoh parameter (`params_valid`) dan melewati endpoint gratis/demo; tanpa itu hasilnya `parameter required` dan tampak seperti endpoint mati.
- Produk validator (lint/trust) butuh URL endpoint 402 NYATA sebagai contoh, bukan `example.com`.
