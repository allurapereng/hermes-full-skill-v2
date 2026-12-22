---
name: pumpfun-token-launcher
description: "Use when building a pump.fun token deploy panel or script."
version: 1.0.0
author: Hermes Agent
license: MIT
category: crypto-airdrop
tags: [pumpfun, solana, token-launcher, deploy, memecoin, panel]
metadata:
  hermes:
    tags: [pumpfun, solana, token-launcher, deploy, memecoin, panel]
    related_skills: [memecoin-launch-sniper, live-web-dashboard]
---

# Pump.fun Token Launcher (membuat token, bukan menyambar token)

## When to Use

- Operator minta panel/tool untuk **membuat token baru** di pump.fun: kolom nama,
  simbol, logo, deskripsi, akun X, website/domain, Telegram.
- Minta dompet dev, tombol dev beli / dev jual, pump (beli bertahap) dan dump
  (jual bertahap), plus saklar uji/asli.
- Minta skrip/CLI yang men-deploy token tanpa web.

Beda dengan `memecoin-launch-sniper`: skill itu MEMBELI token orang lain secepat
mungkin. Skill ini MENERBITKAN token sendiri.

## Aturan wajib (berlaku di semua implementasi)

- `references/aturan-wajib-berlaku-di-semua-implementa.md`
## Instruksi `create` — layout yang benar

Program pump.fun: `6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P`.

- Discriminator `create` = `181ec828051c0777` (= `sha256("global:create")[:8]`).
- 14 akun, urutan: mint(s,w) · mint_authority · bonding_curve(w) ·
  associated_bonding_curve(w) · global · mpl_token_metadata · metadata(w) ·
  user(s,w) · system_program · token_program · associated_token_program ·
  rent · event_authority · program.
- Argumen (Borsh): `name` string · `symbol` string · `uri` string · `creator` pubkey.
- PDA: `["mint-authority"]`, `["bonding-curve", mint]`, `["global"]`,
  `["metadata", METAPLEX, mint]` (program = Metaplex), `["__event_authority"]`.
  ATA kurva = PDA `[bonding_curve, TOKEN_PROGRAM, mint]` di program ATA.

Tabel akun lengkap + potongan kode Borsh/PDA: `references/pumpfun-create-instruction.md`.

## Prosedur membangun panel

- `references/prosedur-membangun-panel.md`
## Jebakan yang sudah memakan waktu

- `references/jebakan-yang-sudah-memakan-waktu.md`
## Daya tarik koin — fitur sah, dan batas yang tidak dilewati

- `references/daya-tarik-koin-fitur-sah-dan-batas-yang.md`
## Verifikasi identitas program

IDL resmi: `pump-fun/pump-public-docs` → `idl/pump.json`. Ambil mentah ke disk
dengan `curl -s -o /tmp/pump_idl.json \
https://raw.githubusercontent.com/pump-fun/pump-public-docs/main/idl/pump.json`
(≈330 KB). Jangan membacanya lewat alat ekstrak web: isinya dipotong di batas
karakter dan `json.loads` gagal di tengah berkas. Sebelum melaporkan
“deploy siap”, bandingkan discriminator, jumlah akun, urutan flag signer/writable,
dan nama argumen dengan IDL tersebut — jangan mengandalkan ingatan atau contoh
kode dari blog.

Jangan memvalidasi layout dengan memindai transaksi `create` terbaru di rantai:
dalam ~120 signature program hampir tidak ada `create` (mayoritas buy/sell), jadi
pencarian itu hanya membuang waktu dan hasil kosongnya bukan bukti apa pun. IDL +
simulasi dengan payer berisi adalah bukti yang sah.

## Referensi

- `references/pumpfun-create-instruction.md` — tabel akun + seed PDA + serialisasi
  Borsh + kerangka transaksi + angka sewa, siap disalin.
- `references/coin-readiness-score.md` — bobot skor kesiapan koin, ambang nilai
  per aspek, dan rumus kurva awal (30 SOL / 1,073 milyar token / fee 1%).
- `references/coin-monitor-alerts.md` — pengganti sah untuk "bikin koin kelihatan hidup":
  sumber harga/volume (Dexscreener), bacaan bonding dari akun kurva (graduate = 100%, bukan 0),
  konsentrasi top-10, desain alert ber-cooldown, dan cara mengujinya dengan mint graduate + mint non-pump.
