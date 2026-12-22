# TitanX Social Endpoint — POST /v1/me/social

## Endpoint
```
POST https://testnet-api.titanx.cc/v1/me/social
```

## Body
```json
{
  "twitter": "username_x_here",
  "telegram": "@username_tg_here",
  "nonce": "timestamp_string"
}
```

## Canonical Format (X-Session-Sig)
```
Daml-Perp-Social-Set v=1
sessionId:     {sid}
twitter:       {twitter_username}
telegram:      {telegram_username}
nonce:         {nonce}
ts:            {iso_timestamp}
```

Dual-signing system identik dengan referral bind + username set:
- **Layer 1** — Canonical → `X-Session-Sig` (pakai `padField`)
- **Layer 2** — Envelope → `X-Request-Sig` (tanpa `padField`, `key: value` format)

Body SHA untuk envelope:
```js
const bodySha = sha256Hex(JSON.stringify({ twitter, telegram, nonce }));
```

## Body (Verified 2026-09-25)
```json
{
  "twitter": "username_x_here",
  "telegram": "username_tg_here",
  "nonce": "timestamp_string",
  "ts": "ISO_8601_timestamp"
}
```
**WAJIB:** field `nonce` dan `ts` di body — sama persis kayak referral bind. Tanpa `ts` error `validation_failed`.

## Verified
- Error `body must have required property 'twitter'` — field name is `twitter` NOT `x`
- Error `body must have required property 'nonce'` — nonce WAJIB di body (sama kayak referral bind)
- Error `body must have required property 'ts'` — ts WAJIB di body
- Error `telegram_invalid` — telegram ID tanpa `@` (kirim `username` bukan `@username`)
- Canonical name: `Daml-Perp-Social-Set v=1` (BUKAN `Daml-Perp-Profile-Socials`)
- Jika canonical nama endpoint salah (misal `Daml-Perp-Profile-Socials`), signing masih lolos karena signature validation terpisah dari body validation — error baru muncul di validasi body setelah auth lolos
- Jika session expired (5 hari), error `engine_session_rejected` dengan reason `session_unknown_or_expired`

## Username Generator untuk Social Handle
```js
function randomHandle(prefix) {
  const chars = 'abcdefghijklmnopqrstuvwxyz0123456789';
  let h = prefix + '_';
  for (let i = 0; i < 6; i++) h += chars[Math.floor(Math.random() * chars.length)];
  return h;
}
// Contoh: x_f3a8b2, tg_9c1e7d
```

## Generic Username untuk Waitlist
```js
const ADJECTIVES = ['Swift','Silent','Rapid','Brave','Calm','Fierce',...];
const NOUNS = ['Tiger','Falcon','Wolf','Eagle','Lion','Bear',...];

function randomUsername() {
  const adj = ADJECTIVES[Math.floor(Math.random() * ADJECTIVES.length)];
  const noun = NOUNS[Math.floor(Math.random() * NOUNS.length)];
  const num = Math.floor(Math.random() * 90) + 10;
  return adj + noun + num;
}
// Contoh: SilentTiger45, RapidFalcon78, BraveWolf23
```

## Ditemukan
Sesi 2026-09-25. Script test: `/root/titan-bot/test-social.mjs`. Butuh session baru (tidak expired) untuk final test.
Script final: `/root/titan-bot/titan-v4.mjs` — 30 akun dengan proxy + username generik + social (social endpoint belum berhasil karena session expired).