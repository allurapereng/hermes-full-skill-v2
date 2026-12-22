# Lattice.cash — Canton Network Wallet Recon (Aug 2026)

## Identity
- **URL**: https://app.lattice.cash | https://lattice.cash (marketing)
- **Tagline**: "The financial operating system for Canton institutions"
- **Type**: Wallet app for Canton Network (mainnet, NOT testnet)
- **Stack**: Svelte 5 SPA (SvelteKit), Cloudflare CDN, backend v0.0.106
- **Developer**: Canton Network team (legitimate mainnet project, not rugpull risk)
- **Manifest**: PWA `standalone`, `categories: ["finance","productivity","utilities"]`

## Auth — WebAuthn Passkey ONLY (no email/password)
- API prefix: `/api/v1/auth` (stored in `Bo="/api/v1/auth"` in JS bundle)
- `/api/v1/auth/login/begin` → POST `{}` → `{ options: { publicKey: { challenge, timeout: 300000, rpId: "lattice.cash", userVerification: "required" } }, sessionToken }`
- `/api/v1/auth/login/finish` → POST `{ sessionToken, credential }` → `{ userId, username, partyId, ... }`
- `/api/v1/auth/register/begin` → POST `{ username, inviteCode }` → WebAuthn credential creation options
- `/api/v1/auth/register/finish` → POST `{ sessionToken, credential, ... }` → account created
- Ed25519 signing keys stored in browser IndexedDB
- Session: cookie-based + X-CSRF-Token header on POST/PUT/DELETE/PATCH
- **Pattern identical to Edel Runway** — pure WebAuthn, no fallback

## Invite Code Gate
- `GET /api/v1/wallet/invites/status` → PUBLIC (200) → `{"required":true}` — **invite code wajib**
- `POST /api/v1/wallet/invites/validate` → `{code:"..."}` → `{valid:true/false}`
- `GET /api/v1/wallet/invites/code` → 401 (butuh auth) — list invite codes user punya
- Invite code object fields: `code`, `currentUses`, `maxUses`, `expiresAt`
- Register tanpa invite: 403 `"invite code is required for registration"`
- Register dgn invite invalid: 403 `"invalid or expired invite code"`
- Register flow: username (4-15 chars, lowercase) + inviteCode + passkey create
- "Contact an admin to get an invite code" — user baru butuh kode dari admin/user existing

## Rewards System
- **Tasks page**: `"Tasks are coming soon"` — **BELUM LIVE**
- All rewards endpoints auth-gated (401 tanpa Bearer):
  - `GET /api/v1/wallet/rewards/summary`
  - `GET /api/v1/wallet/rewards/epochs`
  - `GET /api/v1/wallet/rewards/events` (limit, cursor pagination)
- **Point event keys** (dari JS bundle, activity page):
  - `registration_completed` — daftar dapet poin
  - `first_inbound_transfer_completed` — transfer masuk pertama
  - `first_outbound_transfer_executed` — transfer keluar pertama
  - `outbound_to_new_recipient` — transfer ke penerima baru
  - `invite_referral_converted` — referal berhasil
  - `invite_signup_bonus` — bonus daftar lewat invite
  - `weekly_active_threshold_met` — aktivitas mingguan tercapai
  - `daily_outbound_streak` — streak transfer harian
  - `party_connected` — party terhubung (referral)
- **Epoch system**: Pool, Payout, Points, status: Open/Closed/Distributing/Distributed
  - "Epoch snapshots will show up after the first close cycle"
  - Epoch belum ada (baru mulai, snapshot pertama setelah cycle pertama close)
- **Nilai poin**: belum diketahui (auth-gated, butuh akun terdaftar)

## Faucet
- `GET /api/v1/wallet/faucet/round` → 401 (auth-gated)
- `POST /api/v1/wallet/faucet/tap/prepare` + `tap/execute` — butuh session
- TAPI: `GET /api/v1/system/network/status` → `features.faucetsEnabled: false` — **nonaktif di mainnet**
- Code constants: `R=72e4` = 720000 ms = 12 menit round cooldown, max retry `M=3`, retry delay `K=1e4` = 10s
- Pake "AmuletRules_DevNet_Tap" — devnet-only, confirmed nonaktif di mainnet

## Full Endpoint Map
| Endpoint | Auth | Status |
|---|---|---|
| `GET /api/v1/system/network/status` | PUBLIC | 200 — backend build, features, network info |
| `GET /api/v1/wallet/invites/status` | PUBLIC | 200 — `{"required":true}` |
| `POST /api/v1/auth/register/begin` | PUBLIC | 400/403 — butuh username+inviteCode |
| `POST /api/v1/auth/login/begin` | PUBLIC | 200 — WebAuthn challenge |
| `POST /api/v1/auth/register/finish` | PUBLIC | 200/401 — complete registration |
| `POST /api/v1/auth/login/finish` | PUBLIC | 200/401 — complete login |
| `POST /api/v1/auth/register/cancel` | PUBLIC | 200 — cancel pending registration |
| `GET /api/v1/auth/signing-keys` | AUTH | 401/200 — signing key management |
| `GET /api/v1/wallet/invites/validate` | MIXED | 405 GET, POST butuh auth |
| `GET /api/v1/wallet/invites/code` | AUTH | 401 — list invite codes |
| `GET /api/v1/wallet/rewards/summary` | AUTH | 401 |
| `GET /api/v1/wallet/rewards/epochs` | AUTH | 401 |
| `GET /api/v1/wallet/rewards/events` | AUTH | 401 |
| `GET /api/v1/wallet/faucet/round` | AUTH | 401 |
| `POST /api/v1/wallet/faucet/tap/prepare` | AUTH | 401 |
| `POST /api/v1/wallet/faucet/tap/execute` | AUTH | 401 |
| `GET /api/v1/wallet/balances` | AUTH | 401 |
| `GET /api/v1/wallet/parties` | AUTH | 401 |
| `GET /api/v1/wallet/assets` | AUTH | 401 |
| `GET /api/v1/wallet/asset-states` | AUTH | 401 |
| `GET /api/v1/wallet/holdings` | AUTH | 401 |
| `GET /api/v1/wallet/activity` | AUTH | 401 |
| `GET /api/v1/wallet/transfers/pending` | AUTH | 401 |
| `GET /api/v1/wallet/swap-markets` | AUTH | 401 |
| `POST /api/v1/wallet/transfer/prepare|execute` | AUTH | 401 |
| `POST /api/v1/wallet/swaps/prepare` | AUTH | 401 |
| `GET /api/v1/system/features/me` | AUTH | 401 |
| `/settings/invites` | AUTH | route — invite card management |
| `/rewards/tasks` | AUTH | route — "Tasks are coming soon" |
| `/rewards/activity` | AUTH | route — point events history |
| `/rewards/epochs` | AUTH | route — epoch snapshots |

## SvelteKit Recon Technique (reusable)
1. Fetch SPA shell: `curl -s https://app.lattice.cash/register -o page.html`
2. Find all JS chunks: `grep -oE '/_app/immutable/[^"]+\.js' page.html | sort -u`
3. Entry app.js has route→node map: `grep -oE '"/register":\[[0-9]+' entry_app.js`
4. Node filename pattern: `grep -oE '18\.[a-zA-Z0-9_-]+\.js' entry_app.js` → `18.CUOqKiCb.js`
5. Download key nodes: `curl -sL "https://app.lattice.cash/_app/immutable/nodes/18.CUOqKiCb.js" -o node18.js`
6. API prefix: search `Bo=` in chunks — `Bo="/api/v1/auth"` is the auth prefix
7. Extract all API endpoints: `grep -ohE '"/api/v1/[a-zA-Z0-9/_-]{10,80}"' *.js | sort -u`
8. Extract route strings: `grep -ohE '"[a-zA-Z0-9 _./-]{4,80}"' node*.js | grep -viE '^(class|function|var|const|import|export|return|type|aria|svelte|http)' | sort -u`
9. Probe public endpoints with curl first; auth-gated ones return 401

## Blocker Summary for Bot
1. **Invite code WAJIB** — gak bisa daftar massal tanpa invite codes dari admin/user existing
2. ~~**WebAuthn passkey** — butuh CDP/browser~~ → **TERPECAHKAN (Aug 31 2026)**: passkey dibikin
   100% di Node pakai software authenticator (`references/software-webauthn-authenticator-node.md`).
   Tidak butuh Chrome, tidak butuh CDP, dan private key jadi milik kita (bisa diekspor + login ulang
   berkali-kali). Implementasi: `/root/lattice-bot/lib/webauthn.js`, 11/11 test crypto PASS.
3. **Tasks page "coming soon"** — belum ada poin repeatable yang bisa diotomatisasi
4. **Faucet disabled** di mainnet — gak bisa claim free CC

## Schema `POST /api/v1/auth/register/finish` (VERIFIED, dari error 400 — bukan tebakan)

Required: `sessionToken`, `credential`. Optional, semua **base64url**:

```
passwordEncrypted                        boolean
prfEnabled                               boolean
publicSigningKey                         secp256k1 COMPRESSED — 33 byte
publicEd25519Key                         32 byte
masterEncryptedSigningKey                AES-GCM (ciphertext‖authTag)
masterKeyIv                              12 byte
masterEncryptedEd25519PrivateKeyPkcs8    AES-GCM atas PKCS#8 DER
masterKeyIvEd25519PrivateKeyPkcs8        12 byte
wrappedMasterKey                         master key dibungkus PRF- atau password-derived key
wrappedMasterKeyIv                       12 byte
passwordSalt                             PBKDF2 salt — 32 byte
```

Response: `{userId, username, partyId, accessToken, csrfToken, prfEnabled, isAdmin}`.

**Cara dapetnya (reusable)**: POST body `{}` ke endpoint yang divalidasi OpenAPI (huma/Go) → error
400 memuntahkan FULL JSON Schema lengkap dengan nama field, tipe, dan deskripsi. Selalu coba ini
SEBELUM menebak dari bundle minified.

## Arsitektur kunci — TIDAK ADA MNEMONIC (beda dari Nuxaris/Rocky/Grofty)

Dua keypair per akun:
- **signing key** secp256k1 (public compressed 33 B)
- **party key** Ed25519 (public raw 32 B) → fingerprint Canton `"1220" + sha256(pub)` (pola sama Nuxaris/Rocky)

Keduanya dienkripsi AES-GCM dengan **master key** 32 byte. Master key dibungkus lagi: PRF-derived
(kalau `prfEnabled`) **atau** password-derived (PBKDF2-SHA256 **600.000** iterasi, salt 32 B).
IndexedDB store `encrypted-keys` (keyPath `userId`), field `partyKeys[partyId]`, `version: 2`,
plus `sessionEncryptedEd25519Key`/`sessionKeyIvEd25519` untuk cache sesi.

Konsekuensi: recovery HANYA lewat passkey + password — tidak ada mnemonic. Tapi kalau **kita** yang
generate (software authenticator), semua bahan itu milik kita dan bisa disimpan mentah, jadi
recoverable penuh.

Server menyediakan jalur `passwordEncrypted: true` sehingga **PRF bisa di-skip** — jauh lebih mudah
untuk software authenticator. Selalu cari jalur non-PRF dulu.

## Pitfall register

Kalau `register/finish` gagal, **WAJIB** `POST /api/v1/auth/register/cancel {sessionToken}` supaya
username tidak tersangkut di sesi pending dan bisa dipakai ulang. Tanpa ini muncul pesan
"Could not reset the previous registration attempt. Please wait a moment and try again with the same
username."

Token refresh = `GET /api/v1/auth/me` (mengembalikan `accessToken` + `csrfToken` baru + `partyId`
final + `credentialIds`). Tidak ada refresh_token terpisah. Pola `status.js`: coba `/me` dengan token
tersimpan → kalau 401/403 auto-relogin passkey software → ulangi. Tanpa campur tangan user.

## Bot implementasi

`/root/lattice-bot/` — `register.js`, `bind-party.js`, `login.js`, `status.js`,
`lib/{api,webauthn,wallet,cbor,store}.js`, `scripts/test-crypto.js` (11 test offline).
Penyimpanan 3 file chmod 600: `data/accounts.json` (identitas), `config/secret-<user>.json`
(passkey PEM + master key + Ed25519 seed + `party`), `config/session-<user>.json`
(accessToken/csrfToken/cookies/partyId).

---

## ✅ EKSEKUSI LIVE BERHASIL (Sep 1 2026) — akun asli, party ke-bind

Akun nyata: `indomierendang`, userId `6218f5b9...`,
partyId `indomierendang::1220af662a86241d22b8d13abb1f8b6d2425775d888f98b97e1b9f361e97c2fa46de`.
Poin awal setelah register + bind: **140 confirmed + 50 pending**.

### 3 hal yang WAJIB dan tidak ketahuan dari recon awal

**1. `masterEncryptedSigningKey` = enkripsi RAW SCALAR 32 byte, BUKAN PKCS8 DER**
```
400 — masterEncryptedSigningKey must be 48 bytes (32-byte key + 16-byte GCM tag)
```
Tembakan pertama gagal karena yang dienkripsi PKCS8 DER (~150 B). Ambil raw scalar:
```js
const rawScalar = Buffer.from(privateKey.export({format:'jwk'}).d, 'base64url'); // 32 B
```
Catat bedanya: field `masterEncryptedEd25519PrivateKeyPkcs8` **tetap** PKCS8 (namanya menyebutkan itu)
→ ciphertext 64 B. Jangan pukul rata; ikuti nama field. Ukur semua sebelum kirim:
signingKey ct = 48 B, ed25519 ct = 64 B, publicSigningKey = 33 B, publicEd25519Key = 32 B, IV = 12 B,
passwordSalt = 32 B.

**2. Header `X-Canton-Wallet-Client-Version: 0.0.106` WAJIB di SEMUA `/api/v1/*`**
Tanpa ini semua endpoint balas `401 not authenticated` walau Bearer token valid & belum expired
(sudah dibuktikan dengan decode payload JWT: `exp` masih di masa depan). Sumbernya interceptor bundle:
```js
Hr = "X-Canton-Wallet-Client-Version"; Yr = "0.0.106";
onRequest({request}) { request.headers.set(Hr, Yr); ... }
```
Nilai versinya bisa dicek live di `GET /api/v1/system/network/status` → `backendBuild.releaseVersion`.

**3. Party binding 3 langkah + WAJIB login ulang** (fungsi `Ql` di bundle)
```
POST /api/v1/wallet/parties/topology/generate {publicKeyBase64, partyHint: username}
   → {partyId, fingerprint, multiHash, topologyTransactions}
sig = ed25519_sign(Buffer.from(multiHash,'base64'))       // 64 byte → base64
POST /api/v1/wallet/parties/topology/submit {signatureBase64, fingerprint, topologyTransactions}
   → {partyId}
```
`publicKeyBase64` = Ed25519 public raw 32 B base64. `partyHint` = username →
`partyId = <username>::1220<sha256(pub)>`.

**Urutan wajib**: `register → bind-party → login → endpoint lain`. Access token yang dicetak SEBELUM
binding tidak memuat `party_id`, jadi `/wallet/assets` tetap `401 user has no party bound` meski
`/wallet/parties` sudah menampilkan party-nya. Buktikan dengan decode payload JWT baru.

### Status endpoint SESUDAH rantai lengkap (terverifikasi)
| Endpoint | Hasil |
|---|---|
| `GET /wallet/parties` | 200 — `isPrimary:true`, `source:"generated"` |
| `GET /wallet/balances?partyId=` | 200 — `source:"participant_projection"` |
| `GET /wallet/holdings?partyId=` | 200 — `[]` |
| `GET /wallet/assets` | 200 (**setelah relogin**) — CC native + capabilities |
| `GET /wallet/rewards/summary` | 200 — `confirmedPoints`, `pendingPoints`, `totalPaidCc` |
| `GET /wallet/invites/code` | 200 — `{"codes":[]}` (akun baru belum dapat kode) |
| `GET /system/features/me` | 200 — `wallet.party_import`, `wallet.traffic_billing.core` |
| `GET /auth/me` | **tetap 401** — lihat catatan di bawah |

### `/auth/me` tetap 401 walau semua endpoint lain OK — BUKAN blocker
Kemungkinan `/me` butuh cookie sesi browser yang tidak terbit di alur pure-API (cookie jar kosong
sepanjang alur). Fungsinya sudah tergantikan penuh:
- `partyId` → dari `GET /wallet/parties`
- refresh token → dari `login/finish` (passkey), bukan dari `/me`
- `party_id` juga sudah ada di payload JWT

Jadi hapus `/me` dari jalur kritis; jangan habiskan waktu mengejarnya. Koreksi untuk catatan lama di
file ini yang menyebut "token refresh = `GET /api/v1/auth/me`" — di praktik pure-API, refresh
dilakukan lewat `login/begin` + `login/finish` dengan passkey software.

### Blocker yang tersisa (update)
1. **Invite code tetap WAJIB** — satu kode = satu akun.
2. ~~WebAuthn passkey~~ → **TERPECAHKAN & TERBUKTI LIVE**.
3. **Tasks page masih "coming soon"** — belum ada poin repeatable.
4. **Faucet disabled** di mainnet.

Jadi Lattice sekarang bisa didaftarkan penuh secara otomatis, tapi belum ada mesin poin
berulang — nilainya masih di poin register + referral (invite code milik akun sendiri) saja.


## Verdict
Project legitimate (Canton Network official), sistem rewards point udah running walau kecil. Tapi ada 3 blocker berat untuk farming massal. Butuh **1 invite code** untuk test flow lengkap dari dalem dan lihat nilai poin sebenarnya. Re-check lagi setelah tasks page live + faucet mainnet aktif.