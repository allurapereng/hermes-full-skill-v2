# UACatsDivision Audit Case Study (HackenProof, Jul 2026) — ACCEPTED & PAID

## Outcome
- **Status:** ✅ ACCEPTED & PAID (first paid bounty for user)
- **Severity:** LOW
- **Category:** Business Logic Errors
- **Title:** Overpayment in mintNFTs() Not Refunded — Excess ETH Extractable by Owner
- **Finding:** Overpayment in mintNFTs() not refunded — excess ETH extractable by owner

## Target
- **Program:** `hackenproof.com/programs/uacatsdivision-smart-contracts`
- **Contract:** `0xb95712AC7Fbf54Ab3FD10C86FD1e9463C8461bf5` (Ethereum)
- **Type:** ERC-721 NFT mint, 86 lines, Solidity 0.8.17, OZ v4.8.0
- **Token:** UACD, 3533/10000 minted, sale active, price 0.065 ETH
- **Owner:** `0xe8eeE66A90270488DF98Ca631961b5ED60cD4dB7` (EOA)
- **Creator org:** `github.com/UACatsDivision` (0 public repos, Ukraine)

## Source Retrieval
- GitHub org: 0 public repos
- Blockscout search: `eth.blockscout.com/api/v2/search?q=UACats` → found token + contract
- Blockscout source: `eth.blockscout.com/api/v2/smart-contracts/0xb957...` → 86 lines + 12 OZ imports
- Website: `uacatsdivision.com` returns 200 but no useful content for audit

## Tools Run (ALL)
| Tool | Result |
|------|--------|
| Slither (101 detectors) | 3 INFO (solc version, low-level call, naming) |
| Semgrep (5 custom rules) | 0 findings |
| Aderyn (88 detectors) | 0 HIGH, 6 LOW (style/centralization) |
| Echidna (50K runs) | ALL PASS |
| Medusa (50K runs) | 4/4 PASS |
| Halmos (5 properties) | 5/5 PASS |
| Z3 (6 proofs) | 6/6 PROVEN |
| Foundry fuzz (256 runs) | PASS |
| Foundry local (12 tests) | 12/12 PASS |
| Foundry fork (11 tests) | 11/11 PASS |
| Deep attacks (10 tests) | 9/10 PASS (1 test issue) |
| Deep economic (10 tests) | 10/10 PASS |
| Deep storage (7 tests) | 7/7 PASS |
| Deep bytecode (3 tests) | 3/3 PASS |

**Total: 57+ tests, 10+ tools, 0 HIGH/CRITICAL/MEDIUM**

## Findings
1. **LOW: Overpayment not refunded** — `require(msg.value >= amount * PRICE)` uses `>=`. Excess ETH stays in contract, owner extracts via `withdraw()`. On-chain confirmed: user paid 0.5 ETH for 0.065 ETH NFT, 0.435 ETH lost. **← SUBMITTED & PAID**
2. **INFO: Owner bypasses MAX_PER_ACCOUNT** — `mintNFTsOwner()` doesn't check `_alreadyMinted`. Owner minted 100 (>99 limit). By design for team allocation.
3. **INFO: Solc 0.8.17 known bugs** — VerbatimInvalidDeduplication, FullInlinerNonExpressionSplitArgumentEvaluationOrder. Not exploitable in this contract.
4. **INFO: No ERC2981 royalties** — Marketplaces can't enforce creator fees.
5. **INFO: No ERC721Enumerable** — Can't enumerate tokens on-chain.

## Submission Workflow (confirmed)
User asked for each HackenProof form field sequentially:
1. **Category** → "Business Logic Errors" (from long dropdown list)
2. **Title** → `Overpayment in mintNFTs() Not Refunded — Excess ETH Extractable by Owner`
3. **Vulnerability Details** → Root cause + code snippet + missing refund + on-chain state
4. **Validation Steps** → Foundry setup + forge test command + expected output
5. **PoC** → 4-proof Foundry test as `.sol` file
6. **Delivery** → ZIP with `OverpaymentPoC.t.sol` + `UACatsDivision.sol`

## Key Lessons
1. **LOW findings ARE worth submitting on HackenProof** — accepted and PAID, builds reputation
2. **Simple contracts still have findings** — 86 lines, but overpayment logic was flawed
3. **Deep audit techniques matter even for simple contracts** — bytecode/storage/economic analysis found edge cases (renounceOwnership fund lock, dead owner) that standard tools missed
4. **Speed matters for reputation** — write the LOW report in 15 min, submit, move on
5. **HackenProof form fields** — user needs category, title, details, validation steps, PoC provided sequentially as copy-paste content
6. **ZIP delivery** — package PoC + source in a downloadable ZIP for the user
7. **Time management** — should have triaged in 30 min and written report. Instead spent hours running all tools. For reputation building: quick triage → find LOW → write report → submit → pivot.

## On-Chain State (at audit time)
```
totalSupply:    3,533 / 10,000
saleIsActive:   true
owner:          0xe8ee...4dB7 (EOA)
contract bal:   0 ETH (owner already withdrew all)
owner minted:   100 (> MAX_PER_ACCOUNT 99)
baseURI:        ipfs://bafybeihi32m...
```
