# SPA / Vue.js Reverse Engineering via JS Bundle Analysis

When `web_extract` fails (no Firecrawl key), headless browser times out (EPIPE, timeout),
or a site is a pure SPA (Vue/React) that renders nothing server-side — **download and analyze
the JS bundle directly**. Proven working on JoinCare Labs (`joincarelabs.com`, Sep 2026).

## Pipeline

```
1. curl HTML → detect framework (Vue.js: <div id="app"> + module script)
2. Find JS bundle URL from <script src="assets/index-HASH.js">
3. curl bundle → save locally (~1-2MB typical)
4. strings/grep/regex extraction in order below
```

## Extraction Checklist (run in order)

### 1. Environment & Config
```bash
grep -oP 'VITE_[A-Z_]+:"[^"]*"' bundle.js          # build-time env vars
```
What to find:
- `VITE_CHECKIN_ADDRESS` / contract addresses
- `VITE_CHECKIN_CHAIN_ID` (56 = BSC, 1 = ETH mainnet, etc.)
- `VITE_ENVIRONMENT` (prod vs test)
- `VITE_REOWN_PROJECT_ID` or similar wallet-connect IDs
- Any RPC URLs, API base URLs

### 2. All URLs & Endpoints
```python
import re
urls = re.findall(r'https?://[^\s"\'<>]+', js)
wss  = re.findall(r'wss?://[^\s"\'<>]+', js)
api_paths = re.findall(r'["\']/(api|v1|v2)/[a-zA-Z0-9/_-]+["\']', js)
```
Filter for: api, cdn, ws, socket, rpc, chain, docs domains.

### 3. Contract Addresses (EVM)
```python
addrs = sorted(set(re.findall(r'0x[a-fA-F0-9]{40}', js)))
```
⚠️ Filter out: event signature hashes (32 bytes starting with common patterns like `0x833589fcd`),
solidity bytecode stubs (`0x608060405...`), well-known token addresses (USDT, USDC, WBNB).
Keep: custom contract addresses unique to the project.

### 4. Invite / Referral Flow
Search keywords: `invite_code`, `referral`, `refCode`, `jc_invite_code`, `refLink`,
`invite_friends`, `refer`.

Key patterns to extract:
- Where invite code is stored (`sessionStorage.getItem("xxx_invite_code")`)
- How it's passed during registration/wallet-connect
- XP reward amounts per referral
- Anti-sybil rules (1 wallet = 1 account)

### 5. Token / Airdrop Economics
Search: `airdrop`, `token`, `$JC`, `tokenomics`, `claim`, `stake`, `veJC`,
`XP`, `points`, `pro-rata`, `reward pool`.

Extract:
- Token name/symbol
- Utility functions (governance, launchpad, payments)
- Airdrop formula (usually: your XP ÷ total network XP × pool)
- Quest/task XP values per action
- Chain(s) deployed on

### 6. i18n Strings (for UI understanding)
Vue apps often embed full translation objects:
```python
# Look for locale blocks like en:{...}, tw:{...}
# These reveal ALL UI text, feature names, quest descriptions
```

### 7. WebSocket / Real-time features
```python
wss_urls = re.findall(r'wss?://[^\s"\'<>]+', js)
# Check for: heartbeat interval, auth message format, event types
```

## Pitfalls

| Issue | Fix |
|-------|-----|
| Bundle is minified (single line) | Use `strings` command or Python `re` with large context windows |
| Regex catches false positives (event sigs as addresses) | Verify each address with `getCode()` against live RPC |
| Headless browser EPIPE on large SPAs | Skip browser entirely — bundle has ALL data |
| `node -c` syntax check fails on bundle | It's not meant to be run as Node.js — analyze as text |
| Playwright installed but wrong Python venv | Use `python3.10 -m playwright install` or whichever pip owns it |

## When to Use This Method

- Site is SPA (Vue/React/Angular) with `<div id="app">` shell
- No API documentation publicly available
- Need contract addresses, tokenomics, referral mechanics FAST
- Headless browser unavailable or timing out
- Operator says "riset ini, kabarin ke gue" about any Web3/DeSci/airdrop URL
