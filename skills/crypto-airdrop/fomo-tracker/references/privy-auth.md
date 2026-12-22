# Privy / FOMO — peta otentikasi & endpoint (hasil probe)

App id FOMO: `cm6h485o300n3zj9yl6vpedq7`. Auth host: `https://auth.privy.io`.
Selalu kirim `privy-app-id`, `origin: https://fomo.family`, `privy-client: react-auth:2.0.0`.

## Metode login yang DITUTUP (jangan buang waktu mencoba)
| Probe | Jawaban | Arti |
|---|---|---|
| `POST /api/v1/passwordless/init` | `403 {"error":"Login with email not allowed","code":"disallowed_login_method"}` | daftar/login email MATI |
| `POST /api/v1/siwe/init` | `403 {"error":"Login with wallet not allowed","code":"disallowed_login_method"}` | login dompet MATI |
| `POST /api/v1/oauth/init` (google/apple/github/twitter) | `400` hanya keluhan `redirect_to` | jalur ada, tapi butuh akun sosial nyata |
| tombol "Start trading" di fomo.family | dialihkan ke `appleid.apple.com/auth/authorize?...client_id=family.fomo.app.web.preview` | pintu masuk = Apple |

Konsekuensi: **akun FOMO hanya bisa dibuat lewat Apple/Google**. Agen tidak bisa
mendaftarkan akun sendiri (butuh identitas sosial terverifikasi). Jangan bikin inbox
disposable lalu mencoba OTP email — jalurnya 403 sebelum OTP dikirim.

## Token
- Sumber: `localStorage['privy:token']` = JSON `{accessToken, refreshToken, identityToken}`.
- `accessToken` umur ~15 menit; lewat itu API menjawab
  `401 {"message":"JWT token expired"}` — token benar, cuma basi.
- Nilai yang ditempel sering membawa tanda kutip → `Bearer "eyJ…` → 401. Bersihkan
  kutip/spasi/awalan `Bearer` sebelum menyimpan.
- Refresh: `POST https://auth.privy.io/api/v1/sessions` dengan header
  `privy-app-id` + `privy-refresh-token: <refresh>`; ambil field `token`/`access_token`
  dan `refresh_token` dari jawaban, simpan kembali. Segarkan bila sisa umur < 60 s.
- Menyimpan HANYA accessToken = harus tempel ulang tiap ~15 menit. Simpan JSON utuh.

## Peta endpoint `prod-api.fomo.family`
| Jalur | Tanpa token | Dengan token hidup |
|---|---|---|
| `/public/prices`, `/public/market-stats` | 200 | 200 |
| `/public/users/<u>`, `/public/trades?...` | 404 | — |
| `/v1/users/<username>` | `401 No authorization token provided` (JALUR ADA) | belum diuji |
| `/v1/users/<u>/trades`, `/v1/trades?username=` | 401 | belum diuji |
| `/v2/users/current`, `/v2/leaderboard` | 431 unauthorized | 200 |
| `/v2/users/<username>` | 431 | **400** (parameter bukan username) |
| `/v2/users/<u>/activity` | 431 | **400** |
| `/v2/users/<u>/trades` | 431 | **404** |

Aturan urutan percobaan: **v1 dulu** (`/v1/users/<u>` menerima username), baru v2.
401/400 = jalur hidup tapi butuh kredensial/parameter berbeda; 404 = jalur tidak ada.

## Disiplin probe
- Jeda ≥1,2 detik antar permintaan ke prod-api; probe beruntun memicu Cloudflare `1015`.
- Jangan mengulang jalur yang sudah 404 — catat, lanjut.
