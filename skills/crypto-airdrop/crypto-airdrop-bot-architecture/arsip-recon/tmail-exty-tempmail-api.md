# tmail.exty.me — disposable/lifetime temp-mail API (for auto email verification)

Operator-supplied temp-mail service for bot registration email verification. Verified Aug 2026. App JS at `/app-4.5.1.js`, branded "ExpenMail" ("TMAIL LIFETIME, UNTUK GARAPAN ANDA").

## API (base = https://tmail.exty.me)
- `GET /api/config` → `{version, appName, domains:[exty.me, marketcloud.me, putrahosting.com], defaultDomain}`
- `GET /api/captcha` → `{enabled:false}` — CAPTCHA IS OFF, fully scriptable. (If enabled, response has `question` + `token`, submit `captchaToken`+`captchaAnswer` on inbox create.)
- `POST /api/inboxes {username, domain, captchaToken:"", captchaAnswer:""}` → `{address, token (64-hex), id}`. `username:""` = random. Inbox is PERMANENT (lifetime), does not expire. Must use a domain from `/api/config` (else `"Domain tidak aktif."` 400).
- `GET /api/public/{urlencoded-address}/messages` → `{inbox, messages:[...]}`. Optional header `X-Inbox-Pin-Session` if inbox is pin-locked.
- `GET /api/public/{addr}/messages/{id}` (single), `/attachments/{id}`, `/events` (SSE realtime), `/access`, `/unlock`, `/delete`.

## Usage in a registration bot
1. Create inbox → get address + token.
2. Register target site with that address.
3. Poll `/api/public/{addr}/messages` (urlencode the address) until the verification email lands, parse the token/link out of the body, submit to the target's verify endpoint.

## Alternate provider: mail.tm (curl-friendly, Bearer-auth)
When one temp-mail provider is dropped by the target, mail.tm is a second no-browser option:
- `GET https://api.mail.tm/domains` → active domains (e.g. `emalupe.com`)
- `POST /accounts {address, password}` → creates the inbox account
- `POST /token {address, password}` → `{token}` (JWT)
- `GET /messages` with `Authorization: Bearer <token>` → `hydra:member[]` (each has `from.address`, `subject`, `id`); `GET /messages/{id}` for body
Different infra from tmail.exty.me, so worth trying if you suspect a single-domain block — BUT see the pitfall below: a real MX-level disposable blocklist rejects mail.tm too.

## Pitfall
- The 64-hex inbox `token` gets TRUNCATED when echoed through shell inline (same class as other token-redaction lessons) — write to file / handle in-process, don't pipe through echo.
- Target site may silently DROP mail to disposable domains. **THOR/savethelife.io drops BOTH tmail.exty.me AND mail.tm** (verified Aug 25 2026): signup `emailSent:false`, `resend-verification` returns `{success:true}` HTTP 200 (server CLAIMS it sent) but the email NEVER lands in either inbox after 90s polling. This is an **MX-level disposable blocklist**, not a single-domain quirk — so "try another temp-mail provider" is a WASTED loop against such targets. Confirm delivery with ONE provider first; if it drops, do NOT cycle through more disposable providers — switch auth entirely: **Google OAuth** (THOR: OAuth → `emailVerified:true`, no email needed) or a **real domain + catch-all** (Cloudflare Email Routing → `anything@yourdomain` into one inbox; a real domain is not on the disposable blocklist). Note `resend-verification` is rate-limited (~1/min, Korean msg `1분 후 다시 시도해주세요` = 429).
