---
name: bounty-account-gates
category: business
description: "Use when a bounty class needs a test account."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [bug-bounty, accounts, kyc, region, platform-gates]
    related_skills: [consensus-fork-audit, triage-validation, report-writing]
---
# Bounty account gates — decide before you spend attempts

## When to Use

A finding class needs an authenticated session (ATO, IDOR/BOLA, business logic, API keys, wallet
flows), and the next step would be to register a test account on the target. Also use it when an
earlier session left a target marked "needs account" without saying what blocked it.

Goal: know in five minutes whether the account path is open, blocked by region/KYC, or impossible
from this host — before burning the attempt budget or writing an honest-zero that hides the reason.

## 1. Read the class and the program's own numbers first

```bash
curl -s -H 'User-Agent: Mozilla/5.0' \
  https://hackenproof.com/programs-api/programs/<slug> | python3 -m json.tool | head -40
```

Decide from `kyc_required`, `poc_required`, `min_reputation_points`, `submission_cost` and the
scope text whether the class can even be paid. A class that the program lists as OOS (or that only
pays for Critical) does not justify creating an account at all.

## 2. Detect the region entity before the first registration attempt

The registration page itself tells you which legal entity your IP is being sold to. Fetch it and
read the embedded page state — not just the visible form:

```bash
curl -s -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36' \
  -D /tmp/reg.h -o /tmp/reg.html -L 'https://<site>/account/register'
grep -iE 'ipRegion|market|kyc|ssn|restricted|unsupported' /tmp/reg.html | head -20
grep -i '<title>' /tmp/reg.html
```

Decision table:

- page title carries a country/regulated entity (e.g. a "... United States" signup) and the state
  contains `ipRegion`/`market` matching that country -> the flow is a KYC entity; **stop here**.
  Identity verification is not something an agent performs and fabricated identity is not an option.
- plain email + password form, no KYC block -> continue with §3.
- the class only exists in a mobile/desktop client and the official APK/installer is not served from
  the site (mirrors 404) -> the surface is unreachable from a VPS; ask the operator for the file
  instead of hunting the download page.

## 3. Prefer paths that need no identity

In order:

1. Platform-provided test credentials (program metadata exposing `credentialsAvailable`, sandbox
   creds, partner test accounts) — zero registration risk.
2. Targets whose self-service signup has no KYC and no phone step.
3. Your own inbox pipeline for the verification code/link (an AgentMail-style reader), remembering
   that the first message usually lands in **spam** — read with the spam folder included, or you will
   conclude "no mail arrived".
4. Only then, a manual registration attempt.

## 4. Spend attempts with a hard cap

Max 5 failed attempts on one target, then pivot — record the count and the exact error, and move on.
A captcha wall is a signal to re-read §2: on regulated platforms the region/KYC gate is usually the
real blocker and the captcha is just what the page shows first.

Credentials for accounts you create live in `creds/<target>.env` mode 0600, never in chat and never
in a report. Retire an account whose password ever appeared in a log instead of reusing it.

## 5. Record it as a blocker, not as a clean zero

Write `findings/BLOCKER-<class>-<date>.md` with the table of what was measured (URL, status, page
title, region keys, APK/mirror status) and the list of classes that therefore remain untested. A
A subsequent session must be able to tell "we tried and were blocked by KYC" from "the surface was
clean", because only one of those deserves a second look.

## 6. When the account path is dead, name the payable surface that is not

A blocker is only useful if it comes with the next move. Before writing it, check what the same
program pays for without a session, and say which one you are switching to:

- **Authenticated-less web classes**: CORS/CSRF chains on cookie-backed endpoints (browser-level
  proof required), cache deception, open redirect, subdomain takeover, security-header/API config.
- **Mobile client, static**: exported activities/services/receivers, `allowBackup`, 
  `usesCleartextTraffic`, deeplink handlers, hardcoded keys, certificate pinning, debuggable builds.
  If the official APK/installer is not served from the site and mirrors 404, ask the operator to
  pull the file from their own device instead of hunting for mirrors.
- **Companion products** on the same program (web3 front-end, browser extension, desktop client)
  that expose a wallet flow rather than an exchange session.
- **Source-code assets** in the program's scope (node/client repos) — auditable with no account at all.

State the switch in one line ("account path blocked by KYC entity; switching to mobile static") so
the operator does not read a blocker as a stop.

## Pitfalls

- Do not equate `403` on a page with "account needed": APIs often answer unauthenticated but the
  front page is bot-walled. Probe a public endpoint before concluding anything about the account.
- Do not start registration just because the program pays for authenticated classes; the region gate
  is cheaper to check than an attempt is to burn.
- A signup endpoint refusing with a validation error is not evidence that signup is blocked — read the
  body. An earlier ledger claimed a platform block from a 69-byte validation response.
- Disable-worthy: never reuse operator credentials or a leaked credential found during recon to reach
  an authenticated surface; that converts a report into an account ban.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
