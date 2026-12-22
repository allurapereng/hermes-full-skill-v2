# 5. Pitfalls

## 5. Pitfalls
- **CSP & `Permissions-Policy` adalah peta gratis.** `connect-src`/`form-action`/`child-src` menyebut
  host API dan pihak ketiga yang sebenarnya dipakai (`api2.`, `adminapi.`, `recaptcha.net`, KYC
  provider, payment gateway), dan header ini biasanya tetap dikirim pada path terlindungi (`/my`)
  walau tanpa sesi. Pakai daftar itu untuk memutuskan kelas mana yang butuh akun dan siapa pemilik
  gerbang captcha/KYC — sebelum menyimpulkan "tidak ada API".
- Program "auth / application logic" tanpa akun = hanya permukaan luar yang bisa diuji. Katakan itu; jangan klaim cakupan penuh.
- SPA mengembalikan 200 untuk path apa pun: setiap klaim "berkas terbuka" wajib dibandingkan dengan baseline **per-prefix**, karena catch-all bisa hanya berlaku di `/api/*`.
- Host API sering tidak ada di DNS publik (mis. `api.<domain>` NXDOMAIN) tetapi muncul di bundle sebagai `api2.`/`adminapi.` — cari di JS sebelum menyimpulkan tidak ada API.
- `/my/login?redirect=` bisa dibalas 403 oleh aplikasi/WAF sementara `?next=` dibalas 200 shell SPA: tanpa `Location` eksternal, itu bukan open redirect.
- Kalau satu kelas butuh captcha (reCAPTCHA/Turnstile), catat sebagai langkah operator atau pakai pipeline akun; jangan pura-pura sudah diuji.
- **Endpoint agregat bukan IDOR.** Endpoint statistik (`/api/<stats>`, jumlah user, APR, yield) yang membalas angka agregat: kirim `?user=`, `?address=`, `?limit=`, `?debug=` dan bandingkan **sha256 isi**. Respons identik byte-per-byte = parameter diabaikan = bukan IDOR; jangan naikkan jadi temuan hanya karena ada parameter bernama `user`.
- **Cloudflare `403` + `<title>Just a moment...</title>` = DIBLOKIR-CHALLENGE/WAF, bukan temuan dan bukan bukti endpoint aman.** Catat kelasnya, coba satu payload wajar tanpa karakter agresif, lalu pindah; kirim `OR 1=1`/`../` hanya membuat seluruh putaran 403 dan menghapus informasi.
- **Bundle Next.js/Nuxt adalah peta endpoint.** `/_next/static/chunks/*.js` kerap memuat path internal (`/api/tasset-users`, `/api/yield-distributed`) yang tidak terlihat di HTML. Panen semua chunk dari HTML (bukan hanya 8 pertama), ekstrak `"/api/..."`, lalu uji tiap path dengan metode read-only sebelum menyimpulkan "tidak ada API".
- **Batas baca memalsukan kesimpulan.** Kalau scope/endpoint diambil dari HTML 300 KB dengan `read(65536)`, hasilnya "tidak ada aset" padahal ada. Baca penuh (≥600 KB) sebelum menyatakan sebuah halaman tidak menyebut domain/repo.
- **Hasil grep kosong di SEMUA pola = curigai polanya, bukan kodenya.** `grep -E` menganggap `\|` sebagai pipe literal,
  sehingga `grep -E "postMessage\|localStorage"` tidak cocok dengan apa pun dan tampak seolah tidak ada kode berisiko.
  Pakai `|` tanpa backslash untuk ERE (atau `-F` untuk teks biasa), lalu uji polanya pada berkas yang PASTI memuat kata itu
  sebelum menyimpulkan "bersih".
- **Satu keluarga kerentanan yang sudah dijaga di jalur utama jangan diulang di jalur yang sama.** Setelah membaca penjaga
  yang ada (verifikasi origin, whitelist, rate limit, parser ketat), tulis di ledger dan pindah ke varian tepi — menguji ulang
  yang sudah dijaga hanya memakan putaran dan menghasilkan "kandidat gugur" yang tidak menambah ilmu.
- **Klaim "origin pihak ketiga / di luar kendali vendor" wajib dibuktikan lewat DNS, bukan dari namanya.** Host dengan domain
  yang tidak sama dengan brand sering ternyata milik vendor sendiri: `CNAME → <nama>.pages.dev` (proyek hosting mereka),
  NS di Cloudflare/Porkbun, apex menunjuk infrastruktur mereka. Periksa `CNAME` + `NS` (+ RDAP) sebelum menaikkan hardcoded
  origin, auto-connect, atau klaim takeover jadi temuan; nama domain yang berbeda dari brand bukan bukti kepemilikan.
- **Perbandingan jalur tetangga adalah alat utama membuktikan "prompt/izin hilang".** Di berkas handler yang sama, satu jalur
  memanggil `requestExternalApproval`/`confirmSigning` dan jalur lain tidak — itu bukti niat, bukan selera. Selalu kutip
  kedua jalur berikut nomor baris, lalu tulis dampak yang benar-benar bisa dicapai jalur tanpa prompt itu.
- **Kandidat "parameter/mode internal tidak ditampilkan di UI" plafonnya biasanya Low.** Turunkan dulu ke implementasinya
  (mis. mode signing → apakah kunci yang dipakai tetap milik akun yang di-approve, hanya sub-alamat berbeda). Kalau kuncinya
  tetap akun yang disetujui, tulis Low apa adanya dan jangan naikkan; menaikkannya hanya menghasilkan laporan diturunkan.
- **Edit skrip saat mesin berjalan wajib diverifikasi.** Patch programatis bisa gagal senyap (SyntaxError) dan versi lama tetap dipakai; cek baris penanda baru dengan `search_files`, restart layanan, lalu **validasi ulang artefak yang sudah dihasilkan** (hapus dari state + ulangi) sebelum menyebut hasilnya final.

