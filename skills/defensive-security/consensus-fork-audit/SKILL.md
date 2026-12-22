---
name: consensus-fork-audit
description: "Use when audit fork konsensus: Clique, Cosmos, node."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [audit, consensus, clique, cosmos-sdk, go]
triggers:
  - "audit fork geth/Clique atau PoSA"
  - "chain Cosmos SDK yang mem-fork SDK"
  - "node standalone tanpa upstream untuk diff"
dependencies: [go, git, curl, RPC node]
metadata:
  hermes:
    category: defensive-security
    tags: [audit, consensus, blockchain, go]
    related_skills: [manual-review-engine, crypto-implementation-audit, audit-completion-protocol]
---

# Consensus Fork Audit — Clique/PoSA and Cosmos SDK chain forks

## When to Use

- Aset bounty adalah repo chain: fork geth/Clique/BSC/PoSA atau Cosmos SDK yang di-`replace`.
- Aset web diblokir WAF, repo jadi satu-satunya scope yang terjangkau.
- Node standalone buatan proyek (mesin PoA/PoS sendiri) — semua file sudah in scope, mulai dari jalur uang.
- Bukan untuk: audit kontrak Solidity (pakai `hajar-kontrak`); pustaka crypto primitif (pakai `crypto-implementation-audit`); node tanpa source (pakai `onchain-contract-verification`).

A bounty program's main asset is a chain repository: a geth/Clique/BSC-style fork, an
EVM L1 "protocol" scope, a PoSA chain with system contracts, or a Cosmos SDK chain that
`replace`s the SDK with its own fork (`github.com/<org>/cosmos-sdk vX.<tag>`). Also use it when the web
assets of the program are IP/WAF-blocked and the repo is the only reachable scope — the
repo finding is worth more than a clean-looking "no findings" on the web side.

A **standalone** node the project wrote itself (its own PoA/PoS engine, native/system
contracts, no upstream to diff against) is the same class of work: skip the fork-delta step
because every file is already in scope, and start from the money path in §4b.

Goal: name a broken consensus invariant, prove it with a runnable test on the public
source, corroborate with read-only on-chain data, and write it so a triager cannot downgrade
it to "theoretical".

## 5. Corroborate on-chain with an RPC the project does not control

The chain's own RPC is often geo/WAF-blocked from the audit host. Use an alternative
provider for chain 96-style networks (`https://96.rpc.thirdweb.com`), verify with
`eth_chainId` first, then pull the numbers that make the impact concrete:

- `eth_getBalance(<system/treasury address>)` — is the balance swept every block (0) or accumulating?
- coinbases of the last 10 blocks — do they rotate across validators (honest nodes) or is one address pinned?
- one sample block with transactions — `gasUsed × gasPrice` = the value that flows through the payout path per block

Every number in the report must come from one of these calls, and state that state was read-only.

## Support files

- `references/go-consensus-poc-harness.md` — runnable Go test skeleton for Clique/PoSA forks
  (snapshot setup, header signing, interface-embedding stub, control cases).
- `references/live-node-evidence.md` — build and run a node locally, RPC DoS/limit probes,
  decoder fuzzing, and how to stop the process without killing the session.
- `references/threshold-and-pin-drift.md` — two-threshold divergence (block seal vs engine quorum),
  computing both from the repo's own functions, the call-site exposure list, and the pinned-revision drift check.
- `scripts/verify_fork_transition.py` — polls a node's REST API until a fork block, then checks
  block size / per-tx gas caps / base fee / COM-finality before vs after the fork and writes the
  verdict; exit 2 on any violation.

## Detail references

- `references/3-the-invariants-that-actually-break-in-a-co.md` — 3. The invariants that actually break in a consensus fork
- `references/4-prove-it-with-a-go-test-inside-the-package.md` — 4. Prove it with a Go test inside the package
- `references/2-get-the-fork-delta-in-minutes-do-not-read-.md` — 2. Get the fork delta in minutes (do not read 1,000 files)
- `references/1-pin-scope-gate-and-fee-from-the-platform-a.md` — 1. Pin scope, gate and fee from the platform API before anything else
- `references/4c-membuktikan-fork-pada-chain-replay-tanpa-.md` — 4c. Membuktikan fork pada chain replay TANPA akun, tanpa EVM RPC

## Rujukan lanjutan

- `references/6-report-shape-that-survives-triage.md`
- `references/4e-thresholds-computed-twice-revisions-pinne.md`
- `references/4d-aturan-fork-baru-eip-cap-audit-penegakann.md`

## Perintah kunci

1. Ambil delta fork yang dipin proyek

```bash
git clone --depth 50 $REPO && cd $(basename $REPO .git) && git diff --stat <pin> HEAD | tail -30
```

2. Jalankan test konsensus di paketnya

```bash
go test ./consensus/... -run 'TestVerifySeal|TestSnapshot' -v
```

3. Baca angka on-chain dari RPC alternatif

```bash
cast chain-id --rpc-url $RPC && cast block latest --rpc-url $RPC | head -20
```

4. Bukti rotasi coinbase

```bash
cast block-number --rpc-url $RPC >/dev/null; for i in 1 2 3; do cast block latest --rpc-url $RPC | grep -i 'miner\|author' ; sleep 2; done
```

## Jebakan

- **Clique `verifySeal`**: signer dipulihkan dengan `ecrecover(header)` lalu dicek ada di `snap.Signers`; signer yang sama dalam `len(signers)/2 + 1` blok terakhir ditolak (`errRecentlySigned`), dan `Difficulty` wajib `diffInTurn`/`diffNoTurn` sesuai giliran. Tulis test yang melanggar satu aturan saja.
- **Snapshot voting**: perubahan signer butuh mayoritas dan jeda epoch; menghitung `snap` dari header, bukan dari state RPC, adalah sumber split-brain.
- **Versi upstream**: rilis terakhir yang dicek 2026-12-21: cosmos-sdk v0.55.2 dan cometbft v0.40.1. `replace` ke tag lebih lama berarti patch hilang — bandingkan `git diff` pin vs HEAD.
- **RPC pihak ketiga** bisa ter-geo-block; verifikasi `eth_chainId` dulu sebelum memakai angka.
- **Jangan pernah** menaikkan temuan menjadi "critical consensus break" tanpa test yang gagal di upstream; klaim tanpa test akan diturunkan ke theoretical.

## Kriteria selesai

- [ ] Invariant konsensus yang pecah disebut eksplisit (fungsi, file:baris) dan dibuktikan `go test` yang lulus.
- [ ] Kontrol negatif (test tanpa pelanggaran) juga lulus.
- [ ] Angka on-chain berasal dari RPC yang tidak dikontrol proyek, state read-only.
- [ ] Laporan menyebut revisi yang dipin dan perbedaan terhadap HEAD.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://github.com/ethereum/go-ethereum/blob/master/consensus/clique/clique.go — `verifySeal`: ecrecover, `snap.Signers`, `errRecentlySigned` (limit len/2+1), cek difficulty.
- https://github.com/cosmos/cosmos-sdk/releases — Rilis terakhir dicek 2026-12-21: v0.55.2 (2026-12-05).
- https://github.com/cometbft/cometbft/releases — Rilis terakhir dicek 2026-12-21: v0.40.1 (2026-12-05).
