# DUA ALAT BUKTI YANG MENAIKKAN PENERIMAAN

## DUA ALAT BUKTI YANG MENAIKKAN PENERIMAAN

**1. Tabel diferensial pada host yang sama.** Bandingkan endpoint yang DIKUNCI dengan endpoint yang bermasalah di host
YANG SAMA. Satu tabel kecil membuktikan kontrolnya ADA di tempat lain lalu HILANG di sini — jauh lebih kuat daripada
klaim "tidak ada auth":

```
| Request (no cookie)           | Result                                |
|-------------------------------|---------------------------------------|
| GET /customer/user/me         | 401 (auth enforced)                    |
| GET /customer/orders/{id}     | 200 + full order JSON                  |
| GET /customer/orders/<random> | 200 (empty shell, no ownership check)  |
```

Baris terakhir yang penting: id acak yang tetap dibalas `200` membuktikan **tidak ada pemeriksaan kepemilikan**,
bukan sekadar "auth tidak jalan". Untuk kelas CSRF/CORS, tabelnya jadi **4 konteks** (origin asing / tanpa origin /
tanpa kredensial / origin asli) — lihat `cors-credentialed-proof`.

**2. Paragraf batas yang MENYEBUT pemicu kenaikan severity.** Setelah Impact, tulis keterbatasan + apa yang akan
menaikkan kelasnya. "Bisa jadi High" dilarang; "Medium, dan inilah yang menaikkannya" diterima:

> `orderId` has the shape `orderId-<uuid-v4>` (high entropy, not sequential), so mass exploitation requires an id-leak
> source. We did not demonstrate an id-leak in scope, so the finding is reported at Medium. Any path that exposes
> `orderId` to a third party (shared label link, e-mail, tracking page) raises the severity to High.

Triager memakai paragraf ini untuk menaikkan laporan sendiri; laporan yang tidak punya batas tertulis dianggap overclaim.
Sertakan juga satu blok **"what I did not do"** (akun uji sendiri, tanpa data pengguna nyata, <=1 req/s, kelas OOS tidak diuji).

---

