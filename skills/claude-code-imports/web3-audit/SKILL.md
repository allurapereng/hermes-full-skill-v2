---
name: web3-audit
description: "Use when audit kontrak Solidity: 10 kelas bug DeFi."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [solidity, audit, defi, foundry, bounty, oracle]
triggers:
  - audit smart contract untuk bug bounty
  - nilai target sebelum mulai review kode
  - butuh PoC Foundry untuk bug DeFi
  - cek oracle/flash-loan/reentrancy di protokol
dependencies: [foundry, solidity]
metadata:
  hermes:
    category: claude-code-imports
    tags: [solidity, audit, defi]
    related_skills: [smart-contract-audit-tooling, manual-review-engine, foundry-poc-template]
---

# WEB3 SMART CONTRACT AUDIT

Audit kontrak berorientasi bounty: saring target dulu, baru baca kode, lalu buktikan dengan PoC.

## When to use

- Program bounty DeFi/pendukung tersedia dan ingin memutuskan layak-tidak sebelum belajar kode.
- Source kontrak tersedia (verified di explorer) dan butuh urutan pemeriksaan kelas bug.
- Ada dugaan bug ekonomi (harga, akuntansi, share vault) dan butuh PoC Foundry.
- **Bukan untuk:** audit formal tanpa target bounty (pakai `formal-verification-tooling`);
  tooling SAST massal (pakai `smart-contract-audit-tooling`); eksploit kontrak live (asumsi otorisasi SOUL N4).

## PRE-DIVE KILL SIGNALS (sebelum baca kode)

> Pelajaran ZKsync: $322M TVL + audit OZ + 750K LOC + 5 sesi = 0 temuan. Bridge besar yang teraudit
> sangat sulit ditembus.

1. **TVL < $500K** → payout maksimum terlalu kecil untuk usaha.
2. **2+ audit top-tier** (Halborn, ToB, Cyfrin, OZ) pada protokol sederhana → bug sudah dicari.
3. **Protokol < 500 baris, satu alur A→B→C** → permukaan serang kecil.
4. **Formula**: `max_realistic_payout = min(10% × TVL, program_cap)` — bila < $10K, lewati.

**Soft kill:** audit OZ/ToB/Cyfrin pada versi sekarang + > 500K LOC → 40+ jam untuk mungkin 1 temuan.
Lanjut hanya bila floor bounty > $50K dan Anda punya keahlian spesifik protokol.

**Skor target (jalan bila ≥ 6/10):** TVL > $10M (+2), program Critical ≥ $50K (+2),
tidak ada audit top-tier di versi sekarang (+2), < 30 hari sejak deploy (+1), pernah hunt protokol ini (+1),
source + natspec (+1), proxy upgradeable (+1).

## Aturan utama (satu)

> "Baca SEMUA fungsi sibling. Bila `vote()` punya modifier, cek `poke()`, `reset()`, `harvest()`.
> Modifier yang hilang di sibling ITULAH bugnya." — pola ini menjelaskan 19% temuan Critical.

## Langkah kerja

1. **Skor target** (di atas). < 6 → tinggalkan, catat alasannya 1 baris.
2. **Petakan permukaan**: kelas di bawah + `references/1..10-*.md`; tandai fungsi yang menyentuh uang.
3. **Sibling sweep** untuk setiap fungsi ber-modifier/ber-`onlyOwner`/ber-cek-cek.
4. **Cek jalur nilai**, bukan daftar pola: di mana saldo/share bisa didorong tanpa batas?
   Oracle spot (Uniswap `slot0`, `getReserves`) = dapat digeser flash loan.
5. **Tulis PoC Foundry** (`references/foundry-poc-template.md`): fork mainnet → serang → saldo berubah.
6. **Triage**: dampak + ambang payout + duplikat; tanpa PoC jalan, jangan lapor.

## Kelas bug & potongan kode

### 8. Flash loan / oracle manipulation
```solidity
// Urutan serangan: pinjam flash loan → dorong harga spot → protokol baca spot → jaminkan inflasi
grep -rn "getReserves\|getAmountsOut\|slot0\b" contracts/ -A5
```
Kontrak Polter Finance (Nov 2024) pakai harga spot SpookySwap untuk BOO → $8.7M terkuras; kode
salinan dari protokol teraudit pun tidak membuatnya aman.

### 9. Signature replay
```solidity
bytes32 hash = keccak256(abi.encodePacked(owner, spender, value, deadline));
// TANPA nonce → tanda tangan sama dipakai berulang
require(ecrecover(hash, v, r, s) == owner);
```
Hash wajib memuat `nonce`, `block.chainid`, dan `address(this)`.
```bash
grep -rn "ecrecover\|ECDSA\.recover" contracts/ -B20
grep -rn "nonce\|_nonces\|nonces\[" contracts/
```

## Contoh

```bash
# target cepat dinilai: TVL < $500K dan sudah 2 audit top-tier -> max payout < $10K, lewati
# tvl=$(cast call $VAULT "totalAssets()(uint256)" --rpc-url $RPC)
# max_payout = min(tvl*0.10, program_cap); catat alasannya satu baris

# PoC lokal (fork mainnet, jangan sentuh deployment asli)
forge test --match-test testOracleSpotManipulation --fork-url $RPC -vvvv
```

Alur lapor: `forge test` lulus → tulis dampak (dana/share yang bisa dikuras) → cek duplikat → lapor.

## Edge case

- **Kode sama dengan protokol teraudit** → audit lama tidak berlaku untuk deployment baru; cek
  parameter, oracle, dan versi.
- **Oracle TWAP** → masih bisa digeser bila jendela pendek/kosong; periksa ukuran jendela dan sumber.
- **TVL kecil tapi floor bounty besar** → tetap jalan; skor tidak boleh mengalahkan perhitungan payout.
- **Bytecode tanpa source** → bukan target skill ini (pakai `onchain-contract-verification`).
- **Hanya testnet** → tidak ada dana nyata; jangan buang waktu kecuali program mensyaratkan.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Fork mainnet secara lokal (Foundry `--fork-url`) dan pakai saldo impersonasi.
- Jangan mempublikasikan detail eksploit yang belum diperbaiki; ikuti kebijakan disclosure program.
- Jangan mengklaim "bug" tanpa PoC yang gagal-dulu-lalu-lulus.

## Kriteria selesai

- Ada keputusan layak-tidak target + skor 0–10 dengan alasan.
- Setiap temuan punya kelas, root cause, dan PoC Foundry yang jalan (test lulus) atau alasan jelas gagal.
- Keluaran `forge test` nyata dilampirkan (bukan klaim).
- Tidak ada permintaan/aksi terhadap mainnet selain pembacaan.

## Referensi kelas

- `references/1-accounting-state-desynchronization.md` — 1. Accounting
- `references/2-access-control.md` — 2. Access control
- `references/3-incomplete-code-path.md` — 3. Incomplete code path
- `references/4-off-by-one-boundary-conditions.md` — 4. Off-by-one
- `references/5-oracle-price-manipulation.md` — 5. Oracle / price manipulation
- `references/6-erc4626-vault-attacks.md` — 6. ERC4626 vault
- `references/7-reentrancy.md` — 7. Reentrancy
- `references/10-proxy-upgrade-issues.md` — 10. Proxy upgrade
- `references/foundry-poc-template.md` — template PoC

## Sumber

- `https://swcregistry.io/` — SWC registry: tidak dipelihara sejak 2020; rujukan resmi kini
  EEA EthTrust Security Levels, SCSVS, dan scsfg.io (dibuka 2026-12-21).
- `https://halborn.com/blog/post/explained-the-polter-finance-hack-november-2024` — oracle spot +
  flash loan, $8.7M, protokol salinan Geist (dibuka 2026-12-21).
- `https://yacademy.dev/method-and-tools/smart-contract-audit-checklist` — checklist audit (dibuka 2026-12-21).
