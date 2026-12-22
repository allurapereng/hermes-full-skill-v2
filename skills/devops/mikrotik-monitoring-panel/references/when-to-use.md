# When to Use

## When to Use

- User ingin panel monitoring MikroTik: PPPoE aktif/mati, trafik ethernet, hotspot.
- User mengirim **template hotspot pelanggan** (login.html, paket, status, voucher) dan minta tampilan
  mobile/ringan/modern → skill `mikrotik-hotspot-template` (bukan panel ini; panel = alat operator,
  template = halaman yang dilihat pelanggan).
- User minta **kalkulator / konfigurasi burst limit** (Queue Simple, Queue Tree,
  rate-limit PPPoE/hotspot) → rumus, urutan field, dan jebakannya ada di
  `references/burst-limits.md`.
- User minta **analisa setelan router** agar internet cepat/efisien (audit performa
  read-only lalu perbaikan kecil) → lihat `references/audit-performa-routeros.md`.
- User minta **alokasi bandwidth / "per user dikasih berapa Mbps biar tidak lag"**, tanya
  beban jam padat, atau rencana kapasitas link → `references/alokasi-bandwidth-per-user.md`
  (ukur dulu → anggaran total → CIR per paket → plafon agregat per subnet → prioritas).
- User minta **audit keamanan/"di mana salah setelan"** (firewall, service, user, SNMP,
  cloud, script, queue) tanpa mengubah apa pun → `references/audit-keamanan-routeros.md`
  (checklist 15 poin + ambang + cara ambil data satu koneksi per menu).
- User melaporkan **log merah: API/Winbox-nya discan atau dibobol-brute dari suatu alamat**
  ("ada orang scan API saya, cara blokir IP-nya") → **jangan drop alamat itu buta**: pada router tanpa IP publik
  jalur masuk penyerang = jalur panel sendiri. Prosedur identifikasi + blokir yang tidak memutus panel ada di
  `references/audit-keamanan-routeros.md` § Scan port manajemen.
- User minta **cek setingan DNS router** ("apa ada yang salah") atau gejalanya browsing sebagian gagal /
  halaman login hotspot tidak muncul → `references/audit-dns-routeros.md` (nilai acuan, ambang
  `max-udp-packet-size`/`cache-max-ttl`, pembatasan port 53, bug `dns-name` bersama, perintah siap-tempel).
- User minta **hitungan prefiks/IP atau daftar alamat** ("/16 ada berapa IP", "pecah /8 jadi /16",
  "list-nya") → `references/prefiks-ip-dan-bentuk-daftar.md` (tabel prefiks, `ipaddress`, dan bentuk daftar
  yang muat di chat).
- User minta **kartu PING real-time** di panel (mutu jalur router → internet) → § Kartu PING real-time.
- User minta **memisahkan beban dua router** (hotspot di satu router, PPPoE di router lain) →
  `references/pisah-layanan-antar-router.md` — yang dipindah adalah LAYANAN-nya, bukan antarmukanya.
- User minta **"buat queue type dengan speed X Mbps"** → Queue Type TIDAK menyimpan kecepatan (hanya algoritma
  antrian: `kind=sfq|pcq`). Jawab dengan DUA objek bernama sama: Queue Type **dan** profil PPP/hotspot yang
  memuat `rate-limit`; kalau hanya queue type yang dibuat, pelanggan tidak terbatas sama sekali.
- User melaporkan **banyak pelanggan tidak bisa konek padahal redaman bagus** atau bertanya
  **"adakah setelan yang diubah?"** → `references/diagnosa-koneksi-pelanggan.md` (ukur rasio sesi dulu →
  buktikan ada/tidak ada perubahan lewat DIFF snapshot, bukan ingatan → tentukan sisi bermasalah dari tanda
  tangan log).
- Butuh klien RouterOS API tanpa library eksternal (stdlib saja).
- Butuh dashboard publik + setelan API yang hanya bisa dibuka admin.
- Operator bilang **"browsing berat / halaman loading lama"** dan minta dilarang menyalahkan CPU → lihat
  § "Browsing berat: periksa lima hal ini, bukan CPU".

