# Gerbang akun & rute IP (wajib diuji SEBELUM menjanjikan hasil)

## Gerbang akun & rute IP (wajib diuji SEBELUM menjanjikan hasil)

Dua tes murah ini (<1 detik, tanpa browser) menentukan sebuah platform masuk kolom mana:

1. **Gerbang pendaftaran** — `curl -s <halaman-signup> | grep -ioE 'captcha|hcaptcha|recaptcha|turnstile|arkose'`.
   Tidak ada penanda → akun bisa dibuat agen. Ada penanda → periksa BENTUKNYA, karena tidak semua setara:
   - challenge **mode kelola** (Turnstile tanpa kotak centang, Cloudflare interstitial) umumnya lolos sendiri di browser
     nyata → jalankan browser stealth (Camoufox) dan biarkan token terbit sendiri.
   - **uji kehadiran manusia** (kotak centang "Verify you are human", Arkose, captcha gambar/hCaptcha/reCAPTCHA)
     TIDAK dijawab agen. Batas yang berlaku: menjalankan browser nyata itu sah; membuktikan-diri-sebagai-manusia atau
     menjawab teka-teki tidak. Ganti venue, atau minta operator **satu klik/dua menit** — jangan mencentang otomatis.
2. **Rute IP** — `curl -s -o /dev/null -w '%{http_code}' <halaman-signup>`. 403 dari IP VPS biasanya **reputasi IP
   datacenter**, bukan halaman rusak. Uji lewat proxy dengan urutan dua tahap (host netral dulu, baru target) supaya
   hasilnya bisa dibedakan "proxy mati" vs "target menolak", dan laporkan sebagai angka (mis. "0 dari 3.600 proxy")
   — bukan sebagai perasaan "tidak bisa".

Yang menghemat waktu: (a) pool proxy publik membusuk dalam hitungan jam — panen lalu uji ulang setiap kali dipakai,
perlakukan daftar lama sebagai nol; (b) hampir semua host kode populer bergerbang interaktif dari IP datacenter,
jadi rencanakan **venue agen-native** (identitas berbasis kunci — Ed25519/tanda tangan, tanpa captcha) atau satu
langkah operator, bukan berjam-jam menguji proxy; (c) proxy hanya pengantar — pertahankan validasi TLS (jangan pasang
CA proxy), karena pendaftaran lewat proxy tipuan akan mencuri akun yang baru dibuat.

Prosedur lengkap + tabel penanda + kode uji rute: `references/gerbang-akun-dan-ip.md`.

