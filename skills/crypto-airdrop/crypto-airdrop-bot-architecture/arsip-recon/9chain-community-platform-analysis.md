# 9Chain Community Platform Analysis (2026-09-10)

## Platform Overview
- **URL**: https://www.9chain.com
- **Referral format**: `/ref/{9-digit-code}` (e.g., 784064193)
- **Stack**: Next.js 15 (App Router), Turbopack, React 19, TanStack Query v5
- **Status**: Pilot phase — features may change

## Referral Mechanics (Primary Farming Vector)
| Tier | Label | Rate | Source |
|------|-------|------|--------|
| F1 (Direct) | Tier 1 | 20% | All LOVE9 Point income of direct invitees |
| F2 (Indirect) | Tier 2 | 10% | All LOVE9 Point income of F1's invitees (recursive) |

**Key rules**:
- "All income" includes rewards F1/F2 earn from their own teams → multi-level flow
- **Prerequisite**: Must have started own simulated node before referral rewards flow
- Referral code = 9-digit numeric
- Rates displayed on `/referral` page (always current)

**Prohibited (insta-ban)**:
- Buying/selling/trading referral codes
- Spam (email, auto-comments, etc.)
- Self-referral via alt accounts
- Inviting underage users (<18)

## Platform Areas (9 total)
| Area | Status | Farming Relevance |
|------|--------|-------------------|
| Dashboard | Open | Overview only |
| **Simulated Node** | **Open** | **MAIN** — daily check-in, earn LOVE9 Point, upgrade node |
| Referral & Team | Open | Referral code, team view, multi-tier rewards |
| Shared Prayer | Open | 9 rooms, text only (voice disabled), auto-delete 48h |
| Governance/Voting | Open | 1 account = 1 vote, proposals public |
| Ideas | Open | Min node level required, approved → hash to 9Chain A1 testnet (NFT) |
| Testnet | Open | Live data from 9Chain (3rd party), explorer/RPC links out |
| Leaderboard | Open | Rank by LOVE9 Point, login required |
| Airdrop/Wallet/KYC/Tasks/Dapp | **Closed** | Future — will update ToS/Privacy first |

## LOVE9 Point Economics
- **Type**: Internal utility point only
- **NOT**: token, crypto, security, cash-convertible, transferable, tradable
- **No exchange** (internal or external)
- **Lifetime total**: Only increases, never decreases on spend
- **Future "hindsight recognition"**: Discretionary, NO guarantee, NO obligation

## Geo-Restrictions (HARD BLOCK at participation)
Blocked regions (IP + declared country checked):
- EEA (27 EU + territories: Åland, French Guiana, Guadeloupe, Martinique, Réunion, Mayotte, Iceland, Liechtenstein, Norway)
- UK (Gibraltar, Jersey, Guernsey, Isle of Man)
- Switzerland
- US (Puerto Rico, Guam, USVI, American Samoa, CNMI, Minor Outlying Islands)

**VPN/Proxy/Tor = VIOLATION** → disqualification, program ban, account ban
**False country declaration** = violation

## Anti-Fraud / Anti-Bot
- Device fingerprint: SHA-256(IP + device ID) — **raw IP NOT stored** for this purpose
- Manual review preferred over auto-ban for suspicious cases
- Auto-tapper / bot / Sybil (multi-account) → weight reduction or disqualification
- All points computed server-side; client figures not trusted

## Auth & Security
- Email + password (bcrypt hash)
- Optional 2FA/TOTP
- Session: refresh token = httpOnly cookie, access token = memory only
- Password reset: email link (1h) via Amazon SES (ap-south-1 Mumbai)
- Email verification required on signup (24h link)

## Data & Privacy
- Primary server: Singapore
- Data exits server via 4 paths only:
  1. Amazon SES (Mumbai) — system emails
  2. Cloudflare — CDN/proxy, infra logs may contain IP
  3. Google STUN — ONLY if voice prayer enabled (currently disabled)
  4. Google Analytics (G-2257FH3SSE) — every page, IP + path + browser → US processing
     - **Opt-out available**: cookie banner + localStorage `do_ga=tu-choi`
- **NOT collected**: ID docs, bank accounts, phone, GPS, biometric, file uploads

## Technical Architecture for Bot Dev
**API Endpoints** (from JS bundle analysis):
- `/api/auth/*` — login, register, verify-email, forgot-password, 2FA
- `/api/virtual-node/*` — node state, upgrade, check-in, snapshots
- `/api/referral/*` — code, team, rewards
- `/api/governance/*` — proposals, votes
- `/api/ideas/*` — submit, review, blockchain hash
- `/api/prayer/*` — rooms, messages (ephemeral)
- `/api/testnet/*` — proxy to 9Chain RPC/explorer
- `/api/leaderboard/*` — rankings

**State Management**: TanStack Query v5
- `networkMode: "always"` (always fetch server)
- `retry: 1` default
- `refetchOnWindowFocus: false`

**No WebSocket** in current build (prayer voice uses WebRTC P2P if re-enabled)

**Rate Limit**: Not explicit client-side; server-side anti-fraud active

## Research Method Used
1. **curl homepage** → extract Next.js build ID, meta tags, OG data
2. **curl referral URL** → confirms same page with `params: {code: "784064193"}` in server props
3. **curl guessed API paths** (`/api/referral/*`, `/api/auth/*`, `/api/user`) → all 404 (Next.js `_not-found` page)
4. **Download JS chunks** (`/_next/static/chunks/*.js`) → search for:
   - API endpoint patterns (`/api/...`)
   - Business logic strings (referral rates, geo-block lists, terms content)
   - TanStack Query config
   - Feature flags
5. **Found goldmine in chunk `3po0h2ckj2khb.js`** — contains full ToS + Privacy Policy in VI/EN with all business rules, referral rates, geo-blocks, data flows
6. **Chunk `0papm6v8uq0m-.js`** — TanStack Query setup, i18n catalog with all UI strings

## Verdict for Automation
| Factor | Assessment |
|--------|------------|
| Referral reward | Excellent (20%/10% multi-level, auto) |
| Node simulation | Good (free, browser-based daily) |
| Anti-bot | **Very Strong** (device fingerprint hash, VPN detection, geo-block) |
| Geo-block | **High Risk** — VPS IPs (Singapore/US/EEA) = instant ban |
| Point value | **Zero monetary** — internal only, future airdrop speculative |
| Automation difficulty | **HARD** — requires real browser session, cookies, residential IP |

**Recommendation**: Manual/low-scale only with genuine Indonesian residential IP. Not suitable for VPS farm automation.