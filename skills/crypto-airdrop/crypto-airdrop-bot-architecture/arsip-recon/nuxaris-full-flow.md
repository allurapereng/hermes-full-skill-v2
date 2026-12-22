# Nuxaris — Complete Registration & Wallet-Creation Flow

Session: 2026-08-13. Verified by exercising the real flow against `https://app.nuxaris.com` / `https://auth.nuxarisapiv1.xyz`.

## Base URLs

| Purpose | URL |
|---|---|
| Frontend | `https://app.nuxaris.com/` |
| Auth API | `https://auth.nuxarisapiv1.xyz` |
| Bridge API | `https://nuxarisapiv1.xyz/api/bridge` |

## End-to-end flow

```text
POST /api/auth/register                  (public)
  body: { username, email, invite_code }
  success 201: { message, account: { id, username, email, status: "unverified" } }
  failure 400: { error: "Invalid invite code" } |
              { error: "username, email and invite_code are required" }
  → Server sends a 6-digit OTP to email.

POST /api/auth/verify-email              (public)
  body: { email, token }
  success 200: { message, access_token, refresh_token, user }
  failure 400: { error: "Invalid or expired verification code" }

Generate mnemonic + Ed25519 key (client-side, locally):
  mnemonic  = BIP39 12-word phrase
  seed      = PBKDF2-SHA512(mnemonic, "mnemonic", 2048, 64 bytes)
  master    = HMAC-SHA512("ed25519 seed", seed)
  privateKey= SLIP-0010 derive path m/44'/6767'/0'/0'/0'
  publicKey = ed25519.getPublicKey(privateKey)
  publicKeyHex = hex(publicKey)
  fingerprint  = "1220" + hex(sha256(publicKey))
  accountId    = UUID returned in user.id
  partyId      = "nuxaris-user-" + accountId.replace("-","").substring(0,12) + "::" + fingerprint

POST /api/auth/wallet/init               (requires Bearer access_token)
  body: { publicKeyHex }
  success: { toSign: [{ index, hash }, ...] }

Sign each hash:
  signature = hex(ed25519.sign(hexToBytes(hash), privateKey))

POST /api/auth/wallet/topology-submit    (requires Bearer access_token)
  body: { signatures: [{ index, signature }, ...] }
  success: { waitMs: 10000 }

Wait waitMs (default ~10s).

POST /api/auth/wallet/preapproval/prepare (requires Bearer access_token)
  body: {}
  success: { hashB64 }

Sign hashB64:
  signature = hex(ed25519.sign(base64ToBytes(hashB64), privateKey))

POST /api/auth/wallet/preapproval/execute (requires Bearer access_token)
  body: { signature }
  success: wallet activated

GET /api/auth/me                         (requires Bearer access_token)
  success: { user: { id, username, email, canton_party_id, canton_ready } }
```

## Key derivation details

| Step | Value |
|---|---|
| Mnemonic | BIP39, 12 words |
| Seed | `PBKDF2-SHA512(mnemonic, "mnemonic", 2048, 64)` |
| Master | `HMAC-SHA512("ed25519 seed", seed)` |
| Curve | Ed25519 (`@noble/curves/ed25519`) |
| Derivation | SLIP-0010 path `m/44'/6767'/0'/0'/0'` |
| Fingerprint | `"1220" + hex(SHA-256(publicKey))` |
| Party ID | `"nuxaris-user-" + accountId.replaceAll("-","").slice(0,12) + "::" + fingerprint` |

## Output JSON schema

```json
{
  "accountId": "uuid",
  "username": "Whale2earn",
  "email": "iqbalyanor@gmail.com",
  "inviteCode": "14F95856BD",
  "mnemonic": "word1 word2 ... word12",
  "privateKey": "64-hex-char",
  "publicKeyHex": "64-hex-char",
  "fingerprint": "1220...",
  "partyId": "nuxaris-user-...::1220...",
  "canton_party_id": "from /api/auth/me",
  "canton_ready": true,
  "access_token": "...",
  "refresh_token": "...",
  "registered_at": "2026-08-13T..."
}
```

## Verified observations

- `POST /api/auth/register` returns HTTP 201 with account object on success; invite code is consumed at this step.
- OTP is a 6-digit numeric code sent by email.
- `POST /api/auth/challenge` returns a nonce even for unknown emails (anti-enumeration); it cannot be used to infer whether an email is registered.
- `POST /api/auth/login` uses `{ email, password }`.
- `POST /api/auth/login-key` uses `{ email, nonce, signature }`; the nonce is prefixed with `"nuxaris-login:"` and the signer must reject signing transaction hashes that carry this prefix.
- `GET /api/auth/account-state` is not reachable via GET on the auth origin; it may be exposed elsewhere or require a different method.

## Pitfalls

- Do not assume the email exists just because `/api/auth/challenge` returns a nonce.
- Verify OTP in the same session; do not refresh or restart the flow, or the access/refresh tokens must be persisted to continue wallet creation.
- Wallet signing expects raw byte signing: hex-decode the `hash`, sign, then hex-encode the signature. For `hashB64`, base64-decode before signing.
- Keep invite-code consumption in mind: a successful register consumes the code even if OTP verification later fails.
- The vault in the official frontend encrypts keys with a user password via IndexedDB; a headless bot should store secrets locally in a JSON file with restrictive permissions, not send them to any server.

## Dependencies for reproduction

```json
{
  "bip39": "^3.1.0",
  "@noble/curves": "^1.6.0",
  "@noble/hashes": "^1.6.0"
}
```
