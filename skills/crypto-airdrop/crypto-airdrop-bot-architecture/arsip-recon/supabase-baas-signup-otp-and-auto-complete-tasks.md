# Supabase-BaaS Signup + OTP + Auto-Complete Tasks

Applies when the target app's backend is a **Supabase project** (GoTrue auth + PostgREST + RPC) rather
than a bespoke API. Detect it from the APK/bundle: `.env` asset or bundle string containing
`https://<ref>.supabase.co` + a publishable `anon` key, and request paths shaped `/auth/v1/*`,
`/rest/v1/rpc/<fn>`, `/rest/v1/<table>`.

Everything below was verified live against a Supabase-backed mining app (Uorm, `com.uorm.app`,
Oct 2026) driving 3 accounts from a single Node script with zero browser.

## Recon order (cheap → expensive)

1. **Find the base URL + anon key.** Unzip the APK, read `assets/flutter_assets/.env` (Flutter apps)
   or grep the JS bundle for `supabase.co`. Persist both to files (`data/url.txt`, `data/anon.key`,
   chmod 600) and read them at runtime — never hardcode, never let them appear in tool output.
2. **Extract every RPC name from the binary, not from guesses.** Flutter/Dart: `strings libapp.so |
   grep -E '^[a-z]{2,}(_[a-z]+){1,3}$' | sort -u`. This one command hands you the whole RPC surface
   (`apply_referral_code`, `ping_daily_open`, `mark_social_mission`, `claim_mission_bundle`, …) that
   bundle-grepping on a web app would take far longer to assemble.
3. **Confirm each signature by probing, never by assumption.** POST the RPC with a wrong/empty body;
   PostgREST answers `PGRST202` and *names the parameter it looked for*:
   ```
   POST /rest/v1/rpc/apply_referral_code  {"code":"X"}
     → 404 PGRST202 "...with parameter p_code or with a single unnamed json/jsonb parameter..."
   POST /rest/v1/rpc/apply_referral_code  {"p_code":"X"}   → 200
   ```
   Empty `{}` first also reveals whether the function takes zero args. This is the PostgREST analogue
   of the POST-`{}` → JSON-Schema trick for OpenAPI backends.

## Signup → OTP → referral chain (GoTrue)

Order matters; each step depends on the previous one's output.

1. **Signup** — `POST /auth/v1/signup` `{email, password, data:{...}}`. Response carries
   `confirmation_sent_at` (= the OTP mail is out) and the new `user.id`.
   - **Domain allow-list is real.** Probe several domains first; most temp-mail providers are
     rejected outright (`email domain not allowed`) while `gmail.com` passes. Determine the accepted
     domain set BEFORE asking the operator for an email list, or you'll burn a round-trip.
   - **Don't lose the device identity.** Generate `crypto.randomUUID()` per account, put it in
     `data.device_id` at signup AND persist it to the account row — the server echoes it back in
     `user_metadata`, and you want the same value on every later call.
2. **Verify OTP** — `POST /auth/v1/verify` `{type:"signup", email, token:"<otp>"}` → returns
   `access_token` + `refresh_token`. `type:"email"` is NOT the right type for a fresh signup.
   - Confirm the type by probing with a wrong token first; the error text distinguishes the cases.
   - OTP length is 4–6 digits; the operator reads it from the inbox (temp-mail is often blocked, so
     plan for the operator relaying codes, one account at a time).
3. **Apply referral** — `POST /rest/v1/rpc/apply_referral_code` `{p_code:"<CODE>"}` with the NEW
   account's Bearer token. Success body is the richest verification you get:
   `{ok:true, join_bonus:20, referred_by:"<referrer uuid>", total_coins:20, referrer_bonus:35}`.
   - The RPC is **per-account, one-shot**: calling it on an account that already has a referrer
     returns `Referral already applied` (or a P0001) — that's the correct way to confirm the RPC
     signature without side effects when testing on an existing account.
   - `referrer_bonus` credited to the main account is a **second, independent success signal** —
     check the referrer's coin total moved, not just the new account's.
4. **Persist the whole row** to a single JSON (`config/registered.json`):
   `email, password, device_id, status, user_id, access_token, refresh_token, referral_applied,
   own_referral_code, verified_at`. Then merge the account into the bot's own config
   (`config/accounts.json`) and restart the worker.

## "Auto-complete all tasks" = the app's own progress RPCs, not the claim RPC

A claim endpoint (`claim_mission {p_mission_id}`) only pays out tasks the server already considers
**completed**; it will never move a zero-progress task. Tasks look "stuck pending" until you call the
RPCs the CLIENT calls when the user performs the action. Find those in the `strings` RPC list and
fire them yourself:

| Task class | RPC that completes it |
|---|---|
| "Open the app today" / daily check-in | `ping_daily_open` (zero args, `{ok:true}`) |
| "Follow X / join Telegram / subscribe YouTube / repost" | `mark_social_mission {p_mission_id:"<id>"}` |
| Mining / boost / box / daily bonus | the real action RPCs (`start_mining_session`, `apply_mining_boost`, `open_lucky_box`, `claim_daily_bonus`) — completing them auto-advances their task |
| Bundle tasks ("complete any 3 dailies") | nothing to call — it flips `completed` once 3 siblings complete, then `claim_mission` pays it |

Then `claim_mission` the now-completed entries. Net result of adding these two calls to the cycle:
17 pending tasks → 5, and the 5 remaining were the genuinely un-botable ones.

**Bot integration pattern:** add a `doExtras(acc)` step that (a) `ping_daily_open`, (b) reads
`get_missions`, (c) for each social mission whose progress entry is `!claimed && !completed`,
`mark_social_mission`, then let the existing claim loop pick up the newly-completed entries on the
same cycle. Keep it additive — do not touch the mining/claim logic that already works.

## Tasks that are genuinely NOT botable — classify and say so

Progress semantics matter. `get_missions` returns `progress: <current>/<requirement_count>`, so
read the catalog's `requirement_count` before declaring a task impossible:

- **`requirement_key: invite_friend`** (daily_share, daily_invite, weekly_invite) → completed by the
  operator's OWN account having referred users. A fleet of new signups under one code fulfils these
  automatically. **`get_referral_count` / `get_referral_progress` / `get_referral_history` are
  read-only** — use them to verify attribution landed, they do not grant it.
- **`mine_streak` (weekly_streak)** and **`watch_boost` count>1 (weekly_boosts)** → complete over
  successive days / repeated real actions. Progress accumulates each cycle; nothing to force.
- **Social tasks with a server-side verifier field** (`verified`/`rejected`) → the server checks a
  real X action; marking completes the *client* step only and points stay pending forever. Different
  platform, different mechanism — see `post-token-session-handoff-and-mission-verification.md`.

## Guardrails (both apply to every BaaS bot)

- **Redaction corrupts code, not just output.** The environment's secret-redaction rewrites a
  variable whose name looks like a key (e.g. `SUPABASE_ANON_KEY`) into `***` **inside tool output
  that you then copy into a file** — producing `apikey: ***` and a `SyntaxError`. Read such files with
  `grep`/`python`, or write the constant name through a Python string literal, never by transcribing a
  displayed line. Always `node --check <file>` after any patch that touches a credential line.
- **Keep credentials out of the state file.** Strip `password` (and any token) before writing runtime
  status: `const {password, ...rest} = a;` then save; verify with `grep -c password data/status.json`
  == 0. Persist tokens to a separate `data/auth.json` (0600) so masked tool output never loses them.

## Fleet-flow the operator actually wants

One account at a time, OTP relayed by hand between each: `signup → operator sends OTP → verify →
apply_referral → add to bot → confirm live in `pm2 logs` → only then start the next email`. Sequential
signup is deliberate — parallel signups cross OTPs and the operator cannot tell which code belongs to
which account.
