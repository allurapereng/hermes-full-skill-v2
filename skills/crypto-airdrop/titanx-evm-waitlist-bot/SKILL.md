---
name: titanx-evm-waitlist-bot
description: "Bot waitlist TitanX: wallet EVM dan tanda tangan ganda."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, titanx, waitlist, evm, ed25519, canton]
triggers: ["bot waitlist titanx", "daftar akun titan", "session key titan", "dual signing daml-perp"]
dependencies: [nodejs, ethers, "@noble/ed25519", axios]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal]
    related_skills: [crypto-airdrop-bot-architecture, wallet-winrate-scanner]
---

# TITANX EVM Waitlist Bot

## When to use

- Membangun/menjalankan bot pendaftaran akun Titan (dulu TitanX) dengan wallet EVM.
- Butuh tanda tangan ganda: canonical `X-Session-Sig` + envelope `X-Request-Sig`.
- Endpoint lama mulai menolak (403 Cloudflare) dan perlu memastikan jalur API yang masih hidup.

Bukan untuk: airdrop bot umum (`crypto-airdrop-bot-architecture`), pendaftaran akun massal di
platform lain, atau menyimpan seed wallet korban.

## Status proyek (diverifikasi 21 Des 2026)

- **Titan (dulu TitanX) masih hidup** dan sudah bergeser: `https://titanx.cc` menyebut dirinya
  "privacy-first, regulated exchange" di **Canton Network**; `https://docs.titanx.cc` = "Perpetual-futures
  DEX on the Canton Network", testnet live, 4 pasar (BTC, ETH, SOL, CC) dalam USDCx, leverage maks 20x.
- **Linimasa publik:** waitlist dibuka 24 Sep 2026, testnet Canton diluncurkan 1 Okt 2026
  (`testnet.titanx.cc`), **mainnet belum diumumkan**; belum ada daftar pasar produksi maupun detail reward
  (liputan Canton News, dibuka 2026-12-21). Jadi skrip "waitlist" harus menganggap hadiah belum pasti.
- **Login sekarang tiga jalur:** Canton wallet, EVM wallet, atau email/social. Session key punya
  `expiry` + `size cap`, tidak bisa withdraw, dan bisa dicabut dengan logout.
  Di sisi Canton, party/user dialokasikan lewat JSON Ledger API (`POST /v2/parties`) - kalau bot memakai
  jalur Canton, alamat EVM saja tidak cukup; party ID adalah identitasnya.
- **Referral:** invite-only; kode **tidak peka huruf besar/kecil**, satu trader hanya satu referrer
  dan tidak bisa diganti. (Yang case-sensitive adalah nilai yang ditandatangani di canonical - normalisasi
  ke lowercase sebelum menandatangani tetap aman.)
- **Fee tier 0:** taker 0,040% / maker 0,015%; tier dari volume 14 hari.
- **Host API lama:** `testnet-api.titanx.cc` membalas **403 Cloudflare** dari VPS ini, `api.titanx.cc`
  tidak connect. Periksa dengan `curl -s -o /dev/null -w '%{http_code}'` sebelum menjalankan bot;
  403 = jalur dipensiunkan/WAF, jangan loop retry. Jangan menganggap protokol `Daml-Perp-*` di bawah
  masih berlaku tanpa uji satu panggilan nyata.

## Overview
Bot untuk auto-register akun TitanX waitlist pake EVM wallet. Tiap akun dapet: EVM address + private key, Ed25519 session keypair, SessionId 5 hari, referral bind, username.

## Flow
1. Generate EVM wallet (`Wallet.createRandom()`)
2. Generate Ed25519 keypair (`@noble/ed25519` - `randomSecretKey()`)
3. Build auth message `Daml-Perp-Session-Auth v=2` (pakai `padField`)
4. Sign pake `wallet.signMessage()` -> POST `/v1/auth/session`
5. Build canonical + envelope -> dual sign -> POST `/v1/me/referral/bind`
6. POST `/v1/me/username` -> GET `/v1/waitlist/position`

## API Endpoints
```
POST /v1/auth/session         - login
POST /v1/me/referral/bind     - bind referral
POST /v1/me/username          - set username
GET  /v1/waitlist/position    - cek posisi
```

## Dual Signing System

### Layer 1: Canonical -> X-Session-Sig
Pake `padField(key, value)` = `${key}:`.padEnd(14, ' ') + String(value)
```
Daml-Perp-Referral-Bind v=1
sessionId:     {sid}
code:          {code} <- WAJIB lowercase!
nonce:         {n}
ts:            {ts}
```

### Layer 2: Envelope -> X-Request-Sig
TANPA padField - pake `key: value` (1 spasi):
```
Daml-Perp-Request v=2
au: rest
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
`X-Session-Id`, `X-Session-Sig`, `X-Request-Ts`, `X-Request-Nonce`, `X-Request-Sig`

## Pitfalls
- Kode referral tidak peka kasus di app, tetapi canonical signature memakai nilai yang dikirim: kirim lowercase dan tanda tangani nilai yang sama - signature gagal kalau beda.
- Envelope jangan pake `padField` - beda format dari canonical
- Body SHA = `sha256(JSON.stringify(body))`
- Nonce unik tiap request
- Ed25519: `randomSecretKey()` bukan `randomPrivateKey`
- **Origin di envelope harus host yang benar-benar dipanggil.** Kalau `testnet-api.titanx.cc` 403 dan bot
  pindah host, field `origin:` wajib ikut berubah; kalau tidak, signature sah tapi ditolak.
- **Jangan retry 403 Cloudflare.** 403 berulang memperpanjang blokir; cek dulu apakah host masih hidup
  (`curl -I`), lalu uji satu request dengan signature tabulator sebelum batch.
- **Fase hadiah belum diumumkan.** Jangan mengirim laporan yang menyiratkan reward sudah pasti; catat
  posisi waitlist apa adanya.

## Dependencies
`ethers`, `@noble/ed25519`, `axios`

## File Script
`/root/titan-bot/titan-v3.mjs` - hasil 20 akun di `accounts-v3.json`

## Verifikasi

- Satu request `/v1/auth/session` dengan signature tabulator: balasan 200 berisi `sessionId`, bukan 401/403.
- Kontrol negatif: ubah satu byte body setelah menandatangani -> harus 401 (kalau 200, signature tidak dicek).
- `curl -s -o /dev/null -w '%{http_code}' https://testnet-api.titanx.cc/` - catat kode; 403 = host dipensiunkan.
- Cek `accounts-v3.json` tidak memuat seed polos (harus terenkripsi/0600) sebelum dibagikan.

## Sumber diperiksa

- `https://cantonnews.org/titan-launches-its-canton-testnet-after-opening-its-waitlist` - waitlist 24 Sep, testnet 1 Okt 2026, testnet.titanx.cc, mainnet & reward belum diumumkan (dibuka 2026-12-21).
- `https://docs.canton.network/reference/json-api-reference/post-v2parties` - alokasi party lewat JSON Ledger API `POST /v2/parties` (hasil pencarian 2026-12-21).
