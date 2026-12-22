# Promoting a temporary Worker to a permanent account

## Promoting a temporary Worker to a permanent account

Claiming is one path; deploying the same source to a real account is usually the better one, because the claim flow
needs a verification code sent to the email of whoever is signed in to the dashboard — an inbox the agent normally
cannot read. If that inbox is not available, stop trying to claim and use this route instead.

1. **Keep the token out of argv.** Write it to a 0600 file, then build a curl config once and reuse it:
   `printf 'header = "Authorization: Bearer %s"\n' "$(cat <tokenfile>)" > <cfgfile>; chmod 600 <cfgfile>`
   and call `curl -sK <cfgfile> <url>`. A token passed as `-H "..."` on the command line shows up in `ps` and logs.
2. **Confirm the token and WHICH account it belongs to before deploying.** Tokens are routinely generated from a
different dashboard session than the one you assume:
   `curl -sK <cfg> https://api.cloudflare.com/client/v4/user/tokens/verify` → `status: active`;
   `curl -sK <cfg> https://api.cloudflare.com/client/v4/accounts` → `id` + `name` per account.
   Deploy against the id that came back, not the id you expected.
3. **Deploy with env vars, never CLI args:**
   `CLOUDFLARE_API_TOKEN=$(cat <tokenfile>) CLOUDFLARE_ACCOUNT_ID=<id> npx wrangler@latest deploy` (no `--temporary`).
4. **Verify on the API, not the log:** `GET /client/v4/accounts/<id>/workers/scripts` lists the worker name, and
   `curl -sD- -o/dev/null <new-url>` must show the sentinel status/header the Worker emits.
5. **Check for a zone before assuming a custom route is possible:** `GET /client/v4/zones?account.id=<id>`. Zero zones
   means `workers.dev` is the only free hostname for that account.

### The `workers.dev` subdomain gate (what blocks the first permanent deploy)

A fresh account cannot publish to `workers.dev` until a subdomain exists, and **the API refuses to create it**:

- `GET /accounts/<id>/workers/subdomain` → `10007` — "You do not have a workers.dev subdomain. Please go to
  .../workers/workers-and-pages. Opening ... for the first time will create a ..."
- `PUT /accounts/<id>/workers/subdomain {"subdomain":"..."}` → `10039` — "You cannot register a workers.dev
  subdomain. Please contact abusereply@cloudflare.com"
- A non-interactive `wrangler deploy` then aborts with `You need to register a workers.dev subdomain before publishing
  to workers.dev` and auto-answers "no" to the prompt.

Fix = the account owner opens `https://dash.cloudflare.com/<account_id>/workers/workers-and-pages` once (the landing
page creates the subdomain) or picks the name when prompted. Treat that as a user step: hand it over as a click-level
instruction that names the URL and the subdomain to type, then deploy. Do not loop retrying the API — 10039 is not
transient.

**Tell a name collision apart from an account-level block — they need opposite responses.** A `workers.dev`
subdomain is globally unique, so ONE refusal can simply mean the name is taken: retry with a clearly distinct name.
But when the dashboard refuses several distinct names in a row with the same message ("could not be registered,
please try again"), stop renaming — API and dashboard are agreeing on the 10039 block, and cycling names burns the
session without changing the outcome. Switch the edge to a host that hands out a stable URL with no subdomain step
(any serverless platform deployable by token), keep the token in a 0600 file, and leave the owner a claim/token path.
When the edge exists only to rewrite or add response headers, a scoped serverless proxy is enough — the MPP/Tempo
reference inside the `payments/x402-seller-endpoint` skill carries that recipe and the discovery pitfall that comes
with it (a catch-all rewrite swallows static files, so the origin's spec stops being readable to crawlers).

