# Turnstile-gated flows with a REAL mailbox (Gmail) — operator-relayed OTP, 2-stage

The existing Turnstile references (`turnstile-camoufox-solve.md`,
`turnstile-camoufox-inbrowser-register.md`) assume a **temp-mail** inbox whose OTP you can poll
over HTTP, so one process can run the whole flow. When the operator wants real Gmail accounts
instead, that assumption breaks: **there is no inbox API, the human reads the code.**

That forces the flow into two separate process invocations — and the naive split fails, because
Turnstile-gated endpoints are bound to the browser session that solved the challenge.

Verified live on **Interstice Digital** Aug 2026: 3/3 Gmail accounts registered this way.

---

## The problem

- Stage 1 (`send-code`) needs a solved Turnstile token → needs Camoufox.
- Stage 2 (`verify-code`) needs the **same cookies + same Turnstile session**, but happens minutes
  later after the operator reads the email.
- A fresh Camoufox launch = fresh session = `invalid_or_expired` on verify.

## The fix: persist `storage_state` between stages

```python
# stage 1 — send
with Camoufox(headless=True, geoip=True, humanize=True) as browser:
    page = browser.new_page()
    page.goto(REF_URL, wait_until="domcontentloaded", timeout=90000)
    tok = solve_turnstile(page, 120)
    bfetch(page, "/api/signup/send-code", {"email": email, "language": "en", "turnstileToken": tok})
    page.context.storage_state(path=state_path(email))     # ← THE KEY LINE

# stage 2 — finish (separate process run, minutes later)
with Camoufox(headless=True, geoip=True, humanize=True) as browser:
    context = browser.new_context(storage_state=state_path(email))   # ← restore
    page = context.new_page()
    page.goto(REF_URL, wait_until="domcontentloaded", timeout=90000)
    bfetch(page, "/api/signup/verify-code", {"email": email, "code": otp_from_operator})
    ...
    context.storage_state(path=state_path(email))          # re-save, session advanced
```

State file **per email**: `results/browser-state/reg-<email>.json`, chmod 600. Keeping them
separate is what makes it safe to have several accounts mid-flight at once without OTPs crossing.

Everything else keeps the rules from the temp-mail references: all gated POSTs go through
in-browser `page.evaluate(fetch(..., {credentials:'include'}))`, never curl.

## Two-stage CLI shape (works well with a chat-relaying operator)

```
python3 register-gmail.py send   <email> [username]     # → prints "OTP sent", stores pending + state
python3 register-gmail.py finish <email> <6digit>       # → verify → complete → tasks → save
```

A `results/pending-gmail.json` map (`email → {username, refSlug, refCode, sentAt}`) carries the
pre-chosen username across the gap, so stage 2 doesn't re-roll it. Pop the entry on success.

## Operating rhythm: ONE account at a time

Do **not** fire `send` for the whole list up front. Send → operator reads inbox → relay code →
finish → next. Reasons:
- OTPs expire; a batch of 9 means codes 5-9 are dead by the time you reach them.
- With several codes in the chat at once, they get mismatched to the wrong email.

This is the same lesson as THOR's one-time-rotation tokens (`thor-savethelife-worker-endpoints.md`
§ ingestion discipline): **capture-and-consume one credential at a time.** Overlapping 2 sends is
acceptable when the operator asks to go faster (state files are per-email), but never the full list.

## Referral attribution is unchanged — and lives in ONE call

`POST /api/account/complete { username, email, promoCode: "<REF-UPPERCASE>", events:{...} }`
→ `200 {"ok":true,"username":"...","signedIn":true}` = account really created.

`/api/signup` remains a CRM/summary beacon — a 200 there proves nothing. Confirmed again this
session: `signedIn:true` from `account/complete` is the real success signal.

Switching operator/referral code = **config only** (`refSlug`, `refCode`); never edit the
register script. Verify the new slug first: `GET /operator/<slug>` must be 200 and the rendered
page should name the operator (it also shows their live point total, a free sanity check).

## Domain drift will silently break an old bot

Interstice moved: `intersticedigital.io` → **307** → `www.intersticedigital.io`. And login split
off onto a different endpoint family:

| purpose | endpoint | captcha field |
|---|---|---|
| signup (new account) | `/api/signup/send-code` → `/api/signup/verify-code` | `turnstileToken` |
| login (existing account) | `/api/auth/request-code` → `/api/auth/verify-code` | `captchaToken` |

Note the field name differs between the two families (`turnstileToken` vs `captchaToken`) — read
the bundle's `fetch` body for the exact key rather than assuming. When an existing bot "just stops
working", re-check (a) the canonical host, (b) whether the endpoint family was renamed, before
concluding the account is banned.
