# Coinbase Cantina Bounty Audit Case Study (Jul 2026)

## Target
- Bounty: https://cantina.xyz/bounties/55316f42-3c5e-4746-9bd0-0f18dcbc344b
- Max reward: $5,000,000 (Tier 0) / $500,000 (Tier 1)
- Findings submitted: 1,411+
- Tier 0: Base, cbBTC, cbETH
- Tier 1: All other Coinbase mainnet contracts (Flywheel, Commerce, BuilderCodes, etc.)

## Scope (7 repos, 30+ contracts, ~10,000 lines)
1. coinbase-smart-wallet (CoinbaseSmartWallet, MultiOwnable, ERC1271, Factory)
2. coinbase-smart-wallet-permissions (SpendPermissionManager)
3. coinbase-extended-token (ExtendedOptimismMintableToken, EIP3009, Blacklistable)
4. coinbase-commerce / commerce-payments (AuthCaptureEscrow, Transfers, 6 collectors, TokenStore)
5. flywheel (Flywheel core, CashbackRewards, BridgeReferralFees, SimpleRewards, AdConversion, CampaignHooks, Campaign)
6. builder-codes (BuilderCodes ERC721)
7. Tier 1 standalone (RecoverySigner, MultiChainWithdrawer, LinearUnlocker, ERC20FundingConduit)

## Finding: CashbackRewards maxRewardBps Cap Bypass (MEDIUM)
- File: src/hooks/CashbackRewards.sol, line 325
- Bug: `_validatePaymentReward()` for SEND/DISTRIBUTE only counts `distributed`, ignores `allocated`. ALLOCATE correctly counts both.
- Attack: allocate(cap) + send(cap) = 2x the configured maxRewardBps cap
- Proof: Z3 SAT + Foundry 6/6 PASS
- Severity: MEDIUM (requires MANAGER role, Low likelihood + Medium impact)
- Submitted via Cantina form, Target Asset = "Other" (Flywheel not in dropdown), Tier 1

## Tool Matrix (14/18 tools ran)
| Tool | Repos | Result |
|------|-------|--------|
| Manual line-by-line | 10,000+ lines | FOUND BUG |
| Slither | 7/7 repos | 0 real (all FP) |
| Semgrep custom | 6/6 repos | 2 noise |
| Aderyn | 4/4 repos | 9 HIGH → all FP |
| Mythril | 12 contracts | 0 issues |
| Foundry tests | 222/222 | PASS |
| Foundry fuzz 10K | BuilderCodes | 142/142 PASS |
| Foundry invariant | BuilderCodes | PASS |
| Echidna 50K | BuilderCodes | 4/4 PASS |
| Medusa 50K | BuilderCodes | 48/48 PASS |
| Halmos | Smart Wallet | 2/3 PASS (1 INFO) |
| Z3 SMT | CashbackRewards | SAT — PROVEN |
| Foundry PoC | CashbackRewards | 6/6 PASS |
| Blockscout API | Tier 1 sources | verified |

Blocked: Certora (no API key), Kontrol/KEVM (dep hell), Dedaub (Cloudflare + license), CodeQL (no Solidity)

## Key Lessons

### 1. Automated tools are BLIND to logic bugs
ALL 13 automated tools (Slither, Mythril, Aderyn, Semgrep, Echidna, Medusa, Halmos) missed the CashbackRewards bug. Only manual line-by-line + Z3 found it. Logic inconsistencies between operation types are invisible to pattern-matching detectors.

### 2. Aderyn FP rate on mature codebases is ~100%
9 HIGH findings across 4 repos, ALL false positive:
- Reentrancy: contract uses ReentrancyGuardTransient (Aderyn doesn't detect transient storage guards)
- Arbitrary from: standard ERC721 override with built-in auth
- Locked ether: no payable function exists
- Unprotected initializer: factory deploys + initializes atomically

### 3. Slither reentrancy FPs on transient guards
Flywheel uses `ReentrancyGuardTransient` (Solady). Slither flags 4 "reentrancy" findings — all blocked by nonReentrant on every external entry point. Slither doesn't understand EIP-1153 transient storage guards.

### 4. Multi-repo dependency hell is the #1 time sink
Fixing build issues for Permissions (OZ v4→v5, account-abstraction v0.6, webauthn-sol submodules) and Extended Token (Optimism bedrock path changes, missing Semver/Constants stubs) took more time than the actual audit. Strategy: fix deps ONE AT A TIME, rebuild after each.

### 5. Mythril solc-json format is SETTINGS-ONLY
Full standard JSON (`{"language": "Solidity", ...}`) → "Unknown key 'language'". Remappings in --solc-args → "remappings not accepted in Standard JSON mode". Correct: settings-only JSON with remappings array + optimizer + viaIR.

### 6. Coinbase code quality is TOP TIER
10,000+ lines, 4 previous audits (Cantina x2, Certora, Code4rena), 1,411 researcher submissions. Only 1 finding across the entire scope. This is the hardest target audited to date.

### 7. Cantina form has no PoC file upload
Paste PoC code inline in description. Cantina runs automated quality checker ("N needs work"). Title: no parentheses/brackets. Target Asset: pick from scope dropdown or "Other".

### 8. Cantina form field-by-field guidance (confirmed workflow)
User fills the form sequentially and asks for each field:
1. **Target Asset:** "Flywheel" if in dropdown, else "Other" with full details (name, address, chain, repo, file, function)
2. **Severity:** Medium — map via their Impact × Likelihood grid (Low likelihood + Medium impact = Medium)
3. **Finding Title:** No parentheses. Plain text. E.g. `CashbackRewards maxRewardBps cap bypass via allocate and send inconsistency`
4. **Finding Description:** Full report inline — Summary, Vulnerable Code, Attack Scenario, Impact, PoC code, Fix
5. **Quality checker:** Shows "74 needs work" → needs more detail (PoC inline, line numbers, impact quantification)

### 9. Post-audit backup is MANDATORY
User explicitly demands: "backup aja semuanya. jangan sampai ada yg tertinggal"
- All audit artifacts go to `~/.hermes/superagent-v7/audits/<project>/`
- Hermes skills (`~/.hermes/skills/`) AND memories (`~/.hermes/memories/`) must also be backed up
- `/tmp` is VOLATILE — never rely on it as sole storage
- Rebuild master ZIP after every audit: `zip -r /tmp/SUPERAGENT-v7-hermes.zip ~/.hermes/superagent-v7/ -x "*.git*" "*__pycache__*" "*out/*" "*cache/*"`
