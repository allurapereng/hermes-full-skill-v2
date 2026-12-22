# Kora (kora.so) — Canton Network Private DEX Recon

Verified Aug 24 2026 via JS-bundle deobfuscation + endpoint probing (no browser needed).

## What it is
- "Private trading infrastructure for onchain markets" — a **private DEX on Canton Network**
  (same ecosystem as Grofty/Nuxaris/Rocky). partyId format `username::1220<hex>` = Canton.
- Assets: **CC (Canton Coin), ETH, USDC, CBTC**.
- Pre-TGE: has a **weekly points + CC rewards** program (airdrop signal), no token yet.

## Frontend / stack
- React + **Vite** SPA (NOT Next.js). Entry `/assets/index-*.js` (~2.4MB), lazy chunks per screen `/assets/<ScreenName>-<hash>.js`.
- Auth: **Privy** (embedded non-custodial wallet, app id `cmm1v6gtk007z0di8t13da9yh`). Login methods: email / OAuth / Farcaster / passkey / SMS. Has `exportWallet` + `EmbeddedWalletKeyExport` screens.
- Feature flags: LaunchDarkly. Analytics: Mixpanel.

## API microservices (prod + staging mirror)
```
auth.api.prod.kora.so     auth (Privy-based; /auth/jwks, /api/v1/*)
node.api.prod.kora.so     Canton node ops (403 w/o auth) — /api/account, /api/v2/balance, /api/ledger/user
rfq.api.prod.kora.so      RFQ quote/swap + PUBLIC LEADERBOARD
spot.api.prod.kora.so     spot (/api/quote, /api/trades, /api/settle-v2)
rewards.api.prod.kora.so  rewards/points (auth-gated)
cdn.kora.so               static
```
Base-URL selector object in bundle: `{mainnet:"https://<svc>.api.prod.kora.so", testnet:"...staging..."}`.

## Endpoint map (from bundle, `name:async(...)=>{const x="/path"}`)
- `GET /public/leaderboard` — **PUBLIC (200, no auth)** — `{entries:[{partyId,rank,transactions,username,volumeTraded}]}`, top 50. Query params supported (`?limit=10`).
- `GET /api/quote`, `GET /api/trades`, `POST /api/settle-v2` — swap flow (403 w/o Privy JWT).
- `GET /api/portfolio/account-value[/current]`, `/api/portfolio/pnl`, `/api/account-value/sync`.
- `POST /api/spot-delegation/prepare|submit`, `/api/transfer/prepare|submit`, `/api/delegation/*` — Canton prepare→sign→submit pattern.
- Rewards (auth-gated, 403): `/internal/dashboard/rewards`, `/internal/dashboard/rewards/rounds` (weekly pool config), `/internal/dashboard/rewards/ratio` (points:CC ratio). Route consts: `REWARDS:"/rewards"`, `LEADERBOARD:"/leaderboard"`.
- `GET /users/me`, `POST /users/me/accept_terms`.

## Rewards mechanism (decoded from RewardsPage chunk + i18n)
Weekly epochs, pool grows each week (observed): W1–W3 30K, W4 40K, **W5 (Aug20–27) 50K** CC + equal Points.
Four pillars (verbatim i18n):
1. **Trade to Earn** — "Organic Trading will be eligible for Kora Points and CC Rewards".
2. **Weekly Payouts** — "Rewards claimable every week, **up to your amount of fees paid**" → CC reward is **capped at total fees paid** (volume alone insufficient; must pay real fees).
3. **Bonus Rewards / Weekly Challenge** — new challenge each week, bonus points "awarded to **select** participants" (`isSelected`, `receivedBonus` — not everyone qualifies).
4. **Built to Scale** — trade more to earn more.
Per-user fields: `koraPoints, ccRewards, bonusPoints, bonusCcReward, totalVolume, allTimeVolume, weeklyBreakdown[], hasCompleted, isEligible, isSelected`. Claim per-week (`weeklyBreakdown.claim`).
Leaderboard ranks by **volumeTraded + transactions** (live: top50 ≈ $14M vol / 1.56M tx).

## Bot-farming blockers (verified)
- Auth = **Privy** (OAuth/embedded-wallet flow), NOT a simple refresh_token → harder to automate pure-curl than THOR-style cookie bots.
- All swap/rewards endpoints 403 without Privy JWT → need 1 manual login to capture token before mapping exact points:CC ratio + swap signing.
- CC reward capped at fees paid → farming is NOT free volume; ROI = fees spent, so model economics before building a volume bot.

## Recon method reused
`curl` the Vite `index-*.js`, grep `https://[^"]*\.kora\.so`, `"/api/..."`, `name:async(...)=>{const x="/path"}` for the endpoint map, and the per-screen chunk (`RewardsPage-*.js`) + inline i18n (`earnOnEveryTrade:{title:"...",description:"..."}`) for mechanics. Probe each service root/`/public/*` unauth to separate 200/403/404 (403 = exists+gated, 404 = wrong path).
