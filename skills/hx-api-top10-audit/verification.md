# Verifikasi — keluaran asli sesi lab (Juice Shop v20.5.0, 2026-12-19T22:44:35Z)

Semua blok di bawah disalin apa adanya dari terminal; berkas respons mentah di `references/evidence/`.

### API1 BOLA — customer bid=26 membaca basket 1 (owner UserId 1)
HTTP 200 size=1994
basket.id=1 UserId_pemilik=1 products=3

kontrol (basket sendiri):
HTTP 200 size=154
kontrol milik sendiri: basket.id=6 UserId=26

### API3 mass assignment — role=admin diterima saat buat akun
HTTP 201 size=309
id=31 role=admin profileImage=/assets/public/images/uploads/defaultAdmin.png
kontrol tanpa role: HTTP 201
id=32 role=customer

### API5 BFLA — customer mengubah harga katalog
HTTP 200 size=481
PUT id=1 price=0.01
GET anonim price=0.01 (seed 1.99)

### API4 konsumsi — 20 login salah
     20 401 
hdr_ratelimit_hits=0 status=HTTP/1.1 401

### API6 business flow — checkout basket 0 item
basket 9 products=0

HTTP 200 size=45 time=0.028351s
body: {"orderConfirmation":"03d6-c5057e16fef9e7aa"}

### API8 misconfig
Access-Control-Allow-Origin: *
HTTP 500
SyntaxError: Expected property name or &#39;}&#39; in JSON at position 1 (line 1 column 2)
