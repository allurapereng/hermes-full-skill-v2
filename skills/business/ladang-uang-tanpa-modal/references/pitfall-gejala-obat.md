# Pitfall (GEJALA → OBAT)

## Pitfall (GEJALA → OBAT)

- **GEJALA:** operator minta platform tipe Swagbucks yang bisa di-withdraw ke gift card di pasar US.
  **OBAT:** pakai katalog khusus — `/root/ladang-dana/giftcard-{us,apps-us,indonesia}.md`, ringkasan di
  `references/giftcard-us-2026-12.md`. WAJIB sebut di depan: ≥8 dari 12 platform US MELARANG VPN/proxy di ToS
  (konsekuensi: akun dihapus / poin hangus), dan TimeBucks bahkan melarang IP datacenter (VPS).
  Urutan risiko: worldwide-dari-IP-Indonesia → payout PayPal/kripto → domisili US → VPN → proxy residensial.
- **GEJALA:** gift card US sudah didapat tetapi tidak bisa dicairkan ke rupiah.
  **OBAT:** Amazon.com GC dijual 60–90% di marketplace (CardCash paling aman); atau pakai jalur
  crypto→GC (Bitrefill/Coinsbee) agar sejak awal memilih voucher region Indonesia (GoPay/DANA).
- **GEJALA:** `picoworkers.net` jadi situs judi. **OBAT:** cek redirect (`curl -I`); mengarah ke judi = TOLAK + catat.
- **GEJALA:** platform minta bayar awal (PeoplePerHour subscription, Upwork Connects bonus, Numerai NMR).
  **OBAT:** tandai BUKAN modal-0 walaupun situsnya sah.
- **GEJALA:** pendaftaran/KYC dijalankan dari VPS dan gagal terus (halaman "Access Denied" + Client IP datacenter
  tercetak di halaman, atau form tak mau lanjut tanpa pesan). **OBAT:** itu penyaringan ASN datacenter, bukan situs
  mati — uji dari IP residensial (HP operator) atau proxy residensial berbayar. Jangan simpulkan "situs rusak".
- **GEJALA:** platform menolak walau sudah pakai Tor. **OBAT:** exit Tor juga disaring (Client IP exit node
  tercetak di halaman blokir). Tor bukan jalan keluar untuk kelas situs ini.
- **GEJALA:** form pendaftaran berhenti di reCAPTCHA/hCaptcha/Turnstile setelah submit.
  **OBAT:** itu langkah OPERATOR (1 klik dari HP), bukan tugas agen — jangan coba menembus captcha/WAF.
  Siapkan form terisi + instruksi klik-level, lalu lanjut bekerja setelah operator bilang selesai.
- **GEJALA:** proxy SOCKS5 gratis dipakai untuk login/daftar akun. **OBAT:** proxy publik gratis sering honeypot
  dan menyadap TLS (bukti: browser gagal dengan `SEC_ERROR_UNKNOWN_ISSUER` walau curl jalan) — pakai hanya untuk
  fetch read-only tanpa cookie/kredensial. Proxy gratis juga mati dalam hitungan menit: WAJIB rotasi + failover.
- **GEJALA:** akun sudah jadi + email terverifikasi, tetapi halaman login tak bisa dibuka dari VPS.
  **OBAT:** contoh nyata Idle-Empire (2026-12-08): `/login` balas **403 Cloudflare "Just a moment"** sedangkan
  `/earn` balas 200 (halaman publik); sudah dicoba Chrome CDP headless & headful (Xvfb), Camoufox headless &
  headful, dan proxy SOCKS5 gratis — semuanya gagal. Jalur yang bekerja: operator login di browser sendiri
  lalu pasang cookie via `python3 /root/ladang/akun/wizard_cookie.py` (cookie tidak lewat chat) → agen lanjut
  mengerjakan task & memantau poin; alternatif proxy residensial berbayar ($1/GB).
- **GEJALA:** login dari VPS berhasil, dashboard terbuka, tapi tidak ada survei/task yang bisa dikerjakan.
  **OBAT:** baca peringatan yang **platform sendiri** cetak di dashboard sebelum menjanjikan jalur kerja —
  contoh nyata Prime Opinion (2026-12-08): login 200 dari VPS, bonus selamat datang tampil, tetapi dashboard
  menulis "Proxy or VPN detected … our clients do not allow using these services" → pasokan survei memang
  ditahan untuk IP datacenter, bukan bug panel. Urutan yang benar: (1) mendaftar/masuk bisa diotomasi,
  (2) **verifikasi pasokan kerja** (buka daftar survei/task, lihat peringatan fraud), (3) baru lapor ke
  operator: "akun jadi, tapi kerja hariannya butuh koneksi residensial (HP pemilik)". Jangan pernah
  melaporkan "akun siap, tinggal kerja" tanpa langkah (2).
- **GEJALA:** klaim hadiah besar dari feed arsip yang sudah tutup. **OBAT:** baca feed terkini
  (`https://make.fun/feed.json`) lalu hitung ulang.
- **GEJALA:** situs lama yang sudah berhenti (MTurk tutup 30 Sep 2026). **OBAT:** cek tanggal berita terakhir
  sebelum menyarankan.
- **GEJALA:** tiap tim menulis skema JSON berbeda → penggabung melaporkan ratusan "tak lengkap".
  **OBAT:** `gabung.py` sudah menormalkan kunci alternatif (nama/name, bayar_via/pembayaran, dsb) dan
  membaca dict `{platform|platforms|items|daftar}`.

