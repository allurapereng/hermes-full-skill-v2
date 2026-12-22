# Lab Juice Shop — API audit (port 8897)

Image dipatok `bkimminich/juice-shop:v20.5.0` (Express 4.22.1, rilis 2025). Jangan `latest`: rilis baru
mengubah angka stok, batas item, dan rute.

## Hidup/mati

```bash
docker run -d --rm --name api10-lab -p 8897:3000 bkimminich/juice-shop:v20.5.0
sleep 12; curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8897/    # 200
docker rm -f api10-lab
```

Port lain yang terpakai di pustaka: `:8891` DVGA (GraphQL), `:8893` IDOR, `:8899` listener SSRF.
Jangan pindah port tanpa memperbarui `$B` di seluruh prosedur.

## Akun

- Admin seed: `admin@juice-sh.op` / `admin123` → `bid=1`, `role=admin`. Dipakai sebagai korban BOLA.
- Penyerang: daftar sendiri `atk$RANDOM@juice.sh` / `Passw0rd!` → `role=customer`, `bid` baru (6 dan naik).
- Registrasi butuh email unik; pola `$RANDOM` menghindari tabrakan antar-ulang.

## Sifat lab yang harus diingat

- Tanpa rate limiter, tanpa WAF, tanpa HTTPS — semua klaim "tanpa batas" hanya berlaku untuk lab.
- Data seed: 26 user, produk dengan `stock` dan harga nyata (produk 1 = 1.99). Perubahan `PUT` **permanen**
  sampai kontainer dibuang.
- DB SQLite di dalam kontainer; tidak perlu reset manual, cukup `docker rm -f`.
- `/metrics` terbuka (26 KB) — berguna untuk API8/API9, tapi bukan bukti produksi.
- Batas bisnis nyata: 5 item per produk (`POST` dan `PUT` sama-sama menolak 5000 dengan `400`).

## Titik yang TIDAK ada di lab ini

- GraphQL: v20.5.0 tidak punya `/graphql` (balas HTML `index.html`) → pakai DVGA `:8891`.
- SSRF: tak ada parameter `url`/`webhook` di rute mana pun.
- Versioning: `/api/v1` dan `/api/v2` dua-duanya `500`; hanya `/api/*` tanpa versi.
- OTP/refresh token: login hanya JWT `HS256`, tanpa MFA.

Semua di atas dipakai sebagai alasan sah di matriks kategori.
