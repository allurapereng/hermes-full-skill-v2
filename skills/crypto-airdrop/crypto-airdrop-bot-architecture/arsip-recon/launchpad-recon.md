# Launchpad / Pre-Launch Platform Reconnaissance

When a token launchpad (e.g., pools.trade, a new DEX, or an IDO platform) is still in "coming soon" mode but the operator wants to find pre-deployed contract addresses, token configs, or API endpoints that the dev team may have already prepared.

## Methodology (validated against pools.trade Aug 2026)

### 1. HTML + JS Bundle Analysis
Fetch the homepage, extract all `<script src>` and `modulepreload` references, download every JS file, then search the concatenated source for:

- Contract addresses: `0x[a-fA-F0-9]{40}`
- Environment variables: `VITE_[A-Z_]+`, `process.env.[A-Z_]+`, `import.meta.env.[A-Z_]+`
- API/backend URLs: any `https://` string containing `api`, `backend`, `gateway`, `rpc`, `chain`, `pool`
- Keywords: `launchpad`, `factory`, `deploy`, `token`, `router`

**Example leaks found on pools.trade:**
```
VITE_ENTRY_GATEWAY_URL = https://entry-gateway.backend-prod.api.uniswap.org
VITE_WEBSOCKET_URL     = wss://entry-gateway.backend-prod.api.uniswap.org/ws
VITE_TEASER_MODE       = true
VITE_WALLETCONNECT_PROJECT_ID = 9b352e684c8ca55a65c568acb6dac860
VITE_DATADOG_CLIENT_TOKEN = pub2a38ebc7a61c723a40371c8cef2b137b
```

No CA was found — the frontend was in `TEASER_MODE=true` and launchpad routes were not loaded.

### 2. DNS / Subdomain Enumeration
Check for staging/dev/beta subdomains:
```bash
for s in app api staging dev beta launchpad test preview; do
  host="$s.<domain>"; ans=$(getent hosts "$host" | head -1)
  [ -n "$ans" ] && echo "$host -> $ans"
done
```
Found `staging.pools.trade` (18.227.214.86) and `dev.pools.trade` (3.12.223.131) — both AWS us-east-2 ELB. Both were unreachable on all ports (443/80/3000/8080) — likely IP-restricted or internal-only.

### 3. Backend API Probing
Scan the discovered gateway URL for accessible endpoints:
```bash
for path in /health /status /version /api /api/v1 /api/v2 /graphql /ws /api/tokens /api/pools /api/launchpad; do
  code=$(curl -sL -o /dev/null -w "%{http_code}" "https://<gateway>${path}" --connect-timeout 5)
  [ "$code" != "404" ] && echo "$path: $code"
done
```
Found `/health` → 200, `/ws` → 401 (auth-gated). All data endpoints returned 404.

### 4. Auxiliary Files
- `robots.txt` — may reveal hidden paths or indexing strategy
- `sitemap.xml` — may list actual URLs (pools.trade returned the teaser HTML, not a URL list)
- `manifest.webmanifest` — app name, description, icons
- `/.well-known/security.txt` — contact info
- Source maps (`*.js.map`) — may contain un-minified source (pools.trade returned 15KB error pages, not real maps)

### 5. Standard Files to Check
```bash
for f in robots.txt sitemap.xml manifest.webmanifest .well-known/security.txt __manifest; do
  code=$(curl -sL -o /tmp/pools-$f -w '%{http_code}' "https://<domain>/$f" --connect-timeout 10)
  echo "$code /$f $(wc -c </tmp/pools-$f) bytes"
done
```

## Outcome Assessment

If no CA is found across all vectors, the dev team has properly separated pre-launch config from public-facing assets. The only reliable signal for the official CA remains the project's official X account announcement.

**However**, if the launchpad contract itself is already deployed on-chain (as was the case with LiquidityLauncher at `0x00004c4ccc709ef590f7c81102c0689f0263d4e9`), the launchpad may already be live and launching tokens before the frontend updates. The frontend `VITE_TEASER_MODE` flag can be stale — the contract is the source of truth, not the teaser page.

## On-Chain Launchpad Contract Analysis

When a launchpad contract address is known (from a friend's tip, DNS enumeration, or on-chain detective work), bypass the frontend completely and analyze the contract directly:

### 1. Verify Contract Identity
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/addresses/<contract>" | python3 -c "
import json,sys; d=json.load(sys.stdin)
print({k:d.get(k) for k in ['name','is_contract','is_verified','compiler_version','creator_address_hash','creation_tx_hash']})
"
```
Key fields: `is_contract: true`, `is_verified: true`, `name` (e.g., "LiquidityLauncher"), `creator_address_hash` (e.g., CREATE2 deterministic 0x4e59b44847b379578588920cA78FbF26c0B4956C).

### 2. Extract Launched Token Addresses from Event Logs
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/addresses/<contract>/logs" -o /tmp/logs.json
```
Parse the logs:
- **Event signature** `0x67226bacccef969dab310a9e55dc1cf821363658e433fd330344f5cc00c79ac8` = `Launched` event
- `topic[1]` = creator address (right-padded to 32 bytes, extract last 40 hex chars)
- `topic[2]` = pool/router address (right-padded to 32 bytes)
- `data` = amount/supply (ABI-encoded uint256)
- Companion event `0x2e2b3f61b70d2d131b2a807371103cc98d51adcaa5e9a8f9c32658ad8426e74e` = `Deployed` event (same creator in topic[1])

### 3. Get Token Details
For each token address extracted from logs:
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/tokens/<token_addr>"
```
Returns: `name`, `symbol`, `total_supply`, `decimals`, `holders`, `is_verified`.

### 4. Check Transaction Methods
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/addresses/<contract>/transactions"
```
Methods seen on LiquidityLauncher: `createToken`, `multicall`, `distributeToken`.

### 5. Extract Source Code & ABI
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/smart-contracts/<contract>"
```
Key fields: `abi` (13 entries for LiquidityLauncher), `source_code` (full Solidity), `additional_sources` (23 files), `compiler_settings.remappings` (reveals all imported libraries: @uniswap/v4-core, @uniswap/v4-periphery, @uniswap/uerc20-factory, etc.)

### 6. Monitor Contract Activity (Live)
When the launchpad is actively launching tokens (e.g., 25 tokens in ~10 minutes), set up a PM2 monitor:
```bash
#!/bin/bash
while true; do
  curl -sL "https://<chain>.blockscout.com/api/v2/addresses/<contract>/logs" -o /tmp/launchpad_logs.json
  # Extract NEW token addresses not seen before
  sleep 10
done
```
Each new token is a potential snipe target — the first few seconds after launch are critical.

## Real Example: Uniswap Pools LiquidityLauncher (Aug 2026)

- **Contract**: `0x00004c4ccc709ef590f7c81102c0689f0263d4e9` (Robinhood Chain 4663)
- **Name**: LiquidityLauncher
- **Compiler**: Solidity 0.8.26 (Cancun EVM, optimization enabled, 200 runs)
- **Creator**: `0x4e59b44847b379578588920cA78FbF26c0B4956C` (CREATE2 deterministic deployer — same as Uniswap V4 PoolManager on many chains)
- **Launched**: 25+ tokens in a single session (Aug 5 2026, 16:38-16:50 UTC)
- **Token names**: AFAO, Unicorn Pig, POOLFROG, RektArmy, Hook Family, OnlyMarms, Uniswap Card, UNIJAGER, etc.
- **All tokens**: supply = 10,000,000,000 (10 billion), 18 decimals, ERC-20
- **Pool addresses** (topic[2]): `0x60d73b21cdf2ea846ab3d58699bbbb8f29d72491` (most common), `0xab280e7fa38a44188f9378527f9ef4391893ff6d`, `0x05d552391067389ee44fec3924157ed33f976000`, etc.
- **Frontend**: pools.trade teaser.js changed from "Coming soon" to "DEPLOYING" with countdown `2026-08-05T12:00:00-04:00` — but the contract was already live and launching tokens BEFORE the frontend updated

## Fake Token Identification (companion check)

When a token is announced but not yet launched, scammers deploy fake tokens with the same name/symbol. Check Blockscout + Dexscreener:

```bash
# Blockscout search
curl -sL "https://robinhoodchain.blockscout.com/api/v2/search?q=<token_name>"

# Dexscreener search
curl -sL "https://api.dexscreener.com/latest/dex/search?q=<token_name>"
```

**Red flags for fake tokens (observed with CLOCKIN, Aug 2026):**
- 20+ tokens with identical name/symbol deployed within 1-2 days
- All have identical total supply (e.g., 1,000,000,000)
- None have verified source code on Blockscout
- Many deployed on secondary DEXes (e.g., Flapsh) rather than the primary DEX (Uniswap)
- No on-chain link to the official website or X account
- The official X account explicitly warns: "Official CA will be posted from this account at launch. Anything before that is fake."

**Never buy a token matching the project name before the official CA is posted.**

## Token Authenticity Validation via Creation TX Tracing

When evaluating whether a specific token CA is the "official" token of a project (e.g., is `0x385b...71d5` the real POOLS token from pools.trade?), trace the full deployment chain on-chain. Being deployed via official infrastructure is necessary but NOT sufficient proof of endorsement.

### Methodology (validated against pools.trade POOLS token, Aug 2026)

#### Step 1: Get the token's creation transaction
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/addresses/<token_addr>"
```
Extract `creation_transaction_hash` and `creator_address_hash`.

**Key insight**: The `creator_address_hash` will typically show the **factory contract** (e.g., `UERC20Factory`), NOT the actual user who initiated the launch. You must trace the creation TX to find the real caller.

#### Step 2: Fetch the creation transaction
```bash
curl -sL "https://<chain>.blockscout.com/api/v2/transactions/<creation_tx_hash>"
```
Check:
- `from.hash` = the actual user/EOA who called the launcher
- `to.hash` = the contract that received the call (should be the LiquidityLauncher)
- `method` = should be `multicall` (the launcher batches createToken + distributeToken)

#### Step 3: Verify the deployment chain
The complete chain for Uniswap Pools tokens:
```
User EOA → multicall() → LiquidityLauncher → createToken() → UERC20Factory → deploy UERC20 token
```

Verify each link:
1. `tx.to` = LiquidityLauncher address (e.g., `0x00004c4ccc709Ef590F7C81102C0689F0263D4e9`)
2. `tx.method` = `multicall`
3. Token's `creator_address_hash` = UERC20Factory (e.g., `0x000000e200088D55C39a11F609E5F667729ad49b`)
4. UERC20Factory's `creator_address_hash` = same CREATE2 deployer as LiquidityLauncher

#### Step 4: Cross-reference with Dexscreener metadata
```bash
curl -sL "https://api.dexscreener.com/latest/dex/tokens/<token_addr>"
```
Check the `info.socials` array — if the linked X account is NOT the project's official account (e.g., `@tradepools` instead of an official Uniswap/pools.trade account), this is a red flag.

### The Permissionless Launcher Trap (CRITICAL PITFALL)

**Being deployed via official Uniswap infrastructure does NOT mean the token is officially endorsed by the project.**

The `LiquidityLauncher.createToken()` function has **NO allowlist or admin-only check** — it is `external` and callable by anyone:

```solidity
function createToken(
    address factory,
    string calldata name,
    string calldata symbol,
    uint8 decimals,
    uint128 initialSupply,
    address recipient,
    bytes calldata tokenData
) external override returns (address tokenAddress)
```

Anyone can:
1. Call `multicall()` on the LiquidityLauncher
2. Create a token named "pools.trade" with symbol "POOLS"
3. Distribute it via a strategy
4. Create a Uniswap pool

The token will appear "legitimate" because:
- ✅ Created via verified LiquidityLauncher
- ✅ Created via verified UERC20Factory
- ✅ Contract source verified on Blockscout
- ✅ Pool on Uniswap (official DEX)
- ✅ Has liquidity and market cap

But NONE of these prove official endorsement. The only definitive proofs are:
1. CA appears in the project's frontend/backend config after launch
2. CA announced by the project's verified official X account
3. The deployer EOA (`from.hash` in creation TX) is a known team wallet
4. Token metadata links to the official website with verifiable proof

### Real Example: pools.trade POOLS Token (Aug 2026)

| Check | Result |
|-------|--------|
| CA | `0x385b36Ff682Ab4C76E7c37A66b96aABC466471d5` |
| Created via LiquidityLauncher | ✅ Yes (multicall → createToken → UERC20Factory) |
| Contract verified | ✅ Yes (UERC20) |
| Pool on Uniswap | ✅ Yes |
| Liquidity | ~$120K |
| Market cap | ~$613K |
| Dexscreener social | `@tradepools` (NOT official Uniswap account) |
| Logo on Dexscreener | None |
| CA in pools.trade bundle | ❌ No |
| Announced by official account | ❌ No |
| Deployer = known team wallet | ❌ Unknown (`0xbE4EbA417999C7269c6D631eaEf82Ad3f2bCdd9e`) |

**Verdict**: Strongest on-chain candidate, but NOT confirmed as the official POOLS token. Created via official infrastructure by an unknown wallet. Treat as unverified until official announcement.
