---
name: audit-finding-patterns
description: 'Use when auditing Solidity for HIGH/CRITICAL bugs.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: defensive-security
---

# Audit Finding Patterns — How Top Firms Think

## When to Use
Use when auditing Solidity for HIGH/CRITICAL bugs.

Extracted from 351 reports / 6,500+ findings: Sigma Prime (141), Halborn (190), Trail of Bits (4), OpenZeppelin (3), C4 (6+138 wardens), Consensys Diligence (6), New Alchemy (1).

- Bukan untuk: menjalankan matriks alat (Slither/Aderyn/Medusa) → `defensive-security/smart-contract-audit-tooling`; bukti formal Z3/Halmos → `defensive-security/formal-verification-tooling`; menulis PoC Foundry lengkap → `software-development/defi-security-audit`.

**Pemicu tambahan:**
- Ada temuan kandidat dan perlu memutuskan HIGH/CRITICAL atau buang.
- Menyusun checklist pra-submit untuk kontes C4/Sherlock atau laporan klien.
- Ingin mencocokkan pola bug yang sering diterima di laporan firma audit.

## Specific Bug Patterns (by frequency)

### Missing Input Validation (#1 most common)
- Permit/signature functions: check token address, amount, caller
- C4-Revert H-01: permit2 accepts ANY ERC20 as USDC

### Copy-Paste Bugs
- Similar functions with wrong variable updated
- C4-Superposition H-01: update_emergency_council updates nft_manager

### Missing Bounds Checks
- lower < upper, index < length, value > 0
- C4-Superposition H-03: mint_position without lower < upper check

### Rounding Direction Exploitation
- Floor vs Ceil = who absorbs the loss?
- Check: sum of all parts == total? (invariant)

### Approval Not Revoked on Transfer
- ERC721/ERC20 transfer must clear approvals
- C4-Superposition H-02: NFT reclaim via stale approval

### Stale Index / Desync
- Per-user state not updated after partial settlement
- Panoptic: insolvent user charged interest repeatedly

### TTL/Expiry State (K2/Soroban)
- Missing state ≠ zero state. unwrap_or(0) = DANGEROUS
- Always fail closed, not open

### Tuple Destructuring Order
- Multi-return functions: caller binds wrong order
- Panoptic: getEMAs() returns (spot,fast,slow) but caller reads (eons,slow,fast)

### Off-by-One in Assembly
- Calldata: arr.offset points to LENGTH word, not first element
- Need +0x20 to skip length. Last element often missed.

### Packed Storage Carry
- Addition to packed fields overflows into adjacent bits
- Use mask + OR, never addition

## Oracle Validation Checklist
```
□ updatedAt != 0
□ answeredInRound >= roundId
□ answer > 0
□ answer < maxAnswer
□ Staleness: block.timestamp - updatedAt < threshold
□ Fallback: what if oracle down?
□ Circuit breaker: what if price hits min/max?
```

## Pre-Submit Checklist
```
□ Permissionless? (no admin action needed)
□ Profit incentive? (attacker gains $)
□ Coded PoC? (not just description)
□ Honest severity? (no overclaim)
□ Checked duplicates?
□ In-scope contract?
□ Existing mitigations checked?
□ Combinable with other findings?
□ Quantifiable impact? ($ amount)
□ Simple fix? (1-line = more likely valid)
□ Upgrade/migration gap? (new state var uninitialized)
□ Rounding → total loss? (division to 0)
□ Cross-chain replay/spoof?
□ Callback/hook context leak?
□ Governance manipulation?
□ Liquidation failure path?
□ Internal == external balance?
□ Reentrancy guard on all external calls?
□ Fee/interest math correct?
□ Docs match on-chain reality? (addresses, strategy types, parameters)
□ External vault withdrawal limits checked? (maxWithdraw vs full position)
□ Strategy contracts match docs? (swapped without disclosure?)
□ Aggregate liquidity: collateralSupply vs availableToWithdraw per token?
□ Alternative exit paths checked? (no bypass around withdrawal caps?)
□ External strategy/vault source code READ? (not just protocol's own contracts)
□ Swap math approximation verified? (output matches curve at final position)
□ Transient storage reentrancy guard recognized? (don't FP-flag EIP-1153)
□ Extension/hook state writes during simulate-and-revert checked?
□ collectFees/surplus donation attack surface checked? (who receives surplus?)
□ Oracle blacklist/whitelist bypass via permissionless functions? (register clears blacklist?)
□ L2 future tolerance checked? (MAX_TIME_DELTA + FUTURE_TOLERANCE total staleness?)
□ Permissionless oracle push griefing? (monotonicity front-run?)
□ Factory bin validation checked? (lengthE6=0, distance overflow, bin count limits?)
□ EXTSLOAD storage layout alignment verified? (slot constants match pool layout?)
□ Unchecked block multiplications bounded? (verify each product < 2^256)
□ Fee-on-transfer / rebase token compatibility? (balanceOf checks reject them?)
□ Pause levels: can LPs always exit? (removeLiquidity NOT paused?)
□ Cross-operation cap consistency? (does each operation's cap check read ALL state dimensions?)
□ Forced donation check? (if msg.value flows to victim not attacker, it's NOT an exploit — trace ETH flow!)
□ Same-typed argument order checked at every call site? (args match the signature AND the sibling call that does the same job?)
```

## Firm-Specific Style
- **Sigma Prime** (141 reports): formal/academic; upgrade migration gaps, rounding-to-total-loss, cross-chain, liquidation failure. Always has Test Suite appendix.
- **Halborn** (190 reports): direct/actionable, "(HAL-01) TITLE - SEVERITY"; access control, reentrancy, input validation, inflation attacks. Top recurring: missing zero-addr check (~40%), missing reentrancy guard (~35%), floating pragma (~30%).
- **Trail of Bits**: combination exploits, invariant testing, conservative severity (no Critical)
- **OpenZeppelin**: standards compliance, memory/assembly, signature malleability, inflation attacks
- **C4 Wardens**: creative, economic reasoning, PoC-driven, speed matters

## Bug-Report-Driven Audit Procedure (ACTIVE — run every audit)

See `references/bug-report-detection-procedure.md` for the full 5-phase procedure derived from 4,611 findings across 20 contests. Converts pattern recognition into targeted checks:
1. Entry-point-to-side-effect mapping (Basin H-01 pattern — highest value, 1.9% acceptance)
2. Acceptance-rate-guided prioritization (focus on ≥50% acceptance patterns first)
3. 14 detection rules as a 30-60 minute per-protocol checklist
4. Submit-or-skip decision tree (SPECIFIC + EXPLOITABLE + NOT_BY_DESIGN + NOT_MEV + NOVEL + PoC)
5. Contest-specific calibration (small vs large, Sherlock vs C4)

**Run AFTER line-by-line reading, BEFORE final verdict.**

## References
- See `references/firm-report-sources.md` for public report repos/URLs (Sigma Prime, Halborn, ToB, OZ) and bulk-extraction workflow
- See `references/bug-report-detection-procedure.md` for the active 5-phase audit procedure from 4,611 findings
- See `references/acceptance-rate-data.md` for per-pattern acceptance rates and contest-level data

## Detail references
- `references/6-meta-patterns.md` — 6 Meta-Patterns
- `references/mature-protocol-audit.md` — berkas pendukung skill ini

## Alur Kerja

1. **Petakan entry point → side effect**: fungsi external/public → state, token, atau ETH yang bergerak.
2. **Cocokkan 10 pola frekuensi tinggi**; catat `file:line` tiap kandidat.
3. **Jalankan Oracle Validation Checklist** untuk setiap harga/feed/signature.
4. **Tulis PoC Foundry** di fork; ukur kerugian dalam wei/token, bukan narasi.
5. **Gate submit**: SPECIFIC + EXPLOITABLE + NOT_BY_DESIGN + NOVEL + PoC.
6. **Kalibrasi severity** dengan gaya firma/kontes; satu root cause = satu temuan.

## Perintah

```bash
slither . --exclude-dependencies
forge test --match-test test_PoC --fork-url "$RPC" -vvvv
grep -rnE 'tx.origin|delegatecall|assembly|selfdestruct' src/ | head -40
grep -rnE 'function (permit|initialize|rescue|withdraw|mint)' src/
grep -rn 'tx.origin\|delegatecall\|assembly' src/ | wc -l
```

## Jebakan

- Temuan tanpa PoC ditolak atau diturunkan; sertakan langkah reproduksi dan angka dampak.
- "Missing zero-address check" umumnya Low/Info — jangan dijual High.
- Desain dengan trusted admin/owner bisa "by design"; baca trust model dan docs.
- Copy-paste bug baru High bila variabel salah benar-benar terekspos ke fungsi external.
- Rounding butuh kerugian terukur (angka di PoC), bukan teori.
- Kontes: known issues, duplikat, dan isu yang di-acknowledge sponsor ditolak.
- Frekuensi pola ≠ severity; severity ditentukan dampak yang bisa dibuktikan.
- Jangan menggabungkan beberapa root cause dalam satu laporan — triager menutupnya sebagai tidak spesifik.

## Sumber

- https://github.com/code-423n4
- https://github.com/trailofbits/publications
- https://github.com/sigp/public-audits
- https://github.com/OpenZeppelin/openzeppelin-contracts/tree/master/audits

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
