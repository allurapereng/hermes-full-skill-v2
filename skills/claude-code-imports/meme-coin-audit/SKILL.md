---
name: meme-coin-audit
description: "Use when screening meme tokens for rug pulls and traps."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [meme-coin, rug-pull, solana, token-2022, evm, audit]
triggers:
  - "diminta menilai keamanan token meme sebelum masuk"
  - "token memiliki mint/freeze authority atau ekstensi Token-2022 yang mencurigakan"
  - "curiga honeypot, fee tak terbatas, atau LP yang bisa ditarik"
  - "butuh daftar kill signal cepat sebelum membaca kode"
dependencies: [python3, solana, spl-token]
metadata:
  hermes:
    category: claude-code-imports
    tags: [meme-coin, rug-pull, solana, token-2022]
    related_skills: [solana-token-safety-check, web3-audit, crypto-research-advisor]
---

# MEME COIN & TOKEN SECURITY AUDIT

Deteksi cepat rug pull dan analisis keamanan token EVM/Solana. Aturan utama: **otoritas yang
dipertahankan adalah vektor rug**. Setiap rug membutuhkan operasi istimewa: mint, blacklist,
ubah fee, tarik LP, atau penyalahgunaan authority.

## When to use

- Diminta menilai apakah token meme aman sebelum dibeli atau dilaporkan.
- Token punya pemilik/admin, proxy upgradeable, atau ekstensi Token-2022.
- Curiga honeypot (tidak bisa jual), fee tak terbatas, atau likuiditas bisa ditarik.
- Butuh kill signal cepat untuk menyaring banyak token sebelum audit mendalam.
- **Bukan untuk:** memberi nasihat investasi atau sinyal beli; menandatangani transaksi; audit
  kontrak non-token (pakai `web3-audit`); menilai proyek tanpa verifikasi on-chain.

## Langkah kerja

1. **Kill signal keras** — lewati bila: kontrak tidak terverifikasi, deployer punya riwayat rug,
   mint/freeze authority dipegang pihak lain tanpa batas, atau ada PermanentDelegate/TransferHook
   yang dimiliki pihak tak dikenal.
2. Verifikasi on-chain, bukan hanya dari situs: authority, supply, holder, LP, dan status program
   (upgradeable atau tidak).
3. Periksa distribusi holder setelah mengecualikan pool DEX; top holder tinggi + LP tidak terkunci
   adalah risiko.
4. Scan source EVM untuk fungsi mint, blacklist, setFee, withdraw, migrasi LP, dan override renounce.
5. Untuk Token-2022, periksa ekstensi: TransferHook (program callback saat transfer),
   PermanentDelegate (delegasi bisa memindahkan/membakar token akun lain), dan freeze authority.
6. Nilai riwayat deployer dan waktu peluncuran; token berumur sangat pendek belum punya data cukup.
7. Keluarkan ringkasan fakta: authority, LP, holder, ekstensi, dan red flag. Jangan memberi rekomendasi beli.

## Contoh

```bash
# Solana: tampilkan authority dan ekstensi mint
spl-token display <MINT_ADDRESS>

# Solana: cek akun mint mentah
solana account <MINT_ADDRESS> --output json | jq '.account.data'

# EVM: scanner lokal bila tersedia
python3 bughunter/tools/token_scanner.py contracts/Token.sol
```

## Edge case

- **Token-2022 multi-ekstensi**: kombinasi TransferHook + PermanentDelegate lebih berbahaya dari
  satu ekstensi; periksa semuanya, jangan berhenti di authority saja.
- **LP "burned"**: verifikasi alamat burn/penyimpan sungguhan; LP yang dikirim ke kontrak dengan
  backdoor bukan bukti aman.
- **Proxy upgradeable**: admin tetap bisa mengubah logika; catat sebagai risiko walaupun source bersih.
- **Holder besar**: pool DEX ikut terhitung; hitung ulang tanpa pool sebelum menuduh konsentrasi.
- **Token baru < 1 jam**: data belum cukup; tulis "belum bisa disimpulkan", bukan "aman".
- **Angka kerugian agregat**: jangan mengutip total kerugian tanpa sumber; catatan publik bisa
  menarik kembali angka yang tidak bersumber.

## Guardrail

- Bukan nasihat investasi; sajikan fakta dan biarkan pengguna memutuskan.
- Jangan menandatangani atau mengirim transaksi, dan jangan meminta seed/private key.
- Jangan menyatakan token "aman" hanya karena source terverifikasi; verifikasi on-chain.
- Hanya audit kontrak yang dimiliki, diizinkan, atau program bounty resmi.
- Redaksi data wallet pribadi; gunakan alamat publik dan bukti on-chain.

## Kriteria selesai

- [ ] Authority mint/freeze dan kepemilikan diverifikasi on-chain.
- [ ] Status LP (burn/lock/pemegang) dan distribusi holder diperiksa.
- [ ] Source/bytecode diperiksa untuk fungsi istimewa dan ekstensi berisiko.
- [ ] Red flag dan fakta dipisahkan; tidak ada klaim "aman" tanpa dasar.
- [ ] Kesimpulan menyebut data yang belum tersedia, bukan menebak.

## PRE-DIVE KILL SIGNALS

Check these BEFORE reading a single line of code. If any are true, skip the audit — the token is likely a rug or not worth the time.

### Hard Kills (Skip Immediately)
- **Contract not verified** on Etherscan/Solscan → Cannot audit source = cannot trust
- **Deployer wallet** has history of rug pulls (check Etherscan deployer page)
- **Token age < 1 hour** AND no known team → Too early, wait for more data
- **Mint authority retained** (Solana) AND no cap → Infinite mint = certain rug
- **Freeze authority retained** (Solana) on meme coin → Honeypot confirmed
- **Transfer hook present** (Token-2022) with mutable hook program → Honeypot vector
- **Permanent delegate** extension (Token-2022) → Can steal all holder tokens

### Soft Kills (Proceed with Extreme Caution)
- Top holder > 20% of supply (excluding DEX pools)
- LP not burned or locked in verified contract
- Contract is upgradeable / proxy with retained admin
- Less than $5K liquidity in the pool
- No social presence / anonymous deployer with no history

---

## THE ONE RULE

> **"Check ALL authorities and owner functions. The retained authority IS the rug vector."**
>
> Every rug pull requires a privileged operation: mint, blacklist, fee change, LP removal, or authority abuse. If you find the privilege, you found the bug.

---

## AUTOMATED SCANNER

Run the token scanner tool for fast red flag detection:

```bash
# EVM token
python3 bughunter/tools/token_scanner.py contracts/Token.sol

# Solana program
python3 bughunter/tools/token_scanner.py programs/token/ --chain solana --recursive

# Full directory scan with report
python3 bughunter/tools/token_scanner.py src/ --recursive --output findings/token-report.md
```

The scanner checks all 8 bug classes via regex patterns. It catches:
- Direct mint/balance manipulation
- Blacklist and transfer restriction patterns
- Unbounded fee setters
- LP migration and emergency withdraw functions
- Fake renounce overrides
- Zero slippage auto-swaps
- All Solana authority patterns
- Token-2022 dangerous extensions

**Scanner does NOT check:**
- On-chain state (use Etherscan/Solscan for authority verification)
- Holder distribution (use DEXTools/Birdeye)
- LP lock status (use Unicrypt/PinkLock/Solscan)
- Deployer wallet history (manual check)

---

## SOLANA QUICK CHECKS (NO SOURCE CODE NEEDED)

When you don't have source code, check on-chain:

```
1. MINT AUTHORITY → solana account <MINT> --output json | check mint_authority
   - Should be null
   - If Some(pubkey) → CRITICAL: can mint infinite tokens

2. FREEZE AUTHORITY → same as above, check freeze_authority
   - Should be null
   - If Some(pubkey) → CRITICAL: honeypot

3. LP STATUS → Check Raydium/Orca pool
   - LP burned? (tokens sent to 1111...1111)
   - LP locked? (in verified locker with no backdoor)
   - LP held by deployer? → CRITICAL: instant rug

4. TOP HOLDERS → Birdeye/Solscan holders tab
   - Top 10 < 30% of supply (excluding pools)
   - Creator wallets (check first transactions)

5. PROGRAM UPGRADEABILITY
   - Is the program upgradeable? → can change any logic
   - Upgrade authority should be None for immutable programs

6. TOKEN-2022 EXTENSIONS
   - Any transfer hook? → potential honeypot
   - Permanent delegate? → CRITICAL
```

---

## FULL REFERENCE FILES

For deep dives into specific areas:
- `web3/10-meme-coin-bugs.md` — All 8 bug classes with full code examples and variants
- `web3/11-solana-token-audit.md` — Solana-specific: SPL authorities, Token-2022, pump.fun, Raydium, Jupiter
- `web3/12-dex-lp-attacks.md` — DEX & LP manipulation patterns (sandwich, pool sniping, CL position attacks)

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Detail references
- `references/bug-classes-8-token-specific.md` — BUG CLASSES (8 TOKEN-SPECIFIC)
- `references/foundry-poc-template-token-exploits.md` — FOUNDRY POC TEMPLATE (TOKEN EXPLOITS)

## Sumber

- `https://onchainattack.org/document/examples/2024-2025-solana-token-2022-multi-extension-scam-cohort/`
  — cohort scam Token-2022 multi-ekstensi: PermanentDelegate dan TransferHook; catatan koreksi angka
  kerugian yang tidak bersumber (dibuka 2026-12-21).
- `https://info.solscan.io/what-is-a-frozen-token-account/` — freeze authority dan akun token yang
  dibekukan (dibuka 2026-12-21).
- `https://jumpbit.io/en/resources/guides/token-2022-scam-traps-explained` — penjelasan jebakan
  ekstensi Token-2022 (dibuka 2026-12-21).
