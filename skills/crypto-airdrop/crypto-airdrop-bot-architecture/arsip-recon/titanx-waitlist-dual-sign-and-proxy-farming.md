# TitanX Waitlist — Dual-Sign, Proxy Farming, Multi-Ref Code

Platform: `https://testnet-api.titanx.cc` | Web: `https://testnet.titanx.cc/`  
Auth: EVM wallet + Ed25519 session key (dual-signing) | Referral code mode

## Arsitektur Dual Signing

Setiap request butuh **2 lapis signature**:

### Layer 1: Canonical → X-Session-Sig
Format `padField(key, value)` = `${key}:`.padEnd(14, ' ') + String(value)  
Buat canonical message → sign pake Ed25519 private key → kirim sebagai `X-Session-Sig`

```
Daml-Perp-Referral-Bind v=1
sessionId:     {sid}
code:          {code} ← WAJIB lowercase!
nonce:         {n}
ts:            {ts}
```

### Layer 2: Envelope → X-Request-Sig
Format `key: value` (1 spasi, TANPA padField). SHA256 dari body JSON dulu.

```
Daml-Perp-Request v=2
aud: rest
origin: https://testnet-api.titanx.cc
session: {sid}
conn: 
method: POST
path: /v1/me/referral/bind
query: 
body: {sha256(JSON.stringify(body))}
ts: {iso}
nonce: {n}
expires: 
```

### Headers
`X-Session-Id`, `X-Session-Sig`, `X-Request-Ts`, `X-Request-Nonce`, `X-Request-Sig`, `Content-Type: application/json`

## Endpoints yang Diketahui

| Endpoint | Method | Body Required | Canonical Label |
|----------|--------|--------------|-----------------|
| `/v1/auth/session` | POST | `{ scheme, message, signature }` | `Daml-Perp-Session-Auth v=2` |
| `/v1/me/referral/bind` | POST | `{ code, nonce, ts }` | `Daml-Perp-Referral-Bind v=1` |
| `/v1/me/username` | POST | `{ username, showOnLeaderboard, nonce, ts }` | `Daml-Perp-Username-Set v=1` |
| `/v1/me/social` | POST | `{ twitter, telegram, nonce, ts }` | `Daml-Perp-Social-Set v=1` |
| `/v1/waitlist/position` | GET | — | — |

## Social Endpoint (WIP)

Endpoint `POST /v1/me/social` sudah ditemukan, tapi format canonical dan body untuk `telegram` masih belum berhasil. Error yang pernah muncul:
- `telegram_invalid` — kemungkinan format telegram ditolak (tanpa `@` atau ID numeric)
- `engine_session_rejected` — canonical gagal diverifikasi (beda nilai antara canonical dan body)

Yang sudah dipastikan:
- Body WAJIB punya `twitter` dan `telegram` (error `body must have required property 'telegram'` kalo tidak ada)
- `instagram` juga diterima sebagai field body
- Telegram harus `null` atau string, tanpa `@`, tanpa karakter spesial? BELUM KETAHUI FORMAT PASTI
- Canonical dan body harus punya field yang SAMA persis isinya

## Proxy Handling

Proxy dari flashproxy.io (`http://user:pass@lite.flashproxy.io:6969`) — HTTP proxy biasa.  
Ada 2 masalah umum:
1. **EPROTO / WRONG VERSION NUMBER** — proxy HTTP gak support HTTPS CONNECT. Solusi: skip proxy error, fallback ke proxy lain atau tanpa proxy.
2. **Timeout** — proxy lambat. Naikin timeout ke 20-25 detik.

### Proxy Fallback Pattern
```js
function createHttpClient(idx, proxyUrls) {
  for (let attempt = 0; attempt < proxyUrls.length; attempt++) {
    try {
      const agent = new HttpsProxyAgent(proxyUrls[(idx + attempt) % proxyUrls.length]);
      const client = axios.create({ httpsAgent: agent, proxy: false, timeout: 20000 });
      return { client, proxyUrl: proxyUrls[idx] };
    } catch { continue; }
  }
  // Fallback tanpa proxy
  return { client: axios.create({ timeout: 20000 }), proxyUrl: null };
}
```

## Username Generator (Pola Organik)

Pola: `KataSifat + KataBenda + 2digit` → contoh: `SwiftTiger12`, `SilentWolf45`  
~50 adjectives + ~50 nouns × 90 angka = ~225.000 kombinasi.

```js
const ADJECTIVES = ['Swift','Silent','Rapid','Brave',...];  // ~50
const NOUNS = ['Tiger','Falcon','Wolf','Eagle',...];        // ~50
function randomUsername() {
  const adj = ADJECTIVES[Math.floor(Math.random() * ADJECTIVES.length)];
  const noun = NOUNS[Math.floor(Math.random() * NOUNS.length)];
  const num = Math.floor(Math.random() * 90) + 10;
  return adj + noun + num;
}
```

## Multi-Ref Code Distribution

Untuk 4 akun utama, distribusi referral code secara random (shuffle tiap putaran) biar kelihatan organik:

```js
const REF_CODES = ['0b40e09d80', '5f592fa5c6', '10c0d9f846', '20de2b3730'];
function pickRefCode(accountIndex) {
  const shuffled = [...REF_CODES].sort(() => Math.random() - 0.5);
  return shuffled[accountIndex % REF_CODES.length];
}
```

## Versi Dependencies
- `@noble/ed25519` v2.x: pake `ed.utils.randomPrivateKey()` — **BUKAN** `randomSecretKey()` (v1)
- `ethers` v6.x
- `axios` v1.x
- `https-proxy-agent` v7.x

## File Script Acuan
- `/root/titan-bot-v5/titan-bot.js` — bot v5 final (50 akun, 4 ref code, proxy fallback, userame generik)
- `/root/titan-bot-v5/accounts-v5.json` — hasil output
- `/root/titan-bot-v5/README.md` — dokumentasi siap share ke temen