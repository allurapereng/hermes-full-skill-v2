# Nuxaris Swap API — Hidden Endpoint Map + Swap-Bot Audit (Aug 14, 2026)

Reverse-engineered from `app.nuxaris.com` static bundle (`/static/js/main.*.js`, ~1.7MB minified React SPA)
plus live probe with a fresh access token. Auth API = `https://auth.nuxarisapiv1.xyz`,
Bridge API = `https://nuxarisapiv1.xyz/api/bridge`.

## Minified-bundle endpoint discovery technique

The bundle does NOT keep literal full URLs — it splits base + path:

```js
Fk="https://nuxarisapiv1.xyz/api/bridge"
...concat(Fk, "/price/CC")
...concat(rn, "/rewards/quests")
```

So grep in this order:

```bash
# 1. all endpoint path fragments (base var + "/path")
grep -oE 'concat\([A-Za-z_$]{1,2},"/[a-z][^"]*"\)' main.js | sort -u
# 2. resolve base variables
grep -oE '[A-Za-z_$]{1,2}="https://[^"]*"' main.js | sort -u
# 3. literal full paths (some routes ARE literal)
grep -oE '"/api/[^"]*"' main.js | sort -u
# 4. context around an interesting endpoint to learn request/response fields
grep -oE '.{150}/rewards/quests.{150}' main.js | head
```

Auth endpoints were literal (`/api/auth/...`), bridge endpoints were `concat(baseVar, "/path")`.

## Full endpoint map (verified live unless marked)

### Bridge (`https://nuxarisapiv1.xyz/api/bridge`)
| Endpoint | Method | Auth | Notes |
|---|---|---|---|
| `/quote?tokenA=&tokenB=&amount=` | GET | no | quote + fees + limits + `isProvided` |
| `/routes` | GET | no | dynamic per-route limits + steps |
| `/tokens` | GET | no | CC.canton, ETH.ethereum, ETH.base, SOL.solana |
| `/price/CC` | GET | yes | `{symbol,pair,priceUsd,change24h,high24h,low24h,volume24h}` — real CC price; DO NOT hardcode |
| `/wallet/balance` | GET | yes | `{partyId,balanceCC,availableCC,round,amuletContracts}` |
| `/wallet/status` | GET | yes | `{preapproval:{active,provider,isOurProvider,expiresAt,expiringSoon}}` |
| `/wallet/history?limit=` | GET | yes | `{partyId,transactions[],nextCursor,hasMore}` |
| `/wallet/send/prepare` | POST | yes | body `{receiverPartyId,amount,memo}` → `{requestId,hashB64}` |
| `/wallet/send/execute` | POST | yes | body `{requestId,signature}` |
| `/order/canton` | POST | yes | body `{tokenA,tokenB,amount,userPartyId,destinationAddress}` (CC orders) |
| `/order/erc20` | POST | yes | body `{tokenA,tokenB,amount,destinationAddress}` (ERC20 orders, no partyId) |
| `/order/canton/:id/prepare` | POST | yes | → `{requestId,hashB64}` |
| `/order/canton/:id/execute` | POST | yes | body `{requestId,signature}` |
| `/order/:id` | GET | yes | order status |
| `/orders?page=&limit=` | GET | yes | `{orders[],page,limit}` — page starts at 1 |
| `/premium/status` | GET | yes | `{premium,until,daysLeft,priceCc,periodDays}` (50 CC / 30 days) |
| `/premium/subscribe/prepare` | POST | yes | errors `"Not enough CC. Premium costs 50 CC..."` if balance < 50 |
| `/premium/subscribe/execute` | POST | yes | after prepare |
| `/rewards/quests` | GET | yes | `{enabled,premium,questDay,dayEndsAt,quests[],weekPoints,lifetimePoints,weekStartsAt,weekResetsAt}` |
| `/rewards/points` | GET | yes | `{weekPoints,lifetimePoints,weekStartsAt,weekResetsAt,lifetimeCc,last30Cc}` |

NOT found (404): `/api/rewards`, `/api/points`, `/api/leaderboard`, `/api/quests`, `/api/dashboard`,
`/api/user`, `/api/status`, `/rewards/leaderboard`, `/rewards/history`, `/rewards/claim`, `/premium/plans`.

### Auth (`https://auth.nuxarisapiv1.xyz`)
`/api/auth/challenge`, `/api/auth/login`, `/api/auth/login-key`, `/api/auth/refresh`, `/api/auth/register`,
`/api/auth/verify-email`, `/api/auth/resend-verification`, `/api/auth/account-state`, `/api/auth/me`,
`/api/auth/wallet/init`, `/api/auth/wallet/provisioning`, `/api/auth/wallet/topology-submit`,
`/api/auth/wallet/preapproval/prepare`, `/api/auth/wallet/preapproval/execute`.

`/api/auth/account-state` is POST/GET-sensitive — `GET` returned Express `Cannot GET` (method not allowed at that verb).
`/api/auth/me` returns the full user object incl. `canton_party_id`, `canton_status:"done"`, `canton_ready:true`,
`recovery_key_shown`, `preapproval_cid`.

## Swap-bot audit findings (swap-bot.js, 5 bugs)

1. **Direction always 'CC'** — `account.partyId.startsWith('nuxaris') ? 'CC' : 'CC'` always returns `'CC'`;
   reverse routes SOL→CC / ETH→CC are never selected even though both are direct & cheap.
2. **min/max mismatch** — config `maxAmount:1000` but CC→SOL API limit is `maxAmount 304.26 CC` ($29.35).
   Bot will submit orders the API rejects. Fix: read `limits` from each `/quote` response; never hardcode.
3. **No balance check** — `executeSwap` creates an order without reading `/wallet/balance` first.
   With 0 balance, order fails `Not enough CC`. Fix: check `availableCC` before ordering.
4. **Hardcoded CC price** — `totalUsd / 0.0978` in `recordFee`; real price from `/price/CC` was `0.09646`
   (and drifts). Fix: fetch `/price/CC` and use `priceUsd`.
5. **No rewards/quest tracking** — `/rewards/quests` + `/rewards/points` exist but the bot never polls them.
   Reward events in the bot (`swap >$100`, `cross-chain`, `new route`) are local-only; the server has
   its own weekly quest system (`enabled` flag, `weekResetsAt`).

## Best swap mechanics (from live quotes, amount=100, CC≈$0.0965)

| Route | `isProvided` (direct) | fee% | min USD | max USD | Verdict |
|---|---|---|---|---|---|
| CC→SOL | true | 0.1% | 1 | 29.35 | BEST |
| SOL→CC | true | 0.1% | 1 | 22.71 | BEST |
| ETH.base→CC | false | 0.55% | 18.77 | 9,383 | usable, exchange-routed |
| CC→ETH.base | false | **1.52%** | 9.65 | 9,646 | SKIP (fee > 1% gate) |

Rules to encode:
- Prefer `isProvided:true` direct treasury swaps (bridge fee only, no trading/withdraw fees).
- Keep the 1% max-fee gate — it correctly excludes CC→ETH (1.52%) and keeps direct routes.
- Derive min/max USD from `limits.minAmountUsd / maxAmountUsd`, not from config constants.
- Pick direction from actual balance: CC→SOL when `availableCC > 0`; SOL→CC when SOL balance exists.
- Quote `amountOut` for CC→SOL ≈ 0.127 SOL per 100 CC; fee $0.01 (0.1%).
