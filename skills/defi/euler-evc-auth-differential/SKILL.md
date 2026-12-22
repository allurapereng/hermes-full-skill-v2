---
name: euler-evc-auth-differential
description: "Audit auth EVC pada vault EulerEarn dan fork-nya."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [defi, euler, evc, audit, access-control, foundry]
triggers: ["EulerEarn audit", "EVC operator", "_msgSender", "AmpleEarn vault"]
dependencies: [foundry, sourcify, python3, evc-specs]
metadata:
  hermes:
    category: defi
    requires_toolsets: [terminal, browser]
---

# Auditing EulerEarn / AmpleEarn-family vaults (EVC auth differential)

## When to use

- Mengaudit vault yang mewarisi `EVCUtil` (EulerEarn, AmpleEarn, fork Euler/Morpho-Earn) untuk bug access-control.
- Target HackenProof/Immunefi hanya memberi **alamat** (tanpa repo), dan source harus dipulihkan + dibangun.
- Butuh PoC lokal untuk bug auth EVC atau payout/merkle-root.
- Perlu membandingkan temuan dengan audit publik sebelumnya sebelum mengklaim "baru".

Bukan untuk: audit Solidity umum (`manual-review-engine`), memulihkan source tanpa konteks (`onchain-contract-verification`), atau exploit live (`flash-loan-zero-capital`).

## Langkah kerja

1. Pulihkan source (Sourcify) atau baca repo target; catat commit/versi compiler.
2. `grep` semua pemakaian `_msgSender()` vs `_msgSenderOnlyEVCAccountOwner()`.
3. Bandingkan dengan audit publik EulerEarn/EVC sebelum mengklaim temuan baru.
4. Bangun PoC mock EVC + strategy, buktikan diferensial, jalankan 3×.
5. Tulis laporan dengan bukti (trace, gas) dan caveat acknowledged.

## Konteks keluarga vault (cek dulu sebelum menuduh)

- EulerEarn adalah **fork MetaMorpho** yang mengalokasikan deposit ke hingga 30 strategy ERC-4626, dengan zero-share protection, internal balance tracking, dan tanpa skim/ERC-2612 permit/multicall. Sumber: review Pashov 2025-07-25 (14 temuan) `github.com/pashov/audits/blob/master/team/md/EulerEarn-security-review_2025-07-25.md`.
- Daftar audit resmi EulerEarn: `docs.euler.finance/security/earn-audits/`. Baca ini dulu — kalau kelas yang kamu temukan sudah acknowledged (mis. operator bisa `onlyOwner`), sebutkan.
- Spesifikasi EVC (operator, `onBehalfOfAccount`, checks-in-progress): `github.com/euler-xyz/ethereum-vault-connector/blob/master/docs/specs.md`.

## Diferensial auth: inti temuan

EulerEarn / AmpleEarn mewarisi `EVCUtil`. Fungsi privileged mengautentikasi lewat salah satu helper:

- `_msgSender()` — EVC-aware **dan operator-inclusive**: mengembalikan `onBehalfOfAccount` setiap kali `msg.sender == evc`, termasuk saat pemanggil adalah **operator EVC** dan bukan pemilik akun (`evc.getCurrentOnBehalfOfAccount`).
- `_msgSenderOnlyEVCAccountOwner()` — sama, tetapi **revert** bila `ec.isOperatorAuthenticated()`. Varian aman-operator; `_checkCuratorRole/_checkAllocatorRole/_checkGuardianRole` memakainya.

Pola bug: fungsi privileged yang memegang dana memakai `_msgSender()` alih-alih `_msgSenderOnlyEVCAccountOwner()` → operator dari owner/role-holder bertindak sebagai akun itu. Pada vault payout, `setMerkleRoots` bisa memasang pemenang sembarang dan menguras reserve dalam satu tx.

Jalankan diferensial ini — dialah temuannya:
1. panggilan langsung oleh alamat non-role → revert (mis. `NotPayoutManagerRole`).
2. **panggilan sama lewat `evc.call(vault, owner, 0, data)` saat operator terdaftar** → sukses.
Cari guard yang beda: `grep -rnE "_msgSender\(\)|_msgSenderOnlyEVCAccountOwner\(\)|onlyOwner" src`.

## Peta autentikasi EVC yang resmi (pakai ini untuk membedakan bug vs desain)

Dokumen keamanan EVC membagi tanggung jawab dengan tegas: **autentikasi** di EVC (`getCurrentOnBehalfOfAccount`,
`getRawExecutionContext`), **otorisasi** di vault. Konsekuensi untuk auditor:

- Vault yang dipanggil lewat EVC **wajib** memakai `getCurrentOnBehalfOfAccount` untuk menentukan akun & status controller.
  Kalau ia memakai `msg.sender` mentah, semua panggilan lewat EVC tampak berasal dari EVC (bukan user) — kelas bug lain lagi.
- Pengecualian penting: kontrak yang menjawab `ERC-1271 isValidSignature` **tidak boleh** mengautentikasi lewat konteks eksekusi.
  Saat `isValidSignature` dipanggil, `msg.sender == evc` tetapi execution context masih membawa `onBehalfOfAccount` dari batch
  yang membungkusnya — dan akun itu belum tentu milik `signer` (panggilan yang menargetkan pemanggilnya sendiri mengisi akun
  tanpa autentikasi). Artinya `msg.sender == evc` + `getCurrentOnBehalfOfAccount()`/`_msgSender()` **bisa dipalsukan** di dalam
  `isValidSignature`. Jangan pernah memakai pola itu untuk memvalidasi tanda tangan; cek terhadap state milik `signer`
  (kunci ECDSA owner, signature yang disetujui on-chain). Ini berlaku untuk **semua deployment** karena EVC immutable.
- Vault harus memakai `callThroughEVC` (atau pola setara) agar status check ditunda ke akhir batch; `checksInProgress` dan
  `controlCollateralInProgress` adalah mutex anti-re-entrancy. Vault yang memanggil `checkAccountStatus` langsung dari luar EVC
  bisa memicu re-entrancy guard-nya sendiri — itu alasan pola callback dipakai.
- Mode darurat yang bisa mengubah temuan: `LOCKDOWN MODE` (owner membatasi akun ke operator & nonce saja) dan
  `PERMIT DISABLED MODE`. Bila temuan bergantung pada permit yang sudah ditandatangani, sebut apakah kedua mode ini memitigasinya.
- Batas lain yang harus disebut di laporan: `SIMULATION` flag bisa dibaca kontrak eksternal (kontrak jahat bisa berperilaku beda
  saat simulasi), dan controller punya wewenang penuh atas kolateral sampai memanggil `disableController`.

## Caveat yang menggigit triase

"Operator EVC bisa memanggil fungsi onlyOwner melewati multisig" adalah kelas **yang umum diakui** (Ample/Pashov L-06). Operator biasanya sudah bisa mencapai pencurian lewat jalur `onlyOwner` (mis. `setIsPayoutManager(attacker,true)` lalu set roots). Jadi temuan `_msgSender()` pada fungsi non-`onlyOwner` *berbeda* tetapi bisa dilipat ke pengakuan itu — nyatakan jujur, jangan klaim sebagai high tanpa membedakan.

## Source recovery tanpa repo (HackenProof / scope alamat)

Sourcify tanpa API key mengembalikan **standard-json input lengkap** (semua file import):
`https://sourcify.dev/server/v2/contract/{chainId}/{address}?fields=sources,compilation,abi,metadata,proxyResolution`

Unpack `sources[*].path` dengan mempertahankan path; build Foundry dengan remapping sesuai layout vendor (LZ OApp menarik **OZ v4 kedua**):

```
openzeppelin-contracts/=lib/openzeppelin-contracts/contracts/
ethereum-vault-connector/=lib/ethereum-vault-connector/src/
@openzeppelin/contracts/=lib/foundry-chainlink-toolkit/lib/openzeppelin-contracts/contracts/
@layerzerolabs/oapp-evm/=lib/devtools/packages/oapp-evm/
@layerzerolabs/lz-evm-protocol-v2/=lib/LayerZero-v2/packages/layerzero-v2/evm/protocol/
```

Basescan V1 mati, Etherscan V2 butuh key — Sourcify jalur tanpa key.

## PoC: mock EVC + mock strategy ERC-4626

Vault menolak deposit dengan antrean strategy kosong (`StrategyLib.supplyStrategy` → `AllCapsReached()`), jadi urutannya: `perspective.verify(strat)` → `submitCap` → `acceptCap` → `setSupplyQueue([strat])` (owner; timelock=0 membuat acceptCap di blok sama). Danai payout reserve dengan mencetak yield langsung ke strategy (ERC-4626 `totalAssets = asset.balanceOf(strategy)`); `_accrueInterest()` ber-fee 100% (dipicu `setMerkleRoots`) mencetaknya sebagai reserve share. `MockEVC` harus mengimplementasikan `call`, `getCurrentOnBehalfOfAccount`, `getRawExecutionContext`, `getAccountOwner`, `areChecksInProgress` dan menegakkan operator auth in `call` persis seperti konektor asli. Assert diferensial, jalankan 3× (gas/hasil identik ⇒ deterministik). Lihat `references/ample-case.md`.

## Contoh

```bash
# daftar fungsi yang memakai helper EVC
grep -rnE "_msgSender\(\)|_msgSenderOnlyEVCAccountOwner\(\)" src | sort
# bangun dari Sourcify
curl -s "https://sourcify.dev/server/v2/contract/1/$VAULT?fields=sources,compilation,abi,metadata" -o vault.json
forge test --match-test testOperatorDiff -vvv
```

## Edge case

- Vault belum punya strategy → deposit revert; siapkan mock strategy dulu.
- `evc.call` dengan `value` bukan 0 → beda jalur; uji keduanya.
- Proxy (ERC1967) → implementasi dan storage layout harus dari `proxyResolution`; jangan audit bytecode implementasi saja.
- Timelock > 0 → `acceptCap` butuh waktu; set 0 di mock.
- Sudah ada audit publik yang mengakui kelas yang sama → turunkan klaim, jangan kirim sebagai baru.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Kutip bukti (tx, trace, gas) untuk setiap klaim; jangan mengarang temuan atau menaikkan severity tanpa dampak dana.
- Jangan menyimpan kunci/seed; PoC memakai fork lokal.
- Laporkan keterbatasan: mock EVC bukan konektor asli; sebut perbedaan yang relevan.

## Kriteria selesai

- [ ] Diferensial terbukti: panggilan langsung revert, panggilan lewat `evc.call` sebagai operator sukses (trace dilampirkan).
- [ ] `grep` guard helper dikutip; fungsi lain yang memakai `_msgSender()` didaftar.
- [ ] Build dari Sourcify sukses dan versi compiler/remapping dicatat.
- [ ] PoC deterministik (3 run, hasil/gas sama) dan status acknowledge/audit publik disebut.

## Sumber

- `https://docs.euler.finance/build/evc/security` — autentikasi vs otorisasi, `callThroughEVC`, `checksInProgress`/`controlCollateralInProgress`, LOCKDOWN MODE, ERC-1271 caveat, batas simulasi.
- `https://raw.githubusercontent.com/euler-xyz/ethereum-vault-connector/master/src/utils/EVCUtil.sol` — perilaku `_msgSender()` vs `_msgSenderOnlyEVCAccountOwner()`.
- `https://github.com/pashov/audits/blob/master/team/md/EulerEarn-security-review_2025-07-25.md` — 14 temuan audit publik EulerEarn (baseline "sudah diakui").
