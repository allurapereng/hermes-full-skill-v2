# 4b. Kalau yang memegang sesi adalah bos, bukan agen

## 4b. Kalau yang memegang sesi adalah bos, bukan agen

Untuk target ber-login (panel, dashboard, app SaaS), sering kali **bos** yang membuka browsernya
sementara agen tidak punya sesi itu. Agen tidak boleh login sebagai bos (tidak mengetik sandi
siapa pun). Jadi hasil kerja agen bukan lagi "jalankan ini" tapi **instruksi siap-tempel** — dan
urutan tes harus disusun supaya tes PERTAMA tidak butuh alat apa pun.

1. **Serahkan tes tanpa-alat lebih dulu.** Untuk IDOR/akses lintas akun: login akun A → buka
   objeknya → salin URL dari address bar → login akun B (profil browser berbeda) → tempel URL itu →
   baca hasilnya. Tidak butuh DevTools, tidak butuh paste, tidak butuh extension. Hasilnya sudah
   cukup untuk kelas temuan yang paling mahal.
2. **Jangan menganggap bos bisa membaca tab Network.** Kalau memang butuh rincian request, berikan
   perekam mandiri (hook `fetch` + `XMLHttpRequest` dengan satu perintah ekspor ke clipboard),
   simpan sebagai berkas supaya bisa dipakai ulang, dan sediakan jalan cadangan kalau paste diblokir.
3. **Chrome memblokir paste ke Console sampai diizinkan sekali** — suruh bos **mengetik**
   `allow pasting` lalu Enter. Tanpa baris itu, langkahnya gagal dengan gejala "tidak bisa paste"
   dan mudah disalahartikan sebagai DevTools rusak.
4. **Browser HP tidak punya DevTools.** Kalau bos di HP, berikan tes tanpa-alat atau katakan terus
   terang bahwa sesi ini butuh laptop/PC — jangan menyuruh mencari menu yang memang tidak ada.
5. **Minta muatan terkecil yang cukup.** Daftar `METHOD url` yang diketik tangan lebih baik daripada
   berkas HAR penuh; HAR dengan konten memuat cookie sesi hidup — perlakukan sebagai kredensial,
   bukan lampiran laporan.
6. **Satu profil browser per identitas, bukan incognito.** Incognito mudah tertukar di tengah
   jalan dan merusak bukti (dan dua tab di satu profil = sesi yang sama = tes A-vs-A).
7. **Kalau satu langkah menghasilkan nol, minta teks asli di layar**, bukan rangkuman bos —
   "error apa adanya" jauh lebih cepat didiagnosis daripada parafrase.

Konsekuensi pemilihan target: utamakan program yang **bos bisa mendaftar sendiri** dan tesnya
"dua akun di app yang sama", dibanding program yang butuh menyiapkan lingkungan khusus
(multi-tenant, install app, kirim lamaran). Kelas bug-nya sama, bebannya jauh lebih kecil.

