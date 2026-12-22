---
name: base-chain-defi
description: 'Use when deFi on Base chain — ParaSwap, flash loans, DEX.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Base Chain DeFi Operations

## When to Use

- Operasi DeFi di Base (chainId 8453): swap, flash loan, LP, atau PoC temuan.
- Perlu alamat kontrak Base yang benar (WETH, USDC, Aave Pool, Permit2, Universal Router).
- Bounty Base/DeFi butuh reproduksi serangan (mis. Basin `sync()` donation).

- Bukan untuk: DeFi di Ethereum L1 atau L2 lain — alamat dan router-nya berbeda; jangan salin alamat dari sini.

## Prinsip Dasar
- Gas super murah: 0.006 gwei. Gas cost per tx ~$0.001-0.05.
- ETH = WETH: Native token `0x4200000000000000000000000000000000000006`.
- Router beda dari Ethereum: banyak kontrak Ethereum mainnet tidak kerja di Base.

## DEX Compatibility (Base Chain)
| DEX | Address | Status | Notes |
|-----|---------|--------|-------|
| **ParaSwap API** | `api.paraswap.io` | ✅ **Working** | Free, no key. Always use this |
| Uniswap V3 SwapRouter | `0xE592427A...` | ❌ **Stub** | Gas <35k, selector 0x414bf389 NOT in bytecode |
| Uniswap Universal Router | `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7` | ✅ **Real** | `execute(bytes,bytes[],uint256)` |
| Aerodrome | Various | ❌ Custom | Solidly fork, incompatible interface |
| PancakeSwap | `0x13f4EA83...` | ❌ Custom | Uses Universal Router pattern |

**CRITICAL**: `0xE592427A0AEce92De3Edee1F18E0157C05861564` (Ethereum mainnet SwapRouter) is deployed at the same address on Base but is a **stub** — it has code, accepts calls, but the `exactInputSingle` function does NOT exist in its bytecode. Transaction succeeds (status=1) with gas <35k and 0 logs — no swap executes. **Do NOT use this address.**

**Rule**: Jangan coba direct DEX. Selalu pake ParaSwap.

## Key Addresses (Base Chain)

| Contract | Address |
|----------|---------|
| ParaSwap TokenTransferProxy | `0x93aAAe79a53759cD164340E4C8766E4Db5331cD7` |
| Uniswap V3 Universal Router (CORRECT) | `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` |
| WETH | `0x4200000000000000000000000000000000000006` |
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |
| Aave V3 Pool | `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5` |

### Flow
1. Get price: GET `/prices/?srcToken=&destToken=&amount=&srcDecimals=&destDecimals=&side=SELL&network=8453`
2. Get tx: POST `/transactions/8453` with priceRoute
3. Approve TokenTransferProxy for source token
4. Execute signed tx to `tx_data.to` with `tx_data.data`

## Flash Loan (Aave V3 Base)
Pool: `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5`
- Interface: `flashLoanSimple(address,address,uint256,bytes,uint16)` — works on Base
- Alternative: `flashLoan()` (multi-asset) with arrays — also works, but `flashLoanSimple` is simpler
- Premium = amount * 5 / 10000 (0.05%)
- Test with 1 wei first

### ParaSwap API — Works for Wallet Swaps, NOT for Flash Loan Contracts

ParaSwap's `/transactions/8453` endpoint performs a **live balance check** of `userAddress` at quote time. This means:
- Wallet swaps: ✅ Works (wallet has balance + allowance)
- Flash loan contracts: ❌ Fails with 400 "Not enough X balance" — contract has 0 balance at quote time
- Even using whale addresses as `userAddress`: ❌ Fails with allowance errors or 500 Internal Server Error

**Workaround:** Pre-fund the contract with 1 wei of each token before calling the API, OR use direct Uniswap V3 pool swaps instead (see `flash-loan-arbitrage` skill).

## Sending Raw Calldata with cast send

For complex contract calls where `cast send $TO "func(args)"` syntax fails:

```bash
cast send --rpc-url $RPC --private-key $PK --legacy --data $CALLDATA $TARGET
```

This is essential for:
- Universal Router execute() calls with custom command encoding
- ParaSwap Augustus swap data from API response
- Contract calls with complex struct parameters

## Kerangka laporan temuan (template)

```markdown
## Summary
[One paragraph: what, where, impact]

**Severity:** [Critical/High/Medium/Low]
**Type:** [Economic/Reentrancy/Access Control/...]  
**Affected:** [Contract.sol — function() line N]

## Vulnerability Details
[Root cause explanation + code snippet]

## Attack Flow
1. [Step 1]
2. [Step 2]
...

## Proof of Concept
[Full Foundry test code that reproduces the attack]

## Impact
[Concrete financial impact, % loss, worst case scenario]

## Root Cause Analysis
[Why it happened — missing check, wrong assumption, etc.]

## Fix Recommendation
[Code snippet of the fix]

## References
[Links: source, audits, whitepaper]
```

**Before submitting**: cross-reference existing audit reports. Search PDFs with `strings` or PyPDF2 for keywords matching your finding. If the finding appears in a prior audit, the bounty program will reject as "known issue".

### Basin Donation/Sync PoC Recipe

The Basin ConstantProduct2 Well (`x*y = s^2`) is vulnerable to a donation attack via the public `sync()` function:

1. Attacker deposits dust (1 wei each token) via `addLiquidity()`
2. Donates X tokens directly to the Well address (bypassing `addLiquidity`)
3. Calls `sync(attacker, 0)` — reads actual `balanceOf()` (including donated tokens), mints LP
4. Victim deposits normally → their LP is diluted
5. Attacker calls `removeLiquidity()` → recovers donation + ~9% of victim's deposit

**Fix**: Either mint minimum LP to address(0) in `init()`, or restrict `sync()` to the Aquifer deployer.

**Audit note**: Both Cyfrin and Halborn audited Basin but did NOT flag this. The `sync` function is zero occurrences in both audit reports.

**Note**: The full Basin donation/sync PoC and bug bounty report are in `references/basin-donation-attack.md`. The standalone report file is at `/root/.hermes/superagent-v7/tools/Basin_Bug_Bounty_Report.md`.

## Jebakan

- **SwapRouter `0xE592427A...` di Base adalah stub**: `exactInputSingle` tidak ada di bytecode; tx sukses (status=1), gas <35k, 0 log, tanpa swap. Jangan dipakai.
- **Router mainnet tidak otomatis ada di Base**: cek bytecode/selector dulu; Uniswap V3 di Base pakai Universal Router `0xfdf682f5...`.
- **ParaSwap `/transactions/8453` cek saldo `userAddress` saat quote**: kontrak tanpa saldo gagal 400 "Not enough X balance"; pre-fund 1 wei tiap token atau swap langsung lewat pool.
- **Calldata kompleks**: pakai `cast send --legacy --data $CALLDATA $TARGET`, bukan sintaks `func(args)`.
- **Flash loan**: premium 5/10000 (0.05%); uji 1 wei dulu sebelum ukuran penuh.
- **Basin `sync()`**: donasi langsung ke Well menaikkan `balanceOf` yang dibaca `sync` → LP victim terdilusi; Cyfrin dan Halborn tidak menandai fungsi ini.
- **Duplikat**: sebelum submit, cari temuan yang sama di audit report lama (PDF via `strings`/PyPDF2); "known issue" ditolak.

## Sumber

- https://doc.paraswap.network/ — API ParaSwap (price, transaction, network 8453).
- https://docs.base.org/ — Base chain: chainId, RPC, kontrak pra-deploy.
- https://docs.uniswap.org/contracts/v3/overview — Universal Router dan pool V3.
- https://docs.aave.com/developers/ — Aave V3 `flashLoanSimple`, premium, alamat Pool.

## Detail references
- `references/paraswap-api.md` — berkas pendukung skill ini

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/defi-audit-bug-bounty-methodology.md` — DeFi Audit / Bug Bounty Methodology
- `references/pitfalls.md` — Pitfalls
