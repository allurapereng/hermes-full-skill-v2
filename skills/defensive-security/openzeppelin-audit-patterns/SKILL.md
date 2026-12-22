---
name: openzeppelin-audit-patterns
description: "Use when audit Solidity terhadap standar OpenZeppelin v5."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [audit, solidity, openzeppelin, erc20, proxy]
triggers:
  - "audit kontrak memakai OZ v5"
  - "cek deviasi pola ERC20/ERC4626/proxy"
  - "review upgradeability dan access control"
dependencies: [solidity, forge, cast]
metadata:
  hermes:
    category: defensive-security
    tags: [audit, openzeppelin, solidity]
    related_skills: [manual-review-engine, audit-finding-patterns, audit-completion-protocol]
---

# OpenZeppelin v5.6.1 — Audit Baseline

## When to Use

- Audit kontrak Solidity yang mengklaim mengikuti OZ v5.
- Perlu membandingkan implementasi kontrak dengan pola OZ (ERC20, ERC4626, proxy, access control).
- Menulis laporan yang merujuk pola standar.
- Bukan untuk: kontrak v4 atau Solidity pra-0.8 tanpa konteks migrasi (pakai tabel breaking change + `manual-review-engine`); non-EVM; kripto primitif (pakai `crypto-implementation-audit`).

Use when: auditing any Solidity contract, reviewing DeFi protocol security, checking if a protocol follows OZ standards, or writing bug bounty reports that reference standard patterns.

**Core principle:** OZ is the industry standard. Deviations from OZ patterns are findings. If a protocol rolls its own ERC20/proxy/access control instead of using OZ, that's a yellow flag.

## ERC20 — _update() Architecture

OZ v5 routes ALL transfer/mint/burn through ONE function:
```solidity
function _update(address from, address to, uint256 value) internal virtual {
    if (from == address(0)) _totalSupply += value;  // mint
    else _balances[from] -= value;
    if (to == address(0)) _totalSupply -= value;    // burn
    else _balances[to] += value;
    emit Transfer(from, to, value);
}
```

**Audit checks:**
- If token overrides `_transfer()` instead of `_update()` → may bypass mint/burn hooks
- If infinite allowance (`type(uint256).max`) IS decremented → breaks standard UX
- If no zero-address checks → tokens can be burned to address(0) accidentally
- If `transfer()` returns false instead of reverting → use SafeERC20 or check return

## ERC4626 Vault — Donation Attack

**OZ mitigation (virtual shares):**
```solidity
_convertToShares: assets.mulDiv(totalSupply() + 10**offset, totalAssets() + 1, Floor)
_convertToAssets: shares.mulDiv(totalAssets() + 1, totalSupply() + 10**offset, Floor)
```

**Audit checks:**
- [ ] Vault uses raw `totalSupply()/totalAssets()` without +1? → DONATION ATTACK VIABLE
- [ ] `sync()` reads `balanceOf()` instead of stored reserves? → same attack vector (Basin bug)
- [ ] ERC4626 combined with ERC20FlashMint? → CRITICAL: flash-mint inflates supply without collateral
- [ ] CEI pattern: `_deposit` = transferIn THEN mint; `_withdraw` = burn THEN transferOut

## Proxy Patterns

### ERC-1967 Storage Slots
```
Implementation: 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc
Admin:          0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103
Beacon:         0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50
```
Verify: `cast storage $PROXY 0x360894... --rpc-url $RPC`

### UUPS Audit Checklist
- [ ] `_authorizeUpgrade()` has access control? (Missing = anyone can upgrade)
- [ ] Implementation constructor calls `_disableInitializers()`?
- [ ] `proxiableUUID()` has `notDelegated` modifier? (Prevents proxy-to-proxy loop)
- [ ] Storage layout compatible across versions?

### Transparent Proxy
- Admin = immutable (constructor-set). Admin can ONLY call `upgradeToAndCall()`.
- Users can NEVER call upgrade functions — transparent routing prevents selector clashing.

## Access Control

### Ownable v5
- Explicit `constructor(address initialOwner)` — NOT msg.sender (v4 change)
- `renounceOwnership()` → address(0), IRREVERSIBLE. Check no critical functions need owner after.
- Prefer `Ownable2Step` for production (propose + accept pattern)

### AccessControl
- `DEFAULT_ADMIN_ROLE = 0x00` — admin of itself. Must be secured.
- `renounceRole()` requires `callerConfirmation == msg.sender` (anti-phishing)

## Security Utilities

### ReentrancyGuard
- v5: storage-based (slot `0x9b779b...`), NOT_ENTERED=1, ENTERED=2
- v6: deprecated → EIP-1153 transient storage (cheaper)
- Audit: check ALL external-call functions have `nonReentrant`

### SafeERC20
- Handles tokens that don't return bool (USDT)
- `forceApprove()` for USDT-style approve (set 0 first, then value)
- Assembly: `success := and(success, and(iszero(returndatasize()), gt(extcodesize(token), 0)))`
- **Audit:** Direct `token.transfer()` on external tokens without SafeERC20 = silent failure risk

### Create2
- `address = keccak256(0xff ++ deployer ++ salt ++ keccak256(bytecode))`
- Salt reuse with same bytecode = revert (address occupied)
- Used by drainers for predictable child contract addresses

## V5 vs V4 Breaking Changes (for auditing older codebases)

| Change | V4 | V5 |
|--------|----|----|
| Ownable constructor | `Ownable()` (msg.sender) | `Ownable(address initialOwner)` |
| Errors | `require("string")` | Custom errors |
| SafeMath | Required | Removed (Solidity 0.8+) |
| `_setupRole()` | Exists | Removed → `_grantRole()` |
| Proxy admin | Mutable storage | Immutable |

## Quick Reference

Full master docs:
- `~/.hermes/superagent-v7/tools/OZ_MASTER.md` — core contracts (20K chars)
- `~/.hermes/superagent-v7/tools/OZ_FULL_MASTER.md` — Wizard + Defender + Advanced (24K chars)
- `~/.hermes/superagent-v7/tools/OZ_GOVERNANCE_MASTER.md` — Governance deep dive (23K chars)

Source: clone `https://github.com/OpenZeppelin/openzeppelin-contracts` (v5.6.1, 368 contracts)

## Reference Files

- `references/mature-protocol-audit-lessons.md` — why mature protocols (Ampleforth) resist bug hunting, triage heuristic for skipping vs diving deep
- `references/huff-language-audit.md` — Huff low-level EVM language: syntax, Huffmate library, 8-step audit process, common silent bugs, gas comparison
- `references/safe-defi-patterns-morpho-aave.md` — 10 safe patterns from Morpho Blue + Aave V3.1 (stored accounting, virtual shares, rate-based ERC4626, optimistic accounting, per-market isolation). Deviations from these = audit findings.
- `references/lst-lrt-audit-patterns.md` — LST/LRT audit patterns from EtherFi, Lido VaultHub, Kelp rsETH. Token type → attack class mapping, defense layer inventory, LST-specific checklist.

## Detail references

- `references/governance-governor-timelockcontroller.md` — Governance — Governor + TimelockController

## Perintah kunci

1. Cek versi OZ yang dipakai

```bash
grep -R 'openzeppelin-contracts' foundry.toml lib/ 2>/dev/null | head; git -C lib/openzeppelin-contracts describe --tags --always
```

2. Cari override yang menyimpang dari v5

```bash
grep -Rn 'function _transfer\|function _update\|_authorizeUpgrade\|_disableInitializers' src/
```

3. Verifikasi slot implementasi ERC-1967

```bash
cast storage $PROXY 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC
```

## Jebakan

- **Baseline bergeser.** Rilis terakhir yang dicek 2026-12-21: v5.7.0 (2026-07-29); skill ini masih aman dipakai untuk v5.6.1 dan menyebut delta 5.7.0.
- **5.7.0 breaking**: `EIP712` menghapus fallback storage untuk `name`/`version` panjang — keduanya wajib `ShortString` (≤31 byte) atau constructor revert; error `ERC2771ForwarderFailureInAtomicBatch` diganti nama; error Governor `GovernorQueueNotImplemented` diganti.
- **ERC4626 memakai `10 ** _decimalsOffset()`** (bukan `10**offset` bebas); offset ≥78 overflow — relevan saat menghitung virtual shares.
- **ReentrancyGuardTransient** ada di v5 dan ikut ditandai stateless pada rilis 5.x terbaru; jangan sebut 'v6 deprecated' tanpa cek changelog.

## Kriteria selesai

- [ ] Setiap deviasi dari pola OZ disebut dengan file:line dan dampaknya.
- [ ] Checklist ERC20/ERC4626/proxy/access control terisi untuk kontrak in-scope.
- [ ] Versi OZ yang dipakai proyek dicocokkan dengan changelog (5.7.0 untuk 2026).
- [ ] Klaim 'aman karena OZ' disertai pengecekan override/hook, bukan asumsi.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/CHANGELOG.md — 5.7.0 (2026-07-29): breaking EIP712 ShortString, rename error ERC2771Forwarder/Governor.
- https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/contracts/token/ERC20/extensions/ERC4626.sol — Konversi memakai `10 ** _decimalsOffset()`; catatan overflow offset ≥78.
- https://github.com/OpenZeppelin/openzeppelin-contracts/releases — Rilis terakhir yang dicek 2026-12-21: v5.7.0.
