# TitanX EVM Waitlist — Daml-Perp Dual-Layer Signing

## Platform
- **URL:** https://waitlist.titanx.cc/
- **API Base:** `https://testnet-api.titanx.cc`
- **Referral code format:** alfanumerik, case-insensitive (API pakai `.trim().toLowerCase()`)

## Flow Registrasi (EVM-only, tanpa email/password)

### 1. Generate Keypair
- **EVM Wallet:** EOA random (`ethers.Wallet.createRandom()`)
- **Session Key:** Ed25519 keypair (`@noble/ed25519` — `ed.utils.randomSecretKey()` untuk generate, `ed.getPublicKeyAsync()` untuk pubkey)

### 2. Auth Session → `POST /v1/auth/session`
Build **`Daml-Perp-Session-Auth v=2`** message:
```
Daml-Perp-Session-Auth v=2
scheme:       evm
credential:   <evm_address_lowercase>
sessionPubKey:<ed25519_pub_hex>
expiry:       <ISO_8601 +5hari>
maxNotional:  1000000.0000000000
userNonce:    <BigInt(Date.now() * 1_000_000)>
label:        
```

Setiap field **WAJIB** `padField(key, 14)` — key di-pad pake spasi sampai kolom 14, spasi antara key dan value bukan tab.
```
function padField(key, value) {
  return `${key}:`.padEnd(14, ' ') + String(value);
}
```

**Signing:** Sign message dengan EIP-191 personal_sign via EVM wallet `wallet.signMessage(msg)`.

**Request body:**
```json
{
  "scheme": "evm",
  "message": "<full_session_auth_message>",
  "signature": "<hex_signature_tanpa_0x>"
}
```

**Response:** `{ sessionId, accountId, party?, expiresAt, maxNotional? }`

### 3. Bind Referral → `POST /v1/me/referral/bind`
**DUAL-LAYER SIGNING** — dua signature Ed25519 pake session key:

#### Layer 1: X-Session-Sig — Canonical Message
Build **`Daml-Perp-Referral-Bind v=1`**:
```
Daml-Perp-Referral-Bind v=1
sessionId:    <session_id>
code:         <referral_code_lowercase>
nonce:        <Date.now()>
ts:           <ISO_8601>
```
Sign dengan Ed25519 → `X-Session-Sig: <hex>` header.

#### Layer 2: X-Request-Sig — Request Envelope
Build **`Daml-Perp-Request v=2`** — NOTIF: pake **plain template literal**, BUKAN padField!
```
Daml-Perp-Request v=2
aud: rest
origin: https://testnet-api.titanx.cc
session: <session_id>
conn: 
method: POST
path: /v1/me/referral/bind
query: 
body: <sha256_hex_of_json_body>
ts: <ISO_8601>
nonce: <Date.now()>
expires: 
```
Sign dengan Ed25519 → `X-Request-Sig: <hex>` header.

**Body:** `{ "code": "<lowercase>", "nonce": "...", "ts": "..." }`

**Headers WAJIB:**
```
X-Session-Id: <session_id>
X-Session-Sig: <ed25519_hex>
X-Request-Ts: <ISO_8601>
X-Request-Nonce: <string>
X-Request-Sig: <ed25519_hex>
Content-Type: application/json
```

### 4. Set Username → `POST /v1/me/username`
Sama persis kayak referral bind, tapi canonical message berbeda:

Build **`Daml-Perp-Username-Set v=1`**:
```
Daml-Perp-Username-Set v=1
sessionId:    <session_id>
username:     <string>
show:         false
nonce:        <Date.now()>
ts:           <ISO_8601>
```

Body: `{ "username": "...", "showOnLeaderboard": false, "nonce": "...", "ts": "..." }`

### 5. Cek Posisi → `GET /v1/waitlist/position`
Request envelope method = GET, body = `sha256("")` = `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

### Endpoint Lengkap
| Method | Path | Signed | Deskripsi |
|--------|------|--------|-----------|
| POST | `/v1/auth/session` | EVM signed | Login + dapet sessionId |
| POST | `/v1/me/referral/bind` | Ed25519 dual | Bind kode referral |
| POST | `/v1/me/username` | Ed25519 dual | Set username |
| GET | `/v1/waitlist/position` | Ed25519 dual | Cek posisi waitlist |
| GET | `/v1/me/account` | Ed25519 dual | Info akun |
| POST | `/v1/me/referral/claim` | Ed25519 dual | Claim reward |
| GET | `/v1/me/referral/referees` | Ed25519 dual | List referal |
| GET | `/v1/me/referral/earnings` | Ed25519 dual | Riwayat earning |
| POST | `/v1/me/social` | Ed25519 dual | Link social |

## Pitfalls & Catatan
1. **ENDPOINT DUMMY YANG GAGAL:** `/v1/referral/bind` (tanpa `/me/`) — 404. Yang bener: **`/v1/me/referral/bind`**.
2. **Request envelope pakai PLAIN TEMPLATE** (`\`aud: ${aud}\``), BUKAN `padField`. Kalo pake padField, signature verification gagal.
3. **Origin di request envelope:** `https://testnet-api.titanx.cc`, BUKAN `https://waitlist.titanx.cc`.
4. **Referral code lowercase** di canonical message (`e.trim().toLowerCase()`).
5. **Nonce antar langkah harus BEDA** — pake `Date.now() + 1`, `Date.now() + 2`, dst.
6. **Package:** `@noble/ed25519` — fungsi generate keypair = `ed.utils.randomSecretKey()` (BUKAN `randomPrivateKey`).
7. **Session expiry:** 5 hari (432.000.000 ms). Kalo expired, harus login ulang.
8. **JS Bundle sumber riset:** `main-CCsgeQLv.js` (utama), `session-Do1Kj8IY.js` (fungsi signing).