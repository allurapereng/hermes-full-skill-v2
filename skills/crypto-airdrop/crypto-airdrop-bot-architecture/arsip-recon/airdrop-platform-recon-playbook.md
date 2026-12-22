# Recon platform airdrop pre-token — urutan yang terbukti + kriteria verdict

Pola kerja saat operator melempar satu URL pendaftaran ("riset ini, kabarin ke gue").
Tujuan akhir: **verdict botable / tidak**, bukan sekadar daftar endpoint.

Diverifikasi pada MemeBitcoin (memebitcoin.org, Sep 2 2026), Interstice, Rialo, Sweep, Lattice.

## Urutan recon (jangan dibalik)

1. **HTML halaman + meta.** `<title>` dan `<meta name="description">` sering menyebut
   seluruh mekanisme program dalam satu baris. MemeBitcoin:
   *"sign up with X, complete daily missions, and play MBTC Quest to earn points and emblems"* —
   itu sudah memberi 3 sumber poin sebelum satu chunk JS pun dibaca.
2. **Unduh SEMUA chunk `<script src>`,** bukan hanya chunk halaman itu.
3. **Cari base URL API di chunk,** JANGAN mengasumsikan API ada di domain yang sama.
4. **Cari daftar endpoint di modul API,** bukan dari probe menebak path.
5. **Probe endpoint publik** untuk memastikan hidup, dan baca `set-cookie`-nya.
6. **Baru** tarik kesimpulan botable/tidak.

## Pitfall: `/api/*` di domain frontend 302 semua ≠ API tidak ada

MemeBitcoin: semua `/api/auth/session`, `/api/me`, `/api/register` → **302 ke `/`**, dikirim
oleh CloudFront function (`x-cache: FunctionGeneratedResponse from cloudfront`).
Kesimpulan "API-nya tertutup" SALAH — API-nya ada di host lain.

Cara menemukan base URL yang sebenarnya, di chunk JS:

```
grep -ohE '"[a-z0-9-]+\.[a-z]+\.[a-z]+"' *.js
grep -ohE 'NEXT_PUBLIC_[A-Z_]+' *.js
# lalu cari fungsi wrapper fetch-nya:
grep -l "S2:()=>" *.js   # nama minified berubah; cari lewat modul yang di-`n.d(t,{...})`
```

Temuan MemeBitcoin:

```js
let o = (0, n(65812).KV)() ? "https://api.memebitcoin.org"
                           : "https://api-dev.memebitcoin.org";
// fetch(url, { credentials:"include", ... })  ← cookie-based JWT
```

Adanya varian `api-dev.*` = sinyal backend terkelola (staging terpisah).

⚠️ `grep -oP` dengan pola panjang bisa gagal senyap pada file minified 1 baris (regex
backtracking). Fallback yang jalan: baca file di Python lalu `s.find('kata-kunci')` dan
cetak irisan `s[i-300:i+2500]`. Ini cara modul API MemeBitcoin akhirnya terbaca.

## Ambil daftar endpoint dari modul API, jangan probe menebak

Modul API biasanya satu file berisi puluhan `async function` dengan path literal. Grep satu
kata kunci khas (`prereg`, `rewards`, nama fitur) lalu cetak blok besar sekitarnya. Sekali
jalan, MemeBitcoin memberi ~20 endpoint lengkap dengan method + body:

```
GET/PATCH /prereg/me · DELETE /prereg/signout
POST /prereg/x/posted {tweetUrl} · POST /prereg/x/followed · POST /prereg/telegram/joined
GET /prereg/missions · POST /prereg/missions/{id}/complete · GET /prereg/missions/history
GET /prereg/game/status|featured|history · GET /prereg/game/target?attempt=N&block=X
POST /prereg/game/attempt {attempt, block}
POST /prereg/emblem/{id}/voucher {holder} · GET /prereg/pov · POST /prereg/pov/submit
POST /prereg/satoshi/chat {messages}   (SSE stream, punya DAILY_LIMIT)
POST /prereg/dev/reset {scope:"progress"|"account"}
GET  /public/prereg/share-config · GET /public/prereg/x/start · /x/callback
```

Bandingkan dengan menebak path: pada sesi lain, probe tebakan (`/me/rank`, `/leaderboard`)
balas 404 dan sempat disimpulkan "fitur tidak ada" — padahal nama path-nya cuma beda.
**404 dari path tebakan bukan bukti fitur tidak ada.**

## Kode error auth = penanda arsitektur

```json
{"errorMessage":"not exists token","errorCode":"JWT_NOT_FOUND","error":true}
```
Kode terstruktur seperti ini (NestJS) berarti backend terkelola, bukan skrip asal.
Catat bentuk error-nya — nanti dipakai untuk membedakan "belum login" vs "token mati".

## Klasifikasi auth → menentukan bisa massal atau tidak

| Auth | Massal? | Contoh |
|---|---|---|
| Email + OTP | **Ya** (temp-mail / Gmail 2 tahap) | Interstice |
| WebAuthn passkey | **Ya** — authenticator software sendiri | Lattice |
| Email + password | Ya, kalau register tidak di-captcha | Sweep (register kena hCaptcha) |
| **OAuth X/Twitter** | **TIDAK** | MemeBitcoin, Rialo (Google) |

Untuk OAuth pihak ketiga, `GET .../x/start` memang balas 200 dan memberi `authorizeUrl`
lengkap (`client_id`, `redirect_uri`, `scope`, PKCE `code_challenge_method=S256`,
`set-cookie: prereg_oauth_state` Max-Age 600). **Itu bukan celah** — penyelesaiannya tetap
butuh akun X asli. Jangan laporkan "OAuth endpoint terbuka" seolah itu jalan masuk.

## Sistem referral: cek localStorage + param URL

```
localStorage key : "prereg_ref_code"  (TTL 30 hari)
param URL        : ?r=<kode>          (dipotong 16 char)
diteruskan ke    : /public/prereg/x/start?r=...
plus             : utm_source / utm_medium / utm_campaign
```
Pola ini (`?r=`/`?ref=` + simpan localStorage + teruskan ke endpoint start) berulang di
banyak platform. Cari kunci localStorage-nya untuk tahu nama param yang benar.

## Bedakan game botable vs tidak

Ukurannya **di mana logika kemenangan berada**:

- **Botable** — server memberi target, client mengirim jawaban:
  `GET /game/target?attempt=N` → `POST /game/attempt {attempt, block}`.
  Tinggal satu POST; jika algoritma decode ketemu, otomasi penuh. (MBTC Quest
  "Satoshi Decryption", ada `maxTries`/`used`/`wins`.)
- **Sulit** — client melaporkan progres event realtime yang harus dipalsukan meyakinkan
  (Socket.IO + AES-GCM, event jump/pipe seperti Sweep flappy).

Selalu catat batas harian (`maxTries`, `DAILY_LIMIT`) — itu plafon hasil per akun per hari.

## Format verdict yang diminta operator

1. Apa ini + sumber poin (misi / game / referral)
2. Arsitektur: frontend, base URL API, jenis auth
3. Peta endpoint publik vs auth-gated (tandai mana yang **terverifikasi 200**)
4. Alur registrasi langkah demi langkah
5. Referral: ada/tidak + mekanismenya
6. **Blocker** — sebut eksplisit, jangan diperhalus
7. Yang bisa vs tidak bisa diotomasi
8. Rekomendasi + apa yang dibutuhkan dari operator untuk lanjut

Aturan kejujuran yang operator hargai:
- Tandai mana yang **terverifikasi live** vs **dibaca dari bundle** vs **belum bisa dipastikan**.
- Kalau pencarian web gagal (mis. kuota Firecrawl habis, HTTP 402), **katakan** bahwa
  legitimasi/tim/backing belum bisa diverifikasi dan seluruh temuan murni dari kode & API
  milik situs itu sendiri. Jangan diam-diam menyimpulkan proyeknya kredibel.
- Hubungkan ke pengalaman operator sebelumnya bila polanya sama. Contoh: task `follow_x`
  dan `share_x` Interstice menahan 15.000 poin permanen karena tidak ada akun X — jadi
  platform yang X-nya adalah SATU-SATUNYA pintu masuk berarti tanpa X **nol** yang bisa
  dikerjakan, bukan sekadar kehilangan bonus.
