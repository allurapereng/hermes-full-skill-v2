# TitanX Dual-Signing Waitlist Bot (Daml-Perp Protocol)

Platform API: `https://testnet-api.titanx.cc`
Referral endpoint frontend: `https://waitlist.titanx.cc/?ref=CODE`

## Auth Flow

### 1. EVM Session Auth

Generate Ed25519 keypair (`@noble/ed25519`), sign auth message with EVM wallet, POST to `/v1/auth/session`.

**Auth message format** (`Daml-Perp-Session-Auth v=2` with `padField`):
```
Daml-Perp-Session-Auth v=2
scheme:       evm
credential:   0x{wallet_address}
sessionPubKey: {ed25519_pubkey_hex}
expiry:       {ISO_date_5_days}
maxNotional:  1000000.0000000000
userNonce:    {BigInt_based_nonce}
label:        
```

**Session headers returned**: `sessionId`, `accountId`

### 2. Dual-Signing System

Every POST request requires TWO signatures:

#### Layer 1: Canonical → `X-Session-Sig`
Padded format (`padField` = `${key}:`.padEnd(14, ' ') + String(value)):
```
Daml-Perp-Referral-Bind v=1      ← atau canonical type lain
sessionId:     {sid}
code:          {ref_code}        ← WAJIB lowercase!
nonce:         {nonce}
ts:            {ISO_timestamp}
```
Signed with Ed25519 private key.

#### Layer 2: Envelope → `X-Request-Sig`
**Plain format** (`key: value` with 1 space, NO padField):
```
Daml-Perp-Request v=2
aud: rest
origin: https://testnet-api.titanx.cc
session: {sid}
conn: 
method: POST
path: /v1/me/referral/bind
query: 
body: {sha256hex_of_JSON_stringified_body}
ts: {ISO_timestamp}
nonce: {different_nonce_from_canonical}
expires: 
```
Signed with the SAME Ed25519 private key.

#### Headers sent:
```
X-Session-Id: {sid}
X-Session-Sig: {ed25519_signature_of_canonical_hex}
X-Request-Ts: {ts}
X-Request-Nonce: {nonce}
X-Request-Sig: {ed25519_signature_of_envelope_hex}
Content-Type: application/json
```

### 3. Endpoints

| Method | Path | Body | Canonical Type |
|--------|------|------|---------------|
| POST | `/v1/auth/session` | `{ scheme, message, signature }` | — (EVM sign, not dual-sign) |
| POST | `/v1/me/referral/bind` | `{ code, nonce, ts }` | `Daml-Perp-Referral-Bind v=1` |
| POST | `/v1/me/username` | `{ username, showOnLeaderboard, nonce, ts }` | `Daml-Perp-Username-Set v=1` |
| POST | `/v1/me/social` | `{ twitter, telegram, nonce, ts }` | `Daml-Perp-Social-Set v=1` |
| GET | `/v1/waitlist/position` | — | read-only |

## Social Endpoint Detail

`POST /v1/me/social`

- **Canonical**: `Daml-Perp-Social-Set v=1` with fields: `sessionId`, `twitter`, `telegram`, `nonce`, `ts`
- **Body**: `{ twitter: "handle_without_@", telegram: "handle_without_@", nonce, ts }`
  - Twitter handle: plain string, NO @ symbol, NO URL — just username
  - Telegram handle: plain string, NO @ symbol — just username
  - Both `nonce` and `ts` must be in the body object too
- Canonical body SHA: `sha256(JSON.stringify(body))`

## Username Generator Strategy (Organic)

Pattern: `Adjective + Noun + 2digit` → `SwiftTiger12`

Adjectives pool (~80): Swift, Silent, Rapid, Brave, Calm, Fierce, Lucky, Noble, Sharp, Bold, Crafty, Eager, Frosty, Golden, Happy, Jolly, Keen, Lively, Mighty, Neat, Proud, Quick, Rusty, Shiny, Smooth, Steady, Sunny, Tough, Vivid, Wise, Agile, Clever, Daring, Elite, Fancy, Grand, Humble, Iron, Jade, Lunar, Magic, Nova, Omega, Pearl, Quiet, Royal, Super, Turbo, Ultra, Velvet, Amber, Bliss, Crisp, Drift, Ember, Frost, Gleam, Haven, Jazz, Karma, Lush, Mint, Pulse, Ridge, Silk, Tide, Unity, Vibe, Warp, Zeal

Nouns pool (~70): Tiger, Falcon, Wolf, Eagle, Lion, Bear, Hawk, Panther, Shark, Phoenix, Cobra, Dragon, Fox, Jaguar, Owl, Puma, Raven, Serpent, Titan, Viper, Arrow, Blade, Bolt, Crest, Dawn, Edge, Flame, Glide, Horn, Knife, Lance, Mist, Peak, Quest, Ridge, Saber, Storm, Sword, Thorn, Wave, Wing, Axe, Beam, Claw, Dart, Flux, Gale, Haze, Kite, Nest, Pond, Reef, Sage, Tusk, Vine, Ward, Yarn, Zinc, Cove, Fern

Random handle generator for social: `prefix_6randomChars` → `x_a8f3k2`, `tg_91bex7`

## Multi-Ref-Code Organic Distribution

Shuffle ref code array per-batch, then round-robin:
```js
function pickRefCode(accountIndex, refCodes) {
  const shuffled = [...refCodes].sort(() => Math.random() - 0.5);
  return shuffled[accountIndex % refCodes.length];
}
```
This prevents sequential blocks and makes distribution look organic.

## Proxy Pattern for Batch Ops

- Use `https-proxy-agent` (`HttpsProxyAgent`)
- Assign by `accountIndex % proxyList.length`
- On SSL error (EPROTO, TLS version mismatch, socket disconnect), fallback to next proxy in list cyclically
- If all proxies fail for a given account, run without proxy
- Proxy format: `http://user:pass@host:port`

**Known proxy failure modes**:
- `EPROTO / wrong version number` — proxy is HTTP-only, doesn't support HTTPS CONNECT tunnel
- `socket disconnected before secure TLS` — proxy timed out or dropped connection
- `timeout` — proxy too slow

## Module Format

Use `package.json` with `"type": "module"` so `.js` files can use `import` syntax (cleaner than `.mjs` extension):

```json
{
  "type": "module",
  "dependencies": {
    "ethers": "^6.0.0",
    "@noble/ed25519": "^2.0.0",
    "axios": "^1.6.0",
    "https-proxy-agent": "^7.0.0"
  }
}
```

## Dependency Versions & API Surface

**`@noble/ed25519` v2 API changes** (from v1):
- `randomSecretKey()` → `randomPrivateKey()`
- Export surface: `CURVE`, `ExtendedPoint`, `Point`, `etc`, `getPublicKey`, `getPublicKeyAsync`, `sign`, `signAsync`, `utils`, `verify`, `verifyAsync`
- `utils` exports: `getExtendedPublicKeyAsync`, `getExtendedPublicKey`, `randomPrivateKey`, `precompute`