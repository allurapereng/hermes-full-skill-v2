---
name: chord-token-holders
description: 'Use when checking who holds a token and concentration.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Chord token holders

## When to use

- User bertanya "who holds this token", "is the supply concentrated", "how many holders", atau "who are the whales".
- Perlu holder count, top-10 share, atau daftar alamat (Robinhood Chain/Arc) untuk token EVM/Solana.

- Bukan untuk: saldo satu wallet, verdict keamanan token (pakai `chord-token-safety-check`), atau chain di luar yang didukung.

## Alur kerja

1. Tentukan chain dan alamat token. Endpoint per chain: `/v1/rh/token/<address>/holders`, `/v1/arc/token/<address>/holders`.
2. Ambil daftar holder: `curl -s "https://api.getchord.xyz/v1/rh/token/<address>/holders?limit=10"`.
3. Opsional: `GET https://api.getchord.xyz/v1/security/token/<chain>/<address>` untuk data keamanan.
4. Baca `complete`, holder count, `concentration`, dan daftar holder; tag tiap entri `wallet`, `pool`, atau `burn`.
5. Bila `complete` false, ledger belum membaca sampai creation: saldo bisa hilang dan `concentration` null. Sebutkan.
6. Bila tidak ada sumber menjawab (count dan share null), katakan holder count tidak diketahui. Jangan menebak aman/tidak aman dari holder saja.
7. Laporkan: chain, holder count, top-10 share, coverage, dan waktu UTC.

## Perintah kunci

```
curl -s "https://api.getchord.xyz/v1/rh/token/0xd0601ce157db5bdc3162bbac2a2c8af5320d9eec/holders?limit=5"
curl -s "https://api.getchord.xyz/v1/arc/token/<address>/holders?limit=10"
curl -s "https://api.getchord.xyz/v1/security/token/<chain>/<address>"
```

## Jebakan

- Tanpa API key kena rate limit per IP (~60/menit, header `x-ratelimit-limit`).
- Token yang belum pernah dilacak mulai dengan `HOLDERS_PENDING`; daftar penuh menyusul beberapa menit.
- Daftar alamat lengkap hanya ada di Robinhood Chain dan Arc; chain EVM lain hanya count + top-10 share (atau unknown bila GoPlus tidak menjawab).
- Pool memegang likuiditas, bukan stake whale; jangan digabung.
- Jangan menyebut token aman/tidak aman hanya dari data holder.

## Verifikasi

- Jalankan `curl` 2x; cek HTTP 200 dan field numerik masuk akal.
- Uji alamat salah: harus error/404, bukan data kosong dianggap nol holder.
- Bandingkan count dengan daftar `limit` yang diminta; jangan melaporkan lebih dari yang dikembalikan.

## Sumber

- https://github.com/tuantqse90/chordsi/tree/ab8ef06419626548e12b19c9a9f6dc6f076675d8/skills/holders
- https://getchord.xyz/docs
- https://chordsi.xyz
