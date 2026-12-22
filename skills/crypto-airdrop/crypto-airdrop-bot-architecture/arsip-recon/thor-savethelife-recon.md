# THOR / Save The Life (thor.savethelife.io) — recon Aug 2026

Korean airdrop web app (credits/points + referral + season, KYC→SL token swap).
Stack: Next.js (Caddy), wagmi + RainbowKit (EVM wallet, BSC/opBNB). Auth is
**email + password** (NOT wallet/OIDC) → fully scriptable via curl, unlike Rialo.

## API base + endpoints (from JS bundle, base = `https://thor.savethelife.io/api`)
Auth (apiClient.post):
- `POST /auth/signup {email,password}` → `{user, emailSent}` (HTTP 201)
- `POST /auth/verify-email {token}` · `POST /auth/resend-verification {email}`
- `POST /auth/login {email,password}` → `{accessToken, user}` (login works even when
  `emailVerified:false`, grants +100 signup-bonus credits)
- `POST /auth/refresh` (cookie), `/auth/forgot-password`, `/auth/reset-password`, `/auth/logout`
- Password rule (probed): min 8 chars + 1 uppercase + 1 digit.

User/quest endpoints (auth: `Authorization: Bearer <accessToken>`):
- `GET /me`, `GET /me/credits/summary|today|weekly`, `GET /me/attendance/streak`
- `GET /missions` → array of missions (id, title, type, category, rewardCredits, externalUrl)
- `POST /me/attendance` — daily check-in (+500)
- `POST /missions/{id}/click` — CLICK_DELAYED social missions (Telegram/X)
- `POST /missions/{id}/claim {twitterHandle?}` — claim reward
- `POST /missions/{id}/submit-proof {proofUrl, twitterHandle?}` — PROOF_REQUIRED missions
- `POST /referrals/apply {code}` · `GET /referrals/validate?code=X` · `GET /me/referrals/stats`

Mission types: `INSTANT` (attendance), `CLICK_DELAYED` (social follow — click then claim,
auto-able), `PROOF_REQUIRED` (retweet/thread/blog/invite/tag — needs a real URL, NOT
full-auto). 9 missions total ≈ 21,000 credits.

## BLOCKER found (unresolved this session): email verification gate
- **Every** mission + `/me/attendance` returns `403 EMAIL_NOT_VERIFIED` until the email is verified.
- `signup` returned `"emailSent": false`; `resend-verification` returned `{success:true}` but
  **no email ever arrived** at the tmail inbox (polled 150s, three different disposable domains).
- So: account creation + login + referral-apply are scriptable, but the flow is **blocked at
  email verify** — either THOR's mail sender was down, or it silently drops disposable domains.
- NOT validated: whether a real Gmail receives the verification, whether there is a captcha on
  signup (none seen in bundle, `emailSent:false` observed instead). Confirm with a manual browser
  signup + real inbox before building the mass-register bot. Do not assume tmail works here.

## tmail.exty.me (disposable inbox) — API (verified working)
- `GET /api/config` → `{domains:[exty.me, marketcloud.me, putrahosting.com]}`
- `GET /api/captcha` → `{"enabled":false}` (captcha off → scriptable)
- `POST /api/inboxes {username:"", domain:"exty.me", captchaToken:"", captchaAnswer:""}`
  → `{address, token(64-char), id}`. Inbox is **permanent (lifetime)**. Empty username = random.
  Domain MUST be one from `/api/config` or you get `400 "Domain tidak aktif."`.
- `GET /api/public/{urlencoded-address}/messages` → `{inbox, messages:[...]}` (poll for OTP)
- `GET /api/public/{addr}/events` (SSE realtime), `.../messages/{id}`, `.../attachments/{id}`
- Optional private PIN via `X-Inbox-Pin-Session` header; not needed for basic read.
- This is a reusable temp-mail backend for any email-OTP signup bot.
