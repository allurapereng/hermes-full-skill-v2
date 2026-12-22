# Nuxaris — Full Architecture (Reverse-Engineered from JS Bundle)

## Date
August 13, 2026

## App
- Frontend: `https://app.nuxaris.com/`
- Auth API: `https://auth.nuxarisapiv1.xyz`
- Bridge API: `https://nuxarisapiv1.xyz/api/bridge`
- JS Bundle: `/static/js/main.*.js` (1.7 MB)

## Wallet Type: NON-CUSTODIAL (Client-Side)

Private key generated in browser via `crypto.getRandomValues()`. Never sent to server. Encrypted in IndexedDB vault with user password.

## Key Derivation (Ed25519 via SLIP-0010)

### Default (random key):
```
privateKey = crypto.getRandomValues(new Uint8Array(32))
publicKey = ed25519.getPublicKey(privateKey)
publicKeyHex = hex(publicKey)
fingerprint = "1220" + hex(sha256(publicKey))
```

### With mnemonic (import):
```
seed = PBKDF2-SHA512(mnemonic, "mnemonic" + passphrase, 2048, 64)
key = SLIP-0010_DERIVE(seed, "m/44'/6767'/0'/0'/0'")
privateKey = key.slice(0, 32)
chainCode = key.slice(32, 64)
```

- Coin type: `6767` (custom Nuxaris)
- Ed25519 curve (same as Solana)
- Fingerprint format: identical to Rocky (`1220` + SHA256(publicKey))
- Party ID: `nuxaris-user-{accountId[0:12]}::{fingerprint}`

## Complete Registration Flow (10 Steps)

### Step 1: Register
```
POST /api/auth/register
Body: { username, email, invite_code }
Auth: NONE
Response: {} (empty = success)
```

### Step 2: Verify Email (OTP)
```
POST /api/auth/verify-email
Body: { email, token: OTP_CODE }
Auth: NONE
Response: { access_token, refresh_token, user }
```

### Step 3: Generate Keys (client-side)
```javascript
const privateKey = crypto.getRandomValues(new Uint8Array(32));
const publicKey = ed25519.getPublicKey(privateKey);
const publicKeyHex = hex(publicKey);
```

### Step 4: Wallet Init
```
POST /api/auth/wallet/init
Headers: Authorization: Bearer ***access_token***
Body: { publicKeyHex }
Response: { toSign: [{ index, hash }, ...] }
```

### Step 5: Sign Topology Hashes
```javascript
const signatures = toSign.map(t => ({
  index: t.index,
  signature: hex(ed25519.sign(hexToBytes(t.hash), privateKey))
}));
```

### Step 6: Submit Topology
```
POST /api/auth/wallet/topology-submit
Headers: Authorization: Bearer ***access_token***
Body: { signatures }
Response: { waitMs }
```

### Step 7: Wait
```javascript
await new Promise(r => setTimeout(r, waitMs || 10000));
```

### Step 8: Preapproval Prepare
```
POST /api/auth/wallet/preapproval/prepare
Headers: Authorization: Bearer ***access_token***
Body: {} (empty)
Response: { hashB64, ... }
```

### Step 9: Sign Preapproval Hash
```javascript
const signature = hex(ed25519.sign(base64ToBytes(hashB64), privateKey));
```

### Step 10: Preapproval Execute
```
POST /api/auth/wallet/preapproval/execute
Headers: Authorization: Bearer ***access_token***
Body: { signature }
```

## Login (for existing accounts)

### Method 1: Email + Password
```
POST /api/auth/login
Body: { email, password }
Response: { access_token, refresh_token, user }
```

### Method 2: Wallet Key (no password needed)
```
POST /api/auth/challenge
Body: { email }
Response: { nonce }

POST /api/auth/login-key
Body: { email, nonce, signature }
```
Challenge nonce MUST be prefixed with `"nuxaris-login:"` before signing.

## Vault Storage (IndexedDB)

Keys encrypted with AES-GCM using user password:
```
Key: PBKDF2-SHA256(password, salt, 600000 iterations)
Algorithm: AES-GCM, 256-bit key, 128-bit tag
Additional data: "nuxaris-vault:v1:{accountId}"
```

Vault record:
```json
{
  "version": 1,
  "accountId": "uuid",
  "publicKeyHex": "...",
  "fingerprint": "...",
  "salt": "...",
  "iv": "...",
  "ciphertext": "...",
  "kdf": { "name": "PBKDF2-SHA256", "iterations": 600000 }
}
```

Decrypted payload: `{ v: 1, privateKeyHex: "...", mnemonic: "..." }`

## Rocky vs Nuxaris Comparison

| Aspect | Rocky | Nuxaris |
|--------|-------|---------|
| Key generation | mnemonic → PBKDF2 → slice(0,32) | Random 32 bytes (default) or SLIP-0010 |
| Derivation path | None (direct slice) | m/44'/6767'/0'/0'/0' |
| Coin type | None | 6767 |
| Curve | Ed25519 | Ed25519 |
| Fingerprint | 1220 + SHA256(publicKey) | 1220 + SHA256(publicKey) |
| Party ID | rockywallet-{username}::{fp} | nuxaris-user-{id12}::{fp} |
| Password in register | Yes (fixed: Oreo0909@) | No (password optional) |
| Auth flow | Register + Login (password) | Register + Verify OTP (token) |
| Wallet init | Onboarding prepare/complete | Single init + topology-submit |
| Login challenge | N/A | "nuxaris-login:" prefix required |
| Storage | localStorage (token) + file (registered.json) | localStorage (token) + IndexedDB (vault) |

## Output Format (registered.json for Nuxaris)

```json
{
  "accountId": "uuid-from-server",
  "username": "randomname",
  "email": "user@domain.com",
  "inviteCode": "CODE",
  "mnemonic": "12-word BIP39 phrase (optional)",
  "privateKey": "64-char hex",
  "publicKeyHex": "64-char hex",
  "fingerprint": "1220...64-chars...",
  "partyId": "nuxaris-user-{id12}::{fingerprint}",
  "access_token": "...",
  "refresh_token": "...",
  "registered_at": "ISO8601"
}
```

## Email Source
- xrouter.biz.id (7 domains: rakitaja.web.id, rakitaja.my.id, rakitaja.biz.id, ghaniku.my.id, gmol.my.id, oprekrouter.web.id, ruangproduk.web.id)
- Same service used by Rocky bot
- OTP arrives in <8 seconds

## Security Notes
- private key NEVER sent to server
- mnemonic NEVER sent to server
- Only publicKeyHex sent to server (via wallet/init)
- Vault encryption uses Web Crypto API (PBKDF2-SHA256, AES-GCM)
- Login challenge prevents replay: "nuxaris-login:" prefix check