# Rewards-program viability recon (decide BEFORE building a bot)

Class-level triage for "is this airdrop/points site worth farming, and can it be automated?"
Do this BEFORE writing any bot. Cost: ~5 minutes of curl. Saves days of wasted work.

Verified method + three worked examples (Aug 2026): Sweep Finance (REAL, worth it),
Trade.Fast/canton.exchange (marketing-only, skip), Selay puzzle codes (not snipeable).

---

## Step 1 — Is the rewards program IMPLEMENTED or just a landing-page claim?

A tagline like *"Liquidity Rewards — earn rewards by providing liquidity"* proves NOTHING.
Test it mechanically:

```bash
# 1. get the real host (marketing domain often 308s to the app domain)
curl -s -o /dev/null -w "%{http_code} %{redirect_url}\n" https://<site>
# 2. pull every JS chunk referenced by the app HTML
grep -oE '/_next/static/chunks/[a-z0-9./()_-]+\.js' app.html | sort -u
# 3. grep the bundle for reward machinery
grep -oiE '"/[a-z0-9_/-]*(reward|point|epoch|incentive|leaderboard|quest|airdrop|claim)[a-z0-9_/-]*"' all.js | sort -u
grep -oE 'path:"/[a-z0-9/_-]*"' all.js | sort -u      # app routes
```

Verdict matrix:

| Evidence | Meaning |
|---|---|
| Reward/points **endpoints** in bundle + a `/rewards` or `/airdrop` route | program is real, proceed |
| Tagline only, zero endpoints, zero routes | **marketing promise, NOT live — skip** |
| Word "reward" appears only inside a BIP39 wordlist | false positive, ignore it |

**Worked negative — Trade.Fast (canton.exchange → trade.fast, Canton private AMM, beta):**
landing page advertises "Liquidity Rewards", but the bundle has only
`/api/v1/settler/{request-dvp-execution-for-amm,fetch-amm-transactions,reserve-processing-window}`,
`/pools`, `/poolV2Swap` — pure trading, **no** `/rewards`, no points, no epoch. The only hits for
`reward` were the BIP39 mnemonic wordlist. Verdict: nothing to farm yet; re-check later.
Do not tell the operator "it has rewards" off a hero-section string.

## Step 2 — Enumerate the economy from PUBLIC (unauthenticated) endpoints

Many points platforms leave the task catalogue and leaderboard open. Probe before assuming
you need an account:

```bash
for ep in health airdrop airdrop/tasks airdrop/status airdrop/leaderboard leaderboard \
          quests missions rewards points/me; do
  echo "$ep -> $(curl -s -m 10 -o /dev/null -w '%{http_code}' https://api.<site>/$ep)"
done
```

A 200 on `.../tasks` gives you the FULL economy for free: task keys, points, repeat intervals,
target counts. That is enough to compute ROI and decide go/no-go without registering.

**Worked positive — Sweep Finance (sweep.finance, "Web3 Rewards Ecosystem", Aug 30 2026):**
- API base `https://api.sweep.finance` (`/health` → `{"status":"ok"}`)
- `GET /airdrop/tasks` → **200, PUBLIC, no auth** — 31 tasks, full point values
- `GET /airdrop/leaderboard` → **200, PUBLIC** — `total_participants: 31685`, ranked entries
  with usernames/points (top1 ≈ 130k pts) → proves the program is live and populated
- Economy (sum of one-time claims ≈ 129,400 pts):
  - referral ladder dominates: `invite_1` 2.5k, `invite_10` 5k, `invite_25` 15k,
    `invite_50` 25k, `invite_100` **50k**
  - `kyc_verify` 2.5k (needs real documents — not automatable)
  - connect tasks 200 each: `email_verify`, `x_connect`, `google_connect`, `wallet_connect`,
    `push_enable`
  - social one-shots 100 each: `x_follow`, `telegram_join`, `telegram_announcement_join`,
    `instagram_follow`, `youtube_subscribe`, `tiktok_follow`, `x_ozi_follow`,
    `instagram_ozi_follow`; `x_display_name_sweep` 500
  - repeatables: **`chat_message` 20 pts / 0.5 h** (≈960 pts/day, the best automatable drip),
    `x_post_sweep` 150/24h, `x_meme_sweep` 350/24h, `{x,instagram,youtube,tiktok}_like_latest`
    20/24h
  - in-app game streaks: `flappy_streak_{7,14,30,60}` = 1k/3k/7.5k/15k
- Auth model: `POST /auth/login` wants `{email, password}` (password ≥8 chars) →
  email+password, i.e. **scriptable** once registered.
- Blocker: `POST /auth/register` → `403 {"message":"Bot verification required"}` — an
  anti-bot gate on signup. Provider not identified from static HTML (SPA renders the widget);
  if it turns out to be Turnstile, see `turnstile-camoufox-solve.md` /
  `turnstile-camoufox-inbrowser-register.md` — that class of gate IS solvable headless.

## Step 3 — Classify the signal type before adapting a sniper

Operators often ask "can my Discord code sniper be pointed at a Telegram channel instead?"
Swapping the listener is trivial (see `discord-gateway-sniper.md`); the real question is what the
channel actually posts.

| Signal shape | Snipeable? |
|---|---|
| Complete code in the message (`A1B2C3D4E5`) | YES — regex grab → submit, listener swap only |
| **Riddle/fill-in-the-blank** (`SELAY-____-7B9F` + "8 letters: recovery without a seed") | NO cheap path — needs domain knowledge to SOLVE, then a submit endpoint |

For the riddle shape, be honest that the hard parts are (a) solving (an LLM is not reliable on
insider-product clues; a static answer dictionary only works if the puzzles recur) and (b) the
submit endpoint, which must be found first. Recommend skipping unless the reward is large —
do not start building on the assumption the grab is the hard part.

## Reporting rule
Split findings into **verified** (HTTP code + response body you actually saw), **inferred**, and
**unresolved**. Never upgrade a hero-section tagline to "this project pays rewards", and never
call a program automatable before you've seen the auth + claim endpoints respond.
