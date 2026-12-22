# pools.trade Launchpad Reconnaissance (Aug 2026)

Investigation of pools.trade (Uniswap Pools launchpad) on Robinhood Chain before/during launch.

## Context

User reported friend's tip about LiquidityLauncher contract on Robinhood Chain. Goal: identify official POOLS token CA before public announcement.

## Key Findings

### 1. Frontend/Backend State Divergence

**Frontend** (`https://pools.trade/`):
- `VITE_TEASER_MODE=true` in JS bundle (initial state)
- Changed to `VITE_TEASER_MODE="DEPLOYING"` with countdown timestamp `2026-08-05T12:00:00-04:00`
- User said "diwebnya udah deployed cek deh" — agent initially insisted teaser mode was still active
- **Lesson**: When user says state changed, RE-CHECK IMMEDIATELY. Frontend env vars can be stale; on-chain transactions are source of truth.

**Backend** (on-chain):
- LiquidityLauncher (`0x00004c4ccc709ef590f7c81102c0689f0263d4e9`) already live with 25+ tokens launched
- Contract verified, security@uniswap.org in source
- Transactions dated 2026-08-05 16:38-16:50 UTC (hours before frontend flip)

### 2. Token Authenticity Problem (Permissionless Launcher)

LiquidityLauncher.createToken() has **no allowlist or admin gate** — anyone can call it.

Found 7+ tokens named "POOLS" / "pools.trade" on Robinhood Chain:
- `0x385b36Ff682Ab4C76E7c37A66b96aABC466471d5` — largest ($613K mcap, $120K liq)
- `0x29343FD740d461E8A4DAE141a58128E483c95581` — $30K liq
- 5 more with $6K-$15K liq each

All created via official pipeline:
```
User EOA → LiquidityLauncher.multicall() → UERC20Factory.createToken() → UERC20 token
```

**Contract verification alone proves NOTHING about authenticity.** Verified contract + Uniswap factory + live pool only prove technical provenance, NOT project endorsement.

### 3. Validation Dimensions

To identify the real token, check:

| Dimension | Method | Limitation |
|-----------|--------|-----------|
| Frontend appearance | Does CA appear in pools.trade dashboard after launch? | Frontend may be behind on-chain state |
| Backend API | Does `entry-gateway.backend-prod.api.uniswap.org` return this token? | API gated (401 on /ws, 404 on most endpoints) |
| Social announcement | Official X account / Uniswap blog post | Best proof, but lags launch |
| Contract event trace | Decode LiquidityLauncher logs → extract `tokenAddress` from `TokenCreated` events | Proves it came through launcher, not which is official |
| Deployer identity | Extract `from.hash` from token creation TX | EOA address doesn't prove identity without external link |
| Logo/metadata | Dexscreener `logoURI`, token name/symbol | Trivially spoofed |

**Recommended validation chain:**
1. Monitor LiquidityLauncher event logs for new `TokenCreated` events
2. Cross-check with frontend token list (when it goes live)
3. Wait for official social announcement OR
4. Verify deployer EOA appears in known team wallets OR
5. Check if token has official logo + website link on Dexscreener (weak signal alone)

### 4. Reconnaissance Methodology

**Pre-launch (frontend still teaser):**

1. **Extract JS bundle env vars**
   ```bash
   curl -sL https://pools.trade/ | grep -oP '/assets/[^"]+\.js' | sort -u
   # Download each JS file
   # grep for VITE_, API endpoints, contract addresses
   ```

2. **Probe backend API**
   ```bash
   curl https://entry-gateway.backend-prod.api.uniswap.org/health  # 200
   curl https://entry-gateway.backend-prod.api.uniswap.org/ws      # 401
   # Most endpoints are auth-gated; health check is the only public one
   ```

3. **DNS enumeration**
   ```bash
   for sub in app api staging dev beta launchpad admin; do
     host "$sub.pools.trade"
   done
   # Found: staging.pools.trade, dev.pools.trade (both IP-restricted)
   ```

4. **Check sitemap/robots/manifest**
   ```bash
   curl https://pools.trade/robots.txt
   curl https://pools.trade/sitemap.xml
   curl https://pools.trade/manifest.webmanifest
   # sitemap.xml returned HTML (not URL list) — no hidden routes leaked
   ```

5. **Scan for .map files** (source maps)
   ```bash
   curl https://pools.trade/assets/teaser-CiJxn4TX.js.map
   # 15KB identical across all bundles — likely error page, not real source
   ```

**Post-launch (contract live but frontend not updated):**

6. **Contract verification**
   ```bash
   curl https://robinhoodchain.blockscout.com/api/v2/smart-contracts/0x00004c4ccc709ef590f7c81102c0689f0263d4e9
   # Check: is_verified=true, name="LiquidityLauncher", source includes security@uniswap.org
   ```

7. **Extract launched tokens from event logs**
   ```bash
   curl https://robinhoodchain.blockscout.com/api/v2/addresses/0x00004c4ccc709ef590f7c81102c0689f0263d4e9/logs
   # Filter topics[0] = 0x67226bacccef969dab310a9e55dc1cf821363658e433fd330344f5cc00c79ac8 (TokenCreated event)
   # Extract token addresses from topics[1]: 0x<64 hex chars> → last 40 chars = address
   ```

8. **Cross-check candidate tokens**
   For each token CA found via search (Blockscout/Dexscreener "POOLS"):
   ```bash
   # 1. Get token info
   curl https://robinhoodchain.blockscout.com/api/v2/tokens/<CA>
   
   # 2. Get creation transaction
   curl https://robinhoodchain.blockscout.com/api/v2/addresses/<CA>
   # Extract creation_transaction_hash
   
   # 3. Decode creation TX
   curl https://robinhoodchain.blockscout.com/api/v2/transactions/<tx_hash>
   # Check: to.hash = LiquidityLauncher? method = multicall?
   # Extract from.hash = actual deployer EOA
   
   # 4. Check if it's in the TokenCreated event list from step 7
   ```

### 5. Pitfalls & Corrections

**Pitfall**: Agent insisted frontend was "still teaser" after user said "diwebnya udah deployed cek deh"

**Correction**: When user says state changed:
1. Re-fetch homepage HTML immediately
2. Extract and download ALL JS bundles (hashes change: `teaser-CiJxn4TX.js` → `teaser-zKa003XU.js`)
3. Diff string literals between old and new bundles
4. Check on-chain transaction timestamps vs frontend deploy time
5. Prioritize user observation over cached data

**Pitfall**: Claiming a token is "validated" based on verified contract + Uniswap factory alone

**Correction**: Permissionless launchers create ambiguity. Verified infrastructure proves technical correctness, NOT authenticity. Wait for:
- Official frontend listing OR
- Official social announcement OR  
- Deployer EOA linkage to known team

**Pitfall**: Reporting "no token found" when POOLS tokens exist, just no official one yet

**Correction**: Distinguish:
- "No tokens named POOLS exist" (factually wrong)
- "Multiple POOLS tokens exist via official launcher, but none proven authentic yet" (accurate)
- "Token X was launched through official infrastructure; authenticity unconfirmed" (best framing)

### 6. Verified Infrastructure (Robinhood Chain, Aug 2026)

**LiquidityLauncher**: `0x00004c4ccc709ef590f7c81102c0689f0263d4e9`
- Verified ✅, Solidity 0.8.26, security@uniswap.org
- Constructor arg: Permit2 at `0x000000000022D473030F116dDEE9F6B43aC78BA3`
- Methods: `multicall()`, `createToken()`, `depositToken()`, `distributeToken()`
- Source imports: `@uniswap/uerc20-factory`, `@uniswap/v4-core`, `@uniswap/v4-periphery`

**UERC20Factory**: `0x000000e200088D55C39a11F609E5F667729ad49b`
- Verified ✅, creates UERC20 token contracts
- Creator: `0x4e59b44847b379578588920cA78FbF26c0B4956C` (Arachnid CREATE2 deployer)

**Top POOLS candidate** (by mcap/liq): `0x385b36Ff682Ab4C76E7c37A66b96aABC466471d5`
- Creation TX: `0xfbe305aa19b8c92d7a2c3577d71f102f8355ba9066d1b77f327ba46844bbe3b7`
- Flow: `0xbE4E...dd9e` (EOA) → LiquidityLauncher.multicall → UERC20Factory → token
- Launch date: 2026-07-30 16:41:56 UTC (6 days before frontend changed from teaser)
- Social: Dexscreener lists `@tradepools` (not verified as official Uniswap account)
- Logo: None on Dexscreener
- As of Aug 6 2026: **authenticity unconfirmed** — meets technical criteria, lacks official endorsement

### 7. Monitoring Strategy

For future launchpad recon:

**Before launch:**
- Monitor JS bundle changes (hash rotation indicates new deploy)
- Diff env vars and string literals between versions
- Check for countdown timestamps or mode flag changes

**During launch:**
- Poll LiquidityLauncher logs every 30-60s for new TokenCreated events
- Cross-check frontend token list endpoint (when accessible)
- Monitor official X accounts for CA announcement
- First token through launcher ≠ official token (permissionless)

**After launch:**
- Verify top mcap token matches official announcement
- Check deployer EOA history (prior Uniswap deployments = signal)
- Confirm logo, website, social links match official branding

## Tools Used

- `curl` + `grep`/`sed` for HTML/JS scraping
- Blockscout API for contract verification, TX decoding, event logs
- Dexscreener API for pair discovery, liquidity data
- Python `json.loads()` for API response parsing
- `host`/`dig` for DNS enumeration

## Related

- Main skill: `crypto-airdrop-bot-architecture`
- Robinhood Chain router addresses in main skill's "Verified Router Addresses" table
- X/Twitter scraping: `references/x-twitter-free-scraping.md`
