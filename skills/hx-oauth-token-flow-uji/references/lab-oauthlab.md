# Lab oauthlab — alur token OAuth dengan verifier lemah

Lokal, Docker, port `8885`. `node:20-alpine` + Express 4.19.2 + jsonwebtoken 8.5.1. Tanpa akun/dana.
Verifier **sengaja** mengambil `alg` dari header token (pola CVE-2015-9235), `exp` tetap diuji, dan
rahasia HS256 `secret123` dipublikasikan lewat JWKS supaya bisa diuji tanpa menebak.

## Berkas

`~/.hermes/labs/oauth-lab/`:

- `package.json` — dependensi dipin (`express@4.19.2`, `jsonwebtoken@8.5.1`).
- `Dockerfile` — `npm install --omit=dev`, `EXPOSE 8885`, `CMD node app.js`.
- `app.js` — endpoint: `/health`, `/.well-known/oauth-authorization-server`,
  `/.well-known/jwks.json`, `POST /oauth/token`, `GET /protected`.
- `bukti.sh` — menjalankan seluruh urutan bukti dan menulis `bukti.log`.

## Titik lemah yang ditanam

1. `alg` dibaca dari header (`head.alg.toLowerCase()`), bukan dari daftar putih server.
2. `alg === 'none'` melewati `jwt.verify()` sepenuhnya — tanda tangan tak pernah diperiksa.
3. `kty:"oct"` di JWKS memuat `k` = base64url(`secret123`).
4. `expires_in` = 5 detik supaya uji kedaluwarsa cepat; `exp` tetap divalidasi sebelum cabang alg.

Pembeda `via` di body respons (`HS256` / `alg:none`) menunjukkan cabang mana yang dilalui, jadi bukti
tidak ambigu. `/protected` selalu memeriksa `exp` lebih dulu, termasuk pada jalur `none`.

## Bangun / jalankan

```bash
cd ~/.hermes/labs/oauth-lab
docker build -t oauth-lab:1 .
docker run -d --name oauthlab -p 8885:8885 oauth-lab:1
sleep 2 && curl -s http://127.0.0.1:8885/health; echo
```

## Kredensial lab

`client_id=lab-client`, `client_secret=lab-secret`, `grant_type=client_credentials`.
`alg=RS256` opsional di body token untuk menguji jalur asimetris (kunci RSA dibuat saat boot,
privat tidak keluar dari memori proses).

## Bentuk JWKS

```json
{"keys":[{"kty":"oct","kid":"lab-hs","alg":"HS256","use":"sig","k":"c2VjcmV0MTIz"},
         {"kty":"RSA","kid":"lab-2026","alg":"RS256","use":"sig","n":"...","e":"AQAB"}]}
```

`c2VjcmV0MTIz` = `secret123`.

## Bersih

```bash
docker rm -f oauthlab
docker image rm oauth-lab:1          # opsional, hapus citra bila tidak dipakai lagi
docker ps -a --filter name=oauthlab --format '{{.Names}} {{.Status}}'   # harus kosong
```

Bukti mentah tersimpan di `~/.hermes/labs/oauth-lab/bukti.log` dan `bukti-<HHMMSS>.log`.
