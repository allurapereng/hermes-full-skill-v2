# TitanX Social Endpoint & Dual Signing Reference

## Social Endpoint

**Endpoint**: `POST /v1/me/social`
**Body**: `{ twitter: "handle", telegram: "handle", nonce: "...", ts: "..." }`
**Canonical label**: `Daml-Perp-Social-Set v=1`
**Canonical fields**: sessionId, twitter, telegram, nonce, ts (all via padField)

Rules:
- Telegram handle: **tanpa karakter `@`** (pakai `@` → `telegram_invalid`)
- Canonical dan body harus punya field yang **sama persis**
- Instagram (`instagram`) belum dikonfirmasi bisa dipake

## Dual Signing System (TitanX)

### Layer 1: Canonical → `X-Session-Sig`
Format: `padField(key, value)` = `${key}:`.padEnd(14, ' ') + String(value)

Session Auth (v2) — signed w/ EIP-191 wallet.signMessage():
```
Daml-Perp-Session-Auth v=2
scheme:        evm
credential:    0x... (EVM address lowercase)
sessionPubKey: {ed25519 pub key hex}
expiry:        {ISO date +5 days}
maxNotional:   1000000.0000000000
userNonce:     {BigInt(Date.now() * 1_000_000)}
label:         
```

Referral Bind (v1):
```
Daml-Perp-Referral-Bind v=1
sessionId:     {sid}
code:          {code} ← lowercase!
nonce:         {n}
ts:            {ts}
```

Username Set (v1):
```
Daml-Perp-Username-Set v=1
sessionId:     {sid}
username:      {username}
show:          false
nonce:         {n}
ts:            {ts}
```

Social Set (v1):
```
Daml-Perp-Social-Set v=1
sessionId:     {sid}
twitter:       {handle}
telegram:      {handle}
nonce:         {n}
ts:            {ts}
```

### Layer 2: Envelope → `X-Request-Sig`
TANPA padField — `key: value` (1 spasi):
```
Daml-Perp-Request v=2
aud: rest
origin: https://testnet-api.titanx.cc
session: {sid}
conn: 
method: POST
path: /v1/me/social
query: 
body: {sha256Hex(JSON.stringify(body))}
ts: {iso}
nonce: {n}
expires: 
```

### Required Headers
`X-Session-Id`, `X-Session-Sig`, `X-Request-Ts`, `X-Request-Nonce`, `X-Request-Sig`, `Content-Type: application/json`

### Nonce: unique per request, canonical nonce != envelope nonce

## @noble/ed25519 v2+
`randomSecretKey()` removed → use `ed.utils.randomPrivateKey()`

## Generic Username
KataSifat + KataBenda + 2digit: `SwiftTiger12`, `SilentWolf45`

## Multi Ref Code Distribution
Acak array tiap iterasi + round-robin: biar gak berurutan per ref code.

## Proxy Fallback
HTTP proxy flashproxy.io: ~85% support HTTPS CONNECT. Loop all proxies, fallback ke tanpa proxy.

## File Extension
`.js` + `"type": "module"` di package.json — jangan `.mjs`.