# Web3 Waitlist Bot — JS Bundle Reverse Engineering

## Class Pattern

Reverse-engineer a Web3 waitlist/dapp website that uses WalletConnect/Reown by downloading and analyzing its JS bundles, then building an automated Node.js registration bot (EVM wallet + Ed25519 session keys + referral binding).

## Flow

```
1. Scrape HTML → find <script> or <link> CSS/JS bundles
2. Download JS bundles with curl
3. Extract:
   - API base URL
   - Auth mechanism (EVM personal_sign vs Auth0 vs JWT)
   - Session key type (Ed25519 vs secp256k1)
   - Signing message format
   - API endpoint paths
   - Referral code format (uppercase/lowercase, min/max length, pattern)
4. Build Node.js bot
5. Test with 1 account → fix → scale to N accounts
```

## Step-by-Step: JS Bundle Analysis

### 1. Get HTML + JS bundle paths

```bash
# Get the HTML to find JS bundles
curl -sL "https://example.com/?ref=ABCD1234" | grep -oP 'src="[^"]*\.js"' | sort -u

# Look for main entry point (Vite/Rolldown generates main-*.js)
```

### 2. Download & search critical patterns

```bash
# Download main bundle
curl -sL "https://example.com/assets/main-XXXXX.js" -o main.js

# Search for API endpoints
grep -oP 'https?://[^/]+api[^"'"'"']*' main.js | sort -u

# Search for auth/session/key patterns
grep -oP 'scheme|credential|session|Ed25519|personal_sign|sessionPubKey' main.js | sort -u

# Search for auth message templates  
grep -oP 'Daml-Perp|Session-Auth|Referral-Bind|Username-Set' main.js | sort -u
```

### 3. Watch out for Rolldown/Vite modulepreload pattern

Modern Vite + Rolldown generates a dependency array (`__vite__mapDeps`) and many modulepreload links. The real imports are in the modulepreload targets, not just the main entry:

```html
<script type="module" crossorigin src="/assets/main-CCsgeQLv.js"></script>
<link rel="modulepreload" crossorigin href="/assets/session-Do1Kj8IY.js">
<link rel="modulepreload" crossorigin href="/assets/referral-Ch0RQeOa.js">
```

Download ALL modulepreload targets — they contain critical business logic split across files.

### 4. Key signals to grep for in bundles

| Signal | What it reveals |
|--------|-----------------|
| `scheme:` | Auth type: `evm`, `canton`, `jwt`, `auth0` |
| `Ed25519` | Session key algorithm |
| `personal_sign` / `signMessage` | EVM signing method |
| `Daml-Perp-Session-Auth` | Auth message format |
| `Daml-Perp-Referral-Bind` | Referral bind message format |
| `Daml-Perp-Username-Set` | Username set message format |
| `testnet-api` / `devnet` / `stage` | API environment URLs |
| `walletConnectProjectId` | WC project ID for Reown |
| `/v1/auth/session` | Session creation endpoint |
| `/v1/referral/` or `/v1/profile/twitter` | Referral/username endpoints |
| `signedReferralBind` | Signed request function name |
| `maxNotional` | Trading limit parameter |
| `fingerprintBound` | Wallet binding indicator |

### 5. Extract message format from obfuscated code

Auth message format example (TitanX):

```
Daml-Perp-Session-Auth v=2
scheme:        evm
credential:    0x<address>
sessionPubKey: <ed25519_pub_hex>
expiry:        <ISO_8601>
maxNotional:   <decimal_str>
userNonce:     <timestamp_ms>
label:         
```

Look for template functions that build strings like:

```javascript
D('scheme', e.scheme),
D('credential', e.credential),
```

The `D(key, value)` function is a local helper that pads to 14 characters:
```javascript
function D(k, v) { return `${k}:`.padEnd(14, ' ') + String(v); }
```

### 6. Signing flow

**EVM:**
1. Generate Ed25519 keypair in browser (WebCrypto or @noble/ed25519)
2. Build auth message
3. Sign with `personal_sign` (EIP-191):
   ```javascript
   const signature = await wallet.signMessage(utf8Message);
   // Result: 0x... — strip 0x before sending
   ```
4. POST to `/v1/auth/session` with `{ scheme, message, signature }`

**Ed25519 session signing (for subsequent requests):**
```javascript
const sig = await ed.signAsync(textEncoder.encode(canonicalMsg), edPrivateKey);
const sigHex = Buffer.from(sig).toString('hex');
headers = { 'X-Session-Id': sessionId, 'X-Session-Sig': sigHex };
```

## Node.js Bot Architecture

### Dependencies
```json
{
  "dependencies": {
    "ethers": "^6",
    "@noble/ed25519": "^2",
    "axios": "^1"
  }
}
```

### Note on @noble/ed25519 v2+ exports
```javascript
import * as ed from '@noble/ed25519';

// Generate keypair
const privKey = ed.utils.randomSecretKey();  // NOT randomPrivateKey
const pubKey = await ed.getPublicKeyAsync(privKey);

// Sign
const sig = await ed.signAsync(messageBytes, privKey);

// Verify
const ok = await ed.verifyAsync(sig, messageBytes, pubKey);
```

### Data model (JSON output)
```json
{
  "generatedAt": "ISO_8601",
  "referralCode": "OWNER_REF_CODE",
  "total": 20,
  "success": 20,
  "failed": 0,
  "accounts": [
    {
      "index": 1,
      "username": "prabowosipp",
      "address": "0x...",
      "privateKey": "0x...",
      "ed25519PrivateKey": "hex",
      "ed25519PublicKey": "hex",
      "sessionId": "hex64",
      "accountId": "acct-...",
      "party": null,
      "expiresAt": "ISO_8601",
      "referralBound": true,
      "referralData": {},
      "usernameSet": true,
      "usernameData": {}
    }
  ]
}
```

### Username rules
- Format: `/^[a-z0-9_-]{3,32}$/`
- Lowercase only
- Letters, numbers, underscore, hyphen
- 3–32 characters

### Rate limiting
- Add 1-3 second delay between accounts
- Nonces must be incrementing (use `max(lastNonce + 1, Date.now())`)
- Session expiry default: 5 days

## Common Pitfalls

### 1. API endpoint might be different between waitlist & main exchange
The waitlist site might use different API paths than the actual exchange. Test with curl first:
```bash
curl -sL -o /dev/null -w "HTTP %{http_code}" -X POST \
  "https://testnet-api.example.com/v1/referral/bind" \
  -H "Content-Type: application/json" \
  -d '{"code":"TEST"}'
```
If 404, the endpoint may only exist on production or at a different path.

### 2. referral/bind and username/set might not exist on testnet
Some platforms only expose these endpoints on the **production mainnet API**, not on testnet/staging. Registration and session creation may work, but referral binding fails with 404.

### 3. Referral tracking via URL query parameter
On some platforms, referral doesn't need explicit binding — it's tracked via the URL `?ref=CODE` query parameter when the user first visits. Each account that registers through that link automatically counts as a referral.

### 4. Session reuse
Store `sessionId` + Ed25519 keypair for each account. Sessions are valid for ~5 days. Re-use them instead of re-authenticating.

## Reference: TitanX Waitlist (2026-09-24)

| Property | Value |
|----------|-------|
| Site | `https://waitlist.titanx.cc/` |
| API Base | `https://testnet-api.titanx.cc` |
| Auth | EVM personal_sign → Ed25519 session |
| WalletConnect ID | `ce371163b2e9078bdc94ba6b9051d7db` |
| Auth0 Domain | `auth.titanx.cc` |
| Auth0 Client ID | `zqRjNoHqTNx0PTVMbFL9bghbJUMqRvrF` |
| Default Referral | `TITANX` |
| Username Regex | `/^[a-z0-9_-]{3,32}$/` |
| Session Expiry | 5 days |
| Max Notional | 1,000,000 |

### Working Endpoints (testnet)
- ✅ `POST /v1/auth/session` — EVM auth, returns sessionId + accountId
- ❌ `POST /v1/referral/bind` — 404 on testnet (production only?)
- ❌ `POST /v1/username/set` — 404 on testnet (production only?)

## Username Name Banks

For Indonesian-themed waitlist bots, a bank of ~20+ names works well:

```javascript
const USERNAMES = [
  'prabowosipp', 'agungmakelar', 'bagasputra', 'dimaspratama',
  'farhanhidayat', 'gilangramadhan', 'habibsetiawan', 'indrapermana',
  'jokowisutrisno', 'kusumasatriya', 'leonardohutasoit', 'mangkuwilaga',
  'natanprabawa', 'panglimasilitonga', 'radenkusumo', 'sartowidodo',
  'teukuumar', 'udinpurnama', 'wahyusaputra', 'zamzami'
];
```

Rules:
- No numbers
- All lowercase
- 3-32 chars
- Variative (no repeating prefixes)
- Indonesian cultural resonance