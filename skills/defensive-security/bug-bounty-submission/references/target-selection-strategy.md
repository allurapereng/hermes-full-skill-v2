# Target Selection Strategy

## Target Selection Strategy

### Source Accessibility Pre-Check (do BEFORE auditing)
Before investing hours in an audit, verify you can actually READ the source code:
```
1. Check GitHub org for public repos with .sol files
2. Check if contracts are verified on block explorer (Blockscout/Etherscan)
3. Check Sourcify for verified sources
4. MULTICHAIN TRICK: if primary chain explorer is down, try Ethereum Blockscout
   (many multichain protocols deploy same address on ETH + L2s)
5. Web Archive for docs behind Cloudflare/Vercel checkpoints
6. If ALL fail → you're limited to peripheral contracts (token, escrow)
   and bytecode analysis. Core logic bugs will be invisible.
```

**Multichain source retrieval (confirmed working, Jul 2026):**
```bash
# If Sonic/Base/BSC Blockscout is down but contracts also deployed on Ethereum:
curl -s "https://eth.blockscout.com/api/v2/smart-contracts/$IMPL_ADDR"
# Returns: name, source_code, additional_sources (all imported files)
# Works for: PutManager, ftPUT, CircuitBreaker, Oracle, Wrapper, Strategy, YieldClaimer
# All 7 core contracts retrieved via eth.blockscout.com when sonic.blockscout.com returned 404

# Web Archive for docs behind Cloudflare/Vercel:
curl -sL "https://web.archive.org/web/2026/https://docs.protocol.com/contract-addresses/"
# Parse with: re.findall(r'0x[a-fA-F0-9]{40}', html) + surrounding text for names
```

**Confirmed case (Flying Tulip, Sherlock #248, $1M max):** Core contracts had NO public source on GitHub (only FT token + Escrow). Sonic Blockscout API returned 404. Sourcify V1 in brownout until 2027. Etherscan V2 needs API key. **BUT:** all contracts also deployed on Ethereum → `eth.blockscout.com` returned full verified source for all 7 core contracts (PutManager 24K chars, Wrapper 28K, CircuitBreaker 20K, ftPUT 12K, Oracle 3.5K, Strategy 7K, YieldClaimer 8.5K). Total: ~2,900 lines audited. **Time budget: spend max 15 minutes on source retrieval, then decide: audit what's available or pivot.**

### Target Quality Matrix
```
Best targets (high payout, low duplicate risk):
  ✅ Protocol deployed < 3 months
  ✅ Recently upgraded (V1→V2 migration)
  ✅ No public audit report yet
  ✅ Bounty minimum $10k+
  ✅ Complex cross-contract interactions
  ✅ Contest repo: archived=false, open_issues=0
  ✅ Source code FULLY accessible (GitHub or verified on explorer)

Worst targets (low payout, high duplicate risk):
  ❌ Protocol live 3+ years
  ❌ Multiple public audits completed
  ❌ Bug is a well-known pattern (ERC4626 inflation, basic reentrancy)
  ❌ 50+ submissions already on the program
  ❌ No recent code changes
  ❌ Contest repo: archived=true (CLOSED — don't waste time)
  ❌ Findings require compromising a "trusted" role (per contest README)
  ❌ Core contracts closed-source / not verified on any explorer
```

