# Swap Bot Smart Upgrade Pattern (Additive, Non-Destructive)

## Swap Bot Smart Upgrade Pattern (Additive, Non-Destructive)

When upgrading a DEX swap bot with intelligence layers, follow the **additive gate pattern** — never restructure or rewrite existing swap logic, only insert gates and monitors around it.

### Architecture: 3 Layers
```
┌─────────────────────────────────────┐
│  LAPIS 1: PRE-EXECUTION GATE        │  ← Cegah boncos SEBELUM swap
│  • Trend detection (ring buffer)    │
│  • Spread baseline anomaly          │
│  • Quote quality validation         │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│  LAPIS 2: IN-EXECUTION MONITOR      │  ← Pantau selama hold posisi
│  • Mark-to-Market (unrealized P&L)  │
│  • Auto-close (profit target)       │
│  • Cut-loss (max drawdown)          │
│  • Dynamic net gate (volatility)    │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│  EXISTING CORE (TIDAK DISENTUH)     │  ← Biarkan apa adanya
│  • Swap execution logic             │
│  • Auth/session management          │
│  • Balance tracking                 │
└─────────────────────────────────────┘
```

### Pre-Execution Gates
1. **Price History Ring Buffer** — record harga per loop, hitung slope (linear regression) untuk trend detection
2. **Trend Gate** — tunda BUKA posisi kalau harga turun >threshold/jam; gas kalau momentum baik
3. **Spread Baseline** — catat spread per jam, skip swap kalau spread >2.5x rata-rata historis
4. **Quote Validation** — bandingin RFQ quote vs expected price, reject kalau deviasi >0.5%

### In-Execution Monitoring
1. **Mark-to-Market** — setiap loop price check, hitung nilai hold vs modal (unrealized P&L %)
2. **Auto-Close** — kalau profit >threshold (e.g. 1%), langsung tutup posisi (take profit otomatis)
3. **Cut-Loss** — kalau rugi >batas (e.g. -5%), tutup paksa (stop-loss otomatis)
4. **Dynamic Net Gate** — adaptasi threshold net gate berdasarkan volatilitas (ketat kalau market sepi, longgar kalau volatile)

### Key Insertion Points (index.js)
- After price fetch → insert trend + spread baseline recording
- After night/day check → insert BUKA gate + spread anomaly check
- Before sizing decision → insert MTM (auto-close / cut-loss can override deliver)
- Before net gate → make minNetUsd dynamic based on volatility

### Pitfalls
- Gate BUKA posisi sering dilupakan — fokus cuma di gate TUTUP
- Spread dari price feed ≠ spread asli dari RFQ; baseline historis lebih akurat
- MTM override sizing decision dengan flag `mtmOverridden` bukan `deliver` check (karena deliver bisa sudah di-set ke cETH oleh MTM)
- `volatile` variable dari price-history.js harus dihitung di Lapis 1, sebelum Lapis 2 menggunakannya

### Reference Implementation
- `references/nuxaris-architecture.md` — Nuxaris full reverse-engineered architecture: non-custodial Ed25519/SLIP-0010 wallet, 10-step registration flow, key derivation, vault format, Rocky vs Nuxaris comparison, login challenge prefix
- `references/rocky-data-recovery.md` — registered.json recovery from zero-filled Recuva file: log file parsing technique (PM2 out.log → regex → JSON), partial vs full data recovery, session history as fallback
- `references/silvana-s12-swap-upgrade.md` — complete reference: price-history.js, config additions, index.js insertion points, dashboard panels

### Execution and Workspace Pitfalls

| Symptom | Root Cause | Fix |
|---|---|---|
| `saveX()` (e.g. saveRegistered) wipes registered.json to `[]` | A test/one-off `require('./bot')` called a save path WITHOUT `init()`, so the module-global state was empty and got written over real on-disk data | Guard every save that persists module state: refuse to overwrite non-empty disk data with an empty in-memory array; load disk first and preserve it. Never call a save function from a throwaway `node -e` test that skipped `init()`. See `references/nuxaris-dashboard-data-safety.md` |
| `saveX()` silently drops an account imported by ANOTHER process | Two processes (dashboard + one-off `node -e`) each hold their own in-memory identity array; last writer to disk wins and clobbers the other's new entry | Make every module-global identity-list save MERGE with disk by a stable key (email) — in-memory entries win for the same key, disk-only entries are preserved. Restart the long-running process after a one-off import so it re-reads the disk. See `references/nuxaris-manual-import-and-quest.md` |
| Access/refresh tokens lost (masked in logs) and file shows `[RECOVERY_NEEDED]` | Tokens were redacted by the environment; mnemonics/private keys survived | Recover via key-based login: `POST /api/auth/challenge` → sign `nonce` (UTF-8) with Ed25519 private key → `POST /api/auth/login-key` → fresh tokens. No OTP/password/re-registration needed. Verify `GET /api/auth/me`. See `references/nuxaris-dashboard-data-safety.md` |
| Dashboard project publicly serves `registered.json` (keys/tokens) | `app.use('/static', express.static(__dirname))` serves the whole project dir, and the dashboard is exposed via tunnel | Remove `/static`; serve only the HTML via explicit `res.sendFile`. If static assets are needed, serve a dedicated `public/` dir that provably has no secrets. Verify: `curl -o /dev/null -w "%{http_code}" <url>/static/results/registered.json` must be 404 |
| Dashboard reachable on localhost but not via public IP (HTTP 000 on all ports incl. 80/443/22) | Cloud provider blocks all inbound ports (VPS firewall may show inactive) | Use a Cloudflare quick tunnel: `cloudflared tunnel --url http://localhost:<port> --no-autoupdate` and read the `*.trycloudflare.com` URL from the log. Note: quick-tunnel URLs are ephemeral (new one each restart); named tunnel for a stable URL |
| Agent creates a project in `/tmp/` and leaves the deliverable there | `/tmp/` was used as an analysis workspace instead of a permanent project directory | Create final project folders under `/root/<bot-name>/` immediately. `/tmp/` is acceptable only for disposable analysis copies; never leave production-ready source, configs, or backups there |
| Agent starts implementation after shallow endpoint discovery | Endpoint strings from a minified bundle do not prove request bodies, signing formats, or end-to-end behavior | Before coding: load relevant skills, fetch the live bundle, intercept one controlled browser request, extract surrounding call context, map inputs/outputs, identify secrets and storage, then present verified facts vs assumptions |
| Wallet script promises mnemonic/private-key export before verifying architecture | Custodial and non-custodial wallets expose different secrets; some generate random keys and only store them in encrypted browser vaults | Determine key origin, derivation path, browser storage, server payloads, and export path first. Do not call a workflow complete until a single controlled account flow is validated |
| Destructive cleanup removes useful uploaded logs or recovery artifacts | Cache/log files may contain the only recoverable registration output | Before cleanup, inventory `/root/.hermes/cache/documents/`, PM2 logs, uploaded files, and recovery outputs; preserve user-requested evidence or copy it to a permanent recovery folder |

### Research Workflow Rule
For every new project, execute this order:
1. Scan and load all relevant class-level skills and references before touching code.
2. Recon the live app/API and inspect the actual frontend bundle.
3. Intercept at least one controlled request and record exact method, headers, body, and response.
4. Map data ownership, authentication, key derivation, secret storage, and recovery requirements.
5. Separate **verified**, **inferred**, and **unresolved** facts in the report.
6. Create the permanent project folder under `/root/<project>/` only after the architecture is understood; create a plan/template there, not a speculative executor.
7. Wait for explicit execution authorization before account creation, wallet provisioning, mass actions, or secret-bearing writes.
8. After implementation, verify the actual endpoint/process/output—not merely syntax or build success.

### Ask the server for its own schema before hand-rolling a request body
For any endpoint with a non-obvious body (crypto payloads, nested key material), POST `{}` to it
FIRST. OpenAPI-validated backends (huma/Go, FastAPI, etc.) reply 400 with the **entire JSON Schema**:
every field name, type, `description`, and length hint. Lattice's `/api/v1/auth/register/finish`
handed over 11 crypto field names in one call (`masterEncryptedEd25519PrivateKeyPkcs8`,
`publicSigningKey` = secp256k1 **compressed**, 32-byte `passwordSalt`, …) after minified-bundle
reading had produced only guesses. Cheaper and far more reliable than deobfuscation.
A named `reason` in a 400 (`invalid_role_revision`) is likewise a **search key** — grep the bundle
for the concept it names and you land on the validator, which states the exact type. Then mirror the
client's own generator (`crypto.randomUUID()` / `Date.now()`) instead of inventing a plausible value.
Full worked examples: `references/api-error-responses-as-schema-source.md`.

### Mandatory client-header replication — valid token + blanket 401 ≠ auth problem
When a token you just minted is provably alive (decode the JWT, `exp` in the future) but **every**
endpoint answers 401, stop treating it as an auth failure. The client is almost certainly setting a
header you didn't replicate. Lattice gated all of `/api/v1/*` behind
`X-Canton-Wallet-Client-Version: 0.0.106`, set in the bundle's `onRequest` interceptor — Bearer alone
was never enough. Procedure: decode JWT to rule out expiry → find the request interceptor
(`onRequest`/`beforeRequest`/axios) in the bundle → grep `headers.set(` and `"X-` → replicate every
one. Cross-check the version value against a public status endpoint (`backendBuild.releaseVersion`).

### Provision the WHOLE identity chain before reporting "done"
For account-creation work, a 200 on signup is the FIRST step, not the finish line. Canton-style
wallets need a party bound afterwards, and the pre-binding access token does **not** carry
`party_id` — so data endpoints keep 401ing (`user has no party bound`) even after a successful bind
until you re-login. Fixed order: `register → bind-party → login (refresh token) → everything else`,
then verify the new JWT payload actually contains the party. Operator rule (Sep 1 2026):
*"gue gak mau tau pengen semuanya lengkap dan party idnya ada"* — a row with `partyId: null` is not
delivered. Chase the whole chain in one pass.
Full byte-level detail + the raw-scalar-vs-PKCS8 encryption pitfall:
`references/software-webauthn-authenticator-node.md` §9–§12.

### Prove crypto offline before spending a gated resource
When registration burns a scarce resource (single-use invite code, one-shot OTP, rotation token), the
crypto MUST be validated with zero server calls first. The decisive test is self-verification:
`crypto.verify(...)` your own generated signature against your own public key, plus an AES-GCM
decrypt-roundtrip that re-derives the public key from the decrypted private key, plus byte-length
assertions on every field (32/33/12/64). If that suite is green, the server almost certainly accepts
the payload — and no invite code was wasted discovering a typo. Worked example: 11-test suite in
`/root/lattice-bot/scripts/test-crypto.js`, detail in
`references/software-webauthn-authenticator-node.md`.

### A previously-working bot that "can't log in" = re-recon, not expired credentials
Before touching tokens/cookies, check in this order:
1. **Host redirect** — a new `307` to a `www.`/renamed domain silently breaks every call and looks
   like a dead API. Follow redirects and re-point the base URL.
2. **Did the auth endpoints move?** Signup-era paths often get replaced by a separate `/api/auth/*`
   set. The old path may still exist and still return plausible errors.
3. **New captcha gate** on the request-code/login step (`{"ok":false,"code":"captcha"}`).
Answer all three from a **freshly downloaded bundle**, not from your own notes — notes go stale
exactly when the platform changes. Worked example (Interstice, Aug 31 2026):
`references/interstice-digital-turnstile-signup.md` → "LOGIN FLOW BERUBAH".

Bundle-path gotcha: Next.js Turbopack serves chunks from `/_next/static/immutable/chunks/`, NOT
`/_next/static/chunks/`. If your grep for chunk URLs returns **0 files**, that is a wrong-path
symptom, not an empty bundle. Same class of error in SvelteKit: if every downloaded "JS chunk" has
the identical byte size (~13 KB), you're saving the HTML shell — the path is wrong.

### ALWAYS include a known-negative control before explaining an API-response difference
When two accounts return different bodies for the same call and you are about to tell the operator
what the difference MEANS, add a third probe with a deliberately invalid input (random unregistered
email, bogus id, fake code) **to the same run, before speaking**. Aug 31 2026 on Interstice
`request-code`: account A returned `{"ok":true,"message":"If that email has an account…"}`, account B
returned bare `{"ok":true}`; I told the operator the `message` variant was the real account — then a
nonexistent-email control returned the *message* variant too, proving it is the generic
anti-enumeration reply and the inference was backwards. One control input costs seconds and is the
whole difference between a diagnosis and a guess. Anti-enumeration strings are *designed* to hide
existence, so even with a control, confirm against ground truth (did the OTP actually land?) before
acting. Also check whether the string is a client-side default in the bundle (`t.message ?? "…"`) —
if so the UI prints it whether or not the server sent it, and body-shape inference is worthless.
**And never compare bodies across DIFFERENT endpoints**: `/api/signup/send-code` returning bare
`{"ok":true}` says nothing about `/api/auth/request-code` returning the same bytes — response shape
is per-route. Only same-endpoint comparisons carry signal.
When you cannot resolve it, say "X is treated differently, cause unknown" and list the raw
observations — do not ship a theory the next sample can flip. Worked example + the two-stage
Camoufox OTP login tool: `references/otp-login-walls-and-generic-responses.md`; the schema/`reason`-code
side of reading server errors: `references/api-error-responses-as-schema-source.md`.

### Log every sub-action separately, never one aggregate "tasks done"
When a registration/claim flow fires several sibling sub-requests (role_select + product_pick,
mission A/B/C), record pass/fail PER call. A single aggregate boolean hid a permanently-failing
`role_select` across 151 Interstice accounts (each losing +2,500) — it only surfaced because the two
siblings hit the same endpoint and one consistently passed while the other consistently failed. That
contrast IS the diagnostic; an aggregate destroys it. Corollary: when one sibling fails, diff its
payload against the working one — the extra fields it carries are the suspects.

### HTTP 200 on a points endpoint does NOT mean points were credited — verify by counter delta
`POST /account/progress` (or any claim endpoint) returning 200 means "claim accepted", which is a
DIFFERENT fact from "points added". Some sub-actions land in a **pending / awaiting-verification**
state that a status code cannot distinguish from a credited one.

Mandatory verification loop for any points/claim work:
```
read public counter (operator page / leaderboard / dashboard)  → SEBELUM
fire the endpoint(s)                                            → note status codes
read the same counter again                                     → SESUDAH
delta == 0  → NOT credited, regardless of 200 OK
```
Then, only if delta is 0, decide between "pending by design" and "actually broken":
- Grep the public page HTML for `pending` and count occurrences (pending badges).
- Open one account's dashboard via its `storage_state` and inspect badge elements —
  `border-dashed` + muted text = PENDING; solid fill = VERIFIED (Interstice's encoding).
- Diff points between a VERIFIED and a PENDING account; the gap equals the stuck task's value
  (16,000 vs 13,500 = exactly the 2,500 of one pending task).

**Do not offer "let's retry, maybe the queue is slow" as an explanation before testing it.** Run the
retry with a before/after counter read; if the number does not move, retry is ruled out and the real
cause is a verification gate (Interstice: `follow_x`/`share_x` need a genuine X post — unbottable).
Two hypotheses died this way in one session; both would have been avoided by reading the counter
first instead of the status code.

Reporting to the operator: separate "klaim diterima (200)" from "poin dikreditkan (counter naik)".
When the operator says a task is "auto, klik-klik aja", that is true of the UI — it does not promise
the credit is immediate. Say which tasks credited and which are parked, with the counter as evidence.
Full worked example (5 events, 3 credit / 2 pending, retry proof): `references/interstice-gmail-register-and-auth-migration.md` §3 + §10.

### When the platform changes its fee/reward policy, RE-DERIVE the economics before restarting
An existing farming bot encodes assumptions about who pays fees. When a platform announces that
users now pay network fees (or changes quest structure), the bot is not merely "outdated" — its
optimization target inverts. Checklist:

1. **Is the new fee FLAT or percentage?** A flat per-transaction fee makes small transactions
   catastrophic: at a $10 provider minimum a 3.8-token fee is ~32% of the swap; at the $120 maximum
   it is ~3.2%. Any "random amount, capped at 80%" farming logic written under a fee-free regime now
   *loses money*. New rule: fewest transactions, largest value each.
2. **Is the gas/fee reserve still sufficient?** A `gasReserveCC: 1` written when fees were free
   cannot cover a single 3.8-fee transaction → all-in drains the balance → the next swap fails and
   funds strand in the other asset. Size the reserve at ≥3 fees.
3. **Did quest/task IDs change?** Fetch the live quest list; do not trust the IDs in your code.
   Migrate via a **central resolver** (`QUEST_IDS` map + `findQuestBy()` + `questDone()` reading
   `progress.target` from the API), never by hand-editing every hardcoded string — this session
   found 25 hardcoded occurrences of two dead IDs across bot + dashboard.
4. **Does the multi-account/rotation model still work?** "One pot of capital rotated across N
   accounts" only works while transfers are free. Once each account must fund its own fees, N
   accounts cost N× per day. Report this as a cost consequence; don't silently run it.
5. **Read EVERY reward clause before computing ROI.** Judging profitability from the single most
   quantifiable mechanism (e.g. a weekly lottery) while ignoring an unquantified one (e.g. "points
   count toward the token launch, prioritising users who actually used the bridge") produces the
   wrong strategic call. Operator pushback of the form *"did you actually read the rules?"* is the
   signal that a clause was missed — re-read, state plainly which part you misread, then revise.
6. **Check for a per-action point award outside quests.** If each action earns points on its own,
   chasing volume quests may be pure cost. That single line changed the plan from
   "~76 fees/day, impossible" to "2–4 actions/day, sustainable".
7. **Surface the clauses that BENEFIT the operator** — refunds for unused paid tiers, subscription
   timers paused during downtime, bonus subscription months. That is real money; a summary that
   only lists costs and risks is incomplete.

### Probe READ-ONLY before restarting a money-spending bot
Write a standalone read-only probe (key-based login → print balance/points/quests/orders, **zero
file writes**) and run it instead of starting the bot to "see what happens". Two things it proves
cheaply: whether balances even clear `providerMin + fee` (if not, starting the bot only produces
repeated failures), and what the live quest IDs/targets actually are. Also re-measure auth rate
limits — they tighten: a 2.5 s inter-account delay that used to work returned 429 for 4 of 7
accounts, so multi-account probes need ≥10 s spacing.

### A public routes/config endpoint is the cheapest feature-flag detector
Before building polling logic around an announced-but-unshipped feature, check for an unauthenticated
catalogue endpoint (`/routes`, `/tokens`, `/config`, `/system/network/status`). Nuxaris exposes
`GET /api/bridge/routes` with `kind`, `feePercent`, `isProvided`, and `limits.min/maxAmountUsd` per
route — snapshot it now, diff later to detect the promised zero-fee route the moment it ships. Note
which fields your bot already reads: it selected routes on `isProvided` but ignored `kind`/`feePercent`,
so it could not have noticed a fee-free route existed.

|---------|------------|-----|
| Bot restarts every 3s | One-shot PM2 process (no internal loop) | Convert to daemon mode OR disable PM2 autorestart |
| `database is locked` | Two processes same `.session` file | Separate session files per process |
| `dispatcher.build_handler` error | Old Telethon API | Use `@client.on(events.NewMessage(chats=chat_id))` |
| Port mismatch NAT | Bot code port != NAT panel internal port | Edit bot source (dashboard-server.js), NOT Lubu.biz panel |
| External port 000 (connection refused) but internal 200 OK | Lubu gateway not forwarding the port — iptables REDIRECT alone is insufficient | Both are needed: (1) Lubu panel NAT mapping (external → internal), (2) iptables REDIRECT on VPS: `iptables -t nat -A PREROUTING -p tcp --dport <ext> -j REDIRECT --to-port <int>` (non-persistent, re-add after reboot) |
| Claim fails silently | No response logging | Log full payload + response body + parsed amount |
| PM2 dies on Hermes restart | PM2 not systemd service | `pm2 startup systemd`, `systemctl enable pm2-root`, `pm2 save` |
| Disk near full (~79%) | 9router request logs under `.next/standalone/logs/` silently grow to GBs (2.2G/1,318 files seen), plus webpack/npx/apt caches | Confirm scope with the operator first, then: `rm -rf /root/9router/.next/standalone/logs/*`, `rm -rf /root/9router/.next/cache`, `rm -rf /root/.npm/_npx`, `apt-get clean`. All safe while 9router runs. Protected dirs (hermes-agent, .hermes, .agent-browser) + full workflow in `9router-management` skill → Disk Maintenance |
| Operator asks "rapihin file / bersihin disk" (Aug 15 2026) | Disk cleanup on a VPS with many PM2 bots can delete a live app or a recovery artifact | **Confirm scope first** (operator rule: "sblmnya konfirmasi dlu ke gue"). Then: (1) `df -h` + `du -sh /root/* | sort -rh` to map; (2) `pm2 list` + `ps aux | grep <name>` to identify which folders are LIVE — never delete a PM2 app's folder; (3) `.next/standalone` (3G) is the RUNNING Next.js app — delete only `.next/cache` (safe, runtime regen), never standalone; (4) `npm cache clean --force` + `apt-get clean` (safe); (5) **file sensitif di /tmp (mnemonics/tokens/cookies/scripts) → ARSIP dulu ke `backups/sensitive-<date>/` + `chmod -R 600`, baru hapus dari /tmp** — jangan cuma `rm` (recovery artifacts often live in /tmp); (6) `pm2 list | grep online` after cleanup — every bot must still be online; (7) report before/after `df -h`. Full worked example: `crypto-airdrop-bot-architecture` → `references/nuxaris-folder-tidy-and-share.md` |
| `@uniswap/sdk-core` ESM import broken | SDK v7+ ESM entry point has broken `./addresses` import | Use CJS `require('@uniswap/sdk-core')` instead of ESM `import` |
| X HTML scrape returns 0 tweets | Wrong meta attribute order: regex expects `itemProp="articleBody" content="..."` but X renders `content="..." itemProp="articleBody"` | Use regex `content="([^"]*)"\s+itemProp="articleBody"` (content BEFORE itemProp) |
| X HTML scrape returns truncated tweet text | Using `itemProp="text"` instead of `itemProp="articleBody"` | `articleBody` includes full text with t.co URLs; `text` variant truncates |
| Blockscout search for "UniswapV2Router02" returns meme tokens | Search index includes scam tokens named after Uniswap | Search for exact verified contract name "UniswapV2Router02Robinhood" or verify each result's `is_verified` flag |
| RPC `Connection refused` on Robinhood Chain | Official RPC endpoint may block non-browser User-Agents or be temporarily down | Test with `curl -X POST` + `eth_chainId`; try Alchemy/QuickNode if they support chain 4663; do NOT proceed to live trade until RPC responds |
| `INSERT OR settings` SQL syntax error | Typo in upsert statement | Correct syntax: `INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value` |
| Bot built tapi `/start` di Telegram tidak merespons | PM2 belum di-start — bot tidak ada proses yang jalan | `pm2 start ecosystem.config.js && pm2 save` — compile ≠ running |
| Wallet address tidak tampil di panel (MONITOR mode) | `_trader = None` karena `LIVE_TRADE=0`, code hanya render wallet kalau `_trader` ada | Derive address offline: `Account.from_key(config.PRIVATE_KEY).address` — tampilkan dengan label `RPC offline` |
| Panel Telegram muncul tanpa wallet saat RPC down | `Trader.__init__()` gagal RPC `ConnectionRefusedError` → `_trader = None` → `main_menu_text()` skip wallet | (1) `bot.py`: try/except Trader init, fallback `_wallet_addr = Account.from_key(pk).address`. (2) `control_bot.register(bot, trader, _wallet_addr)`. (3) `main_menu_text()`: pakai `_wallet_addr` kalau `_trader` None |
| RPC `ConnectionRefusedError` pada Robinhood Chain | RPC resmi `rpc.mainnet.chain.robinhood.com` kadang refuse koneksi — bukan masalah kode | Monitor mode tetap jalan tanpa RPC. Jangan lanjut ke live trade sebelum RPC confirmed responsif. Gunakan RPC alternatif: `https://robinhood-rpc.publicnode.com` (terverifikasi Aug 2026). |
| `db.set()` AttributeError | DB setter function has trailing underscore | Use `db.set_(key, value)` not `db.set(key, value)` |
| `tar` archive fails with "options used after non-optional arguments" | `--exclude` flags placed after the archive path | Place all `--exclude` flags BEFORE `-czf` and the archive name |
| `zip: command not found` on VPS | `zip` package not installed | Use `tar -czf` instead of `zip -r` for packaging |
| Official RPC refuses connections but chain is alive (Dexscreener/BasedBot can read data) | Official RPC endpoint down or IP-blocking; not a code issue | Discover alternatives via `chainlist.org/chain/<chainId>` HTML scrape for RPC URLs — ethereum-lists `eip155-<id>.json` only lists the official endpoint. Test each candidate with `curl -X POST <url> -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"eth_chainId","params":[],"id":1}'` and confirm chain ID matches. |
| Panel shows MONITOR but `.env` has `LIVE_TRADE=1` | Panel reads `live_trade` from SQLite DB, not `.env`; DB still has default `"0"` | Run `db.set_('live_trade', '1')` to sync DB, then restart PM2. Both `.env` and DB must agree. |
| Agent insists launchpad is "coming soon" but user says it's deployed | Frontend `VITE_TEASER_MODE` flag is stale — the on-chain contract may already be live. When the operator says something has changed, RE-CHECK IMMEDIATELY. The contract (Blockscout logs/transactions) is the source of truth, not the frontend teaser page. | Re-fetch homepage HTML + JS bundles and diff against previous version. Look for new strings (e.g., `DEPLOYING` replacing `Coming soon`). Cross-check the launchpad contract's transaction history on Blockscout — if tokens are being created, the launchpad is LIVE regardless of what the frontend shows. |
| Token uses the official launcher/factory but may be a spoof | A permissionless launcher can create arbitrary names/symbols. Verified source, official DEX pool, and deployment through official infrastructure prove technical provenance only, not project endorsement. | Trace token `creation_transaction_hash` → inspect TX `from.hash`, `to.hash`, and `method`; require official frontend/backend appearance, official social announcement, or known team deployer before calling it authentic. See `references/launchpad-recon.md` → Token Authenticity Validation. |
| Factory address is shown as token creator | Blockscout's token `creator_address_hash` often reports the factory, hiding the initiating EOA. | Fetch the token creation transaction and use `from.hash` as the actual initiator; compare `to.hash` with the launcher and verify the full User → Launcher.multicall → Factory → Token chain. |
| Agent puts bot source/reference in `/tmp/` instead of `/root/<bot>/` | `/tmp/` is volatile — lost on reboot. User expects source in `/root/` like all other bots | When extracting, analyzing, or upgrading any bot, always work in `/root/<bot>/` — never leave production-ready source in `/tmp/`. Analysis-only reference copies are fine in `/tmp/` but the final deliverable MUST be in `/root/` |
| Cloudflare Turnstile blocks curl signup (`verification_required`/`verification_failed`); agent offloads the manual captcha solve to the operator | Reflexively concluded Turnstile is unbeatable headless and told the operator to solve it — operator: "skill lu banyak load lah yang bisa, malah nyuruh gue" | **Camoufox solves managed Turnstile headless on the VPS, no human, no captcha service.** `pip install 'camoufox[geoip]'` + `python3 -m camoufox fetch`, open the widget page, poll `[name="cf-turnstile-response"]` for the ~600-char single-use token. This CONTRADICTS the old "Puppeteer can't solve Turnstile" note — use Camoufox, not Puppeteer. Full working bot: `references/interstice-digital-turnstile-signup.md` |
| Session-bound endpoint (verify-code, progress) 401/400s via curl even with correct data, but works in the real site | Endpoint is bound to the Turnstile challenge cookie + browser session; curl/urllib carry none of it | Once a flow needs a browser-solved token, run ALL subsequent same-session POSTs via in-browser `page.evaluate(fetch(..., {credentials:'include'}))`. Mixing curl mid-flow breaks the session. OTP polling from a DIFFERENT host (temp-mail) can stay plain urllib |
| "Successful" mass-register run (HTTP 200 everywhere) credits NO referral / no observable side-effect | Hit the obvious-looking endpoint (`/api/signup`) which was only a CRM/summary beacon; the real state-mutating call was `/api/account/complete` with `promoCode` | After a no-effect success, grep the bundle for ALL `/api/*` calls, find which one carries the meaningful payload (`promoCode`/`referredBy`/`events`), and VERIFY by reading a public counter before/after — never trust the HTTP 200 alone |
| `cp -r .venv` → `ModuleNotFoundError`; Camoufox `NotInstalledGeoIPExtra` | venvs are not relocatable (baked shebangs); geoip extra missing when `geoip=True` | Recreate venv with `python3 -m venv` + reinstall (never copy); `pip install 'camoufox[geoip]'`. For sticky proxies use `http://` scheme (Camoufox rejects socks5-with-auth), loop-skip dead `NS_ERROR_PROXY_BAD_GATEWAY` sessions, and loop by SUCCESS count (`while ok<n and attempt<n*3`) so timeouts don't eat the quota |\n| Fresh tokens keep dying with `REFRESH_TOKEN_REVOKED`; even a just-provided token 401s on the next cycle | Two components (worker + dashboard) both call `/auth/refresh` on a ONE-TIME-ROTATION token → each rotation revokes the other's copy. The dashboard's 90s background refresh loop was silently killing the worker's tokens. | **Exactly ONE component may refresh a rotation token.** Make the dashboard strictly READ-ONLY: it reads persisted `accounts.json`+`state.json` (what the worker already wrote) and does ZERO network calls. Only the worker touches `/auth/refresh`. Applies to any bot whose refresh/session token rotates + revokes-on-use. See `references/thor-savethelife-google-oauth.md` → ROOT CAUSE. |\n| Dashboard shows `relogin`/expired for accounts whose token is actually fine | Dashboard was doing a LIVE refresh probe to classify status → probe rotated/consumed the token → looked expired | Classify status from PERSISTED state only: `no_token` (empty/_STALE), `relogin` (worker set `needRelogin` on real 401), `done` (all tasks done), `active`. Never live-probe just to render a badge. |\n| Token copied from browser Cookies tab arrives dead at the bot | The site's own frontend fires `/auth/refresh` on page load → the value in Application→Cookies is already the rotated/revoked one | Extract from F12 → Network tab → the `refresh` request → Response Headers → `set-cookie: refresh_token=<NEW>`; copy that freshest value and hand to the bot WITHOUT reloading. For one-time-rotation tokens this is still a race; the durable fix is the single-refresher architecture above. |
| AGENT burns a good rotation token by "verifying" it first (curl `/auth/refresh` before feeding the loader) | One-time-rotation: any refresh consumes+revokes the token. A pre-probe eats the single use, then the real ingestion path sees only the revoked husk and reports 401 → a perfectly good token looks dead | NEVER pre-probe a one-time-rotation token. Feed the raw token straight into the ONE allowed ingestion path (`load-tokens.js`), which does the single refresh + persists the rotation. Verification = reading the loader's ✅/❌, not an independent curl. Honest apology if burned: "I over-probed it," not "your token was bad." See `references/thor-savethelife-google-oauth.md` |
| Worker still churns rotation tokens every cycle even with single-refresher | Worker calls `/auth/refresh` on every loop → each call rotates the token (fine for correctness, but high churn + fragile) | Cache the accessToken: `ensureToken()` tries `GET /me/profile` with the cached accessToken FIRST; only refresh when that Bearer is dead. AccessToken lives hours, so `/auth/refresh` fires ~once/hours not once/minutes. Persist `accessToken` in accounts.json for cross-restart cache. |

---

| Agent tells the operator "the API doesn't provide rank/streak/leaderboard" after guessing paths | Blind-probing plausible names (`/me/rank`, `/leaderboard`, `/me/level`) returned 404 → wrong conclusion. The features existed at `/me/ranking` and `/me/attendance/streak` all along. | **404 on a GUESSED path proves nothing.** Before declaring a capability absent, get the real path from a working client (another operator's bot, the site's own JS bundle, a browser Network capture). Only then report "not available". See `references/thor-savethelife-worker-endpoints.md` §1 |
| Operator: "gak ada refresh di network jangan ngawur lu ah" | Agent dictated a DevTools UI path (Network → `refresh` request → Response Headers) it had never verified on that site; on a plain page load no such request appears | Describe only UI paths you have evidence for. For cookie/session extraction the reliable path is `F12 → Application → Storage → Cookies → <origin> → <cookie> → Value`. Offer other paths as fallbacks, not as the confident primary instruction |
| A batch of freshly-captured rotation tokens all arrive dead, but 1–2 captured-and-sent immediately work | Site's own frontend rotates the token on page load / periodically; while the operator logs into accounts 3..12, tokens 1..2 already died | Capture and hand over ONE account at a time; ingest immediately (worker stopped); confirm ✅ before moving to the next account. Also length-check (THOR = exactly 128 hex; 127 = truncated paste) and validate-before-persist so a 401 never overwrites a stored token |
| Agent declares a bot's cookies/tokens "expired" after an ad-hoc `curl` probe → 401, but the running bot works fine and the operator insists they're valid | The manual `curl` used a DIFFERENT cookie/header format than the bot (wrong cookie name, missing origin/referer/UA, wrong header assembly) → server 401 is a probe artifact, NOT an expired session. Operator was right: "harusnya gak mungkin expired, lu-nya salah kali" | To validate a session, USE THE BOT'S OWN request builder — write a tiny `node -e`/script that `require()`s the bot's `lib.js` and calls `lib.session(cookie)`/`lib.points(cookie)`, so the probe is byte-identical to production. Never hand-assemble a curl header set and trust its 401. When 11/11 came back 200 via lib.js, the real cause was a server-side `faucet HTTP 500` + points naik-nya dari AGP (aktif=0), not cookies. Write the probe to a `.js` file (heredoc `node -e` with `\n` escapes breaks) |
| THOR (savethelife.io) email-verify never arrives, tested across MULTIPLE temp-mail providers (tmail.exty.me AND mail.tm) — server returns `resend-verification {success:true}` but inbox stays empty forever | THOR blocks disposable-email domains at the MAIL-SERVER (MX) level — signup with a tempmail is ALLOWED (account row created) but the verification mail is silently dropped, so the account never activates. Confirmed dead-end across 2 independent providers Aug 2026 (not a fluke of one provider). `resend-verification` HTTP 200 is a lie — it queued a mail that gets rejected downstream | Do NOT keep trying more tempmail providers (wasted ~3min each with the 60s resend rate-limit). THOR email path = dead for disposables. Working alternatives: (1) Google OAuth (emailVerified:true instantly, see `references/thor-savethelife-google-oauth.md`), or (2) own domain + Cloudflare Email Routing catch-all (real domain, not blocked). Reserve `resend-verification` respects a 1-min rate-limit (429 `1분 후 다시 시도`) |
| PM2 Config Template (ecosystem.config.js)

```javascript
{
  name: 'bot-name',
  script: 'bot.js',
  cwd: '/root/bot-folder',
  interpreter: '/usr/bin/python3.10',
  autorestart: true,
  watch: false,
  max_restarts: 10,
  min_uptime: '30s',
  env: {
    PYTHONUNBUFFERED: '1',
    PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
  },
  error_file: '/root/bot-folder/pm2-error.log',
  out_file: '/root/bot-folder/pm2-out.log',
  log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
  merge_logs: true,
  kill_timeout: 10000
}
```

---

### Robinhood Chain (ID 4663) — Verified Router Addresses

**Always verify via Blockscout before using in production.** Chain registry: `https://raw.githubusercontent.com/ethereum-lists/chains/master/_data/chains/eip155-4663.json`

| Contract | Address | Blockscout Name | Verified |
|----------|---------|-----------------|----------|
| SwapRouter02 (V3) | `0xCaf681a66D020601342297493863E78C959E5cb2` | SwapRouter02 | ✅ |
| UniswapV2Router02Robinhood | `0x07E9002B1549bE8E5A4f94AD0c9CA586Cf7078a6` | UniswapV2Router02Robinhood | ✅ |
| WETH9 | Derived at runtime via `router3.functions.WETH9().call()` | — | ✅ |

Verification steps performed Aug 2026:
1. `curl https://robinhoodchain.blockscout.com/api/v2/addresses/<addr>` → check `is_contract: true`, `is_verified: true`, `name` matches
2. `node -e "require('@uniswap/sdk-core').CHAIN_TO_ADDRESSES_MAP[4663]"` → cross-check `swapRouter02Address` (V2 not in SDK)
3. Blockscout search `q=UniswapV2Router02Robinhood` → 1 verified result (many scam tokens named "UniswapV2Router02" exist, check `is_verified`)

**UniswapV2Router02Robinhood** was found via Blockscout search — the SDK does NOT include V2 router for chain 4663. Multiple scam tokens are named "UniswapV2Router02" — only the one named "UniswapV2Router02Robinhood" at `0x07E9...` is the real verified contract.
- `references/askardex-claim-api.md` - Askardex gift claim endpoint, payload, response format
- `references/telethon-session-isolation.md` - Multi-process session handling patterns
- `references/pm2-systemd-persistence.md` - PM2 + systemd setup for VPS survival
- `references/nat-port-mapping.md` - Lubu.biz NAT panel internal <-> external port mappings (updated 2026-08-04 with 9router, verified active bots, free ports for reuse)
- `references/nextjs-pm2-deployment.md` - Next.js (App Router) PM2 standalone deployment on VPS with Lubu.biz NAT: dual URL pattern, NEXT_PUBLIC_* rebuild requirement, hard reset ritual, NAT panel port mappings
- `references/clockin-sniper-runtime.md` - startup verification, wallet address display while RPC is offline, and live-trade readiness gates
- `references/orbition-network-bot-pattern.md` — Orbition Network: API-based airdrop with quests, mining, referral; JWT token management (8h TTL), proactive refresh, dashboard with manual token update & force refresh
- `references/launchpad-recon.md` - static pre-launch launchpad reconnaissance: JS/env/API/DNS analysis, endpoint probing, fake-token identification, and on-chain launchpad contract analysis (verify contract, extract launched tokens from event logs, extract source/ABI, monitor live launches)
- `references/pools-trade-recon.md` - pools.trade (Uniswap Pools) launchpad investigation: token authenticity ambiguity, permissionless launcher caveats, frontend/backend state divergence, validation methodology, pitfalls
- `references/full-agent-backup.md` - full Hermes agent + bot project backup workflow: use `zip` NOT `tar` for Windows compatibility, discover all PM2 bot dirs via `pm2 jlist`, exclude runtime artifacts (node_modules/venv/.next), create single archive with skills + memory + persona + config + bot source code
- `references/nuxaris-dashboard-data-safety.md` - dashboard data-loss and exposure incidents: `saveX()` wiping registered.json to `[]` (guard: never overwrite non-empty disk data with empty in-memory state), `express.static(__dirname)` leaking secrets through a public tunnel (fix: serve only HTML), Cloudflare quick-tunnel for provider-blocked inbound ports, per-account summary + token recovery boundary
- `references/nuxaris-solana-wallet-and-pm2.md` - per-account Solana keypairs (`@solana/web3.js`, `config/solana-wallets.json` 0600 + .gitignore), destinationAddress fix for CC→SOL (Solana address, not partyId), `solanaFeeUsd` ledger, per-account pause/resume (dashboard buttons + `POST /api/pause-account` + mainLoop skip), PM2 `nuxaris-dash` gateway-restart survival
- `references/nuxaris-live-feature-verification.md` - proving a dashboard feature is live not decorative (code-path trace + config flags + pass/reject live demo), all-in-to-all-in CC↔SOL loop (no stuck SOL), quest math ($1000 weekly = $200/day), verification-sweep persistence/field-name gotchas (questProgress/feeStore key names, in-memory vs persisted stores)
- `references/nuxaris-rotation-scheduler.md` - Fase 2: per-account quest tracker (questStateByAccount, recordQuestSwap(username,...)), transferCC (wallet/send prepare→sign→execute, receiverPartyId), rotation scheduler (config.rotation.order, rotationAccounts() skips paused/breaker, rotationActiveAccount, rotateToNextAccount), verified pause-skip behavior, premium-badge-429-after-restart not-a-bug, dashboard Rotasi Scheduler card
- `references/nuxaris-solana-erc20-flow.md` - SOL↔CC routes MUST use `/order/erc20` not `/order/canton` (400 proof), deposit-address model for SOL→CC (walletAddress in response, sendSolanaSol on-chain, premiumApplied $0), auto-detect saldo matrix, sendSolanaSol/getSolanaKeypair implementation, gotchas
- `references/discord-gateway-sniper.md` - Discord Gateway invite-code/signal sniper: ws gateway essentials (intents, heartbeat, reconnect), REST user-vs-bot token auth (401 symptom when prefix wrong), history backfill + dedup, folder separation, Nuxaris register rate-limit/429 handling, Telegram OTP-relay bot, dynamic email pool, inline-keyboard buttons, rebranding rule (user-facing strings only)
- `references/rialo-playground-faucet-farming.md` - Rialo Playground (playground.rialo.io) faucet farming + AGP betting: auth is the NextAuth session COOKIE forwarded directly to api.playground.rialo.io (NOT Bearer JWT — earlier recon was wrong); faucet ≠ points (points come from AGP betting at api.agp.onlatch.com via pg_token from /api/return-token redirect); httpOnly cookie can't be read by JS (manual Application/Network tab extraction only); proven bot arch (sentinel.js faucetLoop + auto-bet, lib.js 3-API client), deploy checklist. ⚠️ CORRECTION (Aug 24 2026): the "NO cooldown, spam 15s" claim is WRONG — faucet IS rate-limited (x-ratelimit-limit=5, ~5 claims/hour/account; spamming escalates retry-after to ~52min). Honor per-account cooldown off retry-after. See cookie-farming-and-nextjs-recon.md §3.
- `references/cookie-farming-and-nextjs-recon.md` - GENERAL patterns for cookie/email-password farming apps (Rialo, THOR/savethelife.io): extract API base+endpoints from a Next.js bundle without a browser, auth-model automatability table, raw-cookie ingestion regex, rate-limit reverse-engineering (read x-ratelimit-*/retry-after, per-account cooldown daemon, faucet≠airdrop-points), slow-upstream dashboard pattern (background refresh + concurrency limit + PREV stale cache, hairpin-NAT 000 caveat). THOR API base = https://thor.savethelife.io/api, email+password auth (/auth/signup→verify-email→login), password rule 8+/1upper/1digit\n- `references/thor-savethelife-recon.md` - THOR (thor.savethelife.io) detailed recon: full auth + mission + referral endpoint map, mission types (INSTANT/CLICK_DELAYED/PROOF_REQUIRED, 9 missions ≈21k credits), the EMAIL_NOT_VERIFIED gate blocker (signup emailSent:false, verify email never arrived to disposable inbox), and the tmail.exty.me disposable-inbox API. ⚠️ EMAIL GATE NOW RESOLVED (Aug 24 2026) — see `references/thor-savethelife-google-oauth.md`.\n- `references/thor-savethelife-google-oauth.md` - THOR email-verify BYPASS via Google OAuth (VERIFIED WORKING): signup email is broken (emailSent:false even to Gmail; verify-email token can't be brute-forced), but a Google-OAuth login returns emailVerified:true. Operator does Google login in-browser → hands over the `refresh_token` cookie → bot `POST /auth/refresh` gets accessToken for ~30d. Verified per-account flow: refresh → `/referrals/apply {code}` (owner +500, new acct +1000) → `/me/attendance` (+500/day) → claim INSTANT/CLICK missions. Pitfall: accessToken TRUNCATES to ~13 chars if echoed through shell inline — write curl output to a file and extract with python.\n- `references/rialo-playground-faucet-agp.md` - Rialo Playground faucet + AGP bot: cookie auth (not Bearer), faucet rate-limit truth (5/hour/account, honor retry-after — spam is useless), faucet≠points, slow-API dashboard pattern (background cache + concurrency-3 + PREV stale-retain), templatemo theme-swap workflow.\n- `references/thor-savethelife-worker-endpoints.md` - **THOR VERIFIED endpoint map** (`/me/profile` NOT `/me`, `/me/ranking` → myRank, `/me/attendance/streak`, `/me/credits/summary.byType`, `/me/referrals/stats`), the `ensureToken` accessToken-cache pattern that stops rotation churn, `getSetCookie()` capture, dynamic mission loop, one-time-rotation token INGESTION DISCIPLINE (never pre-probe, stop worker first, capture one account at a time, validate-before-persist, 128-hex length check), read-only+masked dashboard conventions, and the checklist for adopting another operator's bot logic without their dashboard/data.
- `references/tmail-exty-tempmail-api.md` - tmail.exty.me lifetime temp-mail API (captcha-off inbox create + message poll) for auto email verification; pitfall: some targets silent-drop disposable-domain mail (THOR did → dead end, fall back to OAuth).
- `references/telegram-miniapp-math-challenge.md` - Telegram Mini-App (initData auth) bot blocked by a SERVER-SIDE math challenge before the mutating action (ATF Miner `start_mine` → "Please solve the security question"). Account-age dependent (old accts skip it, new accts always hit it — don't dismiss the error because a friend's run was clean). Fix = SOLVE not bypass: `get_math_challenge {scope}` → eval sanitized arithmetic string → merge `{math_challenge_id, math_answer}` into `start_mine`. Includes solveMath (sanitized Function, not raw eval), full ATF endpoint map, and two NON-bot cacat to report honestly (social tasks = manual_review; referral/team = TON Connect, needs real TON wallet). Honesty rule: "code fixed & logic proven, server test pending" when no initData to verify live.
- `references/ton-connect-wallet-and-math-challenge.md` - RESOLVES the TON Connect open item from telegram-miniapp-math-challenge.md — WORKING implementation (ATF Miner, Aug 2026). Auto-generate + connect a TON wallet to unlock referral/team-wallet claims: `get_wallet_proof_payload` → build `ton-proof-item-v2` ed25519 signature (message = "ton-proof-item-v2/"++workchain(4B BE)++addrHash(32B)++domainLen(4B LE)++domain++ts(8B LE)++payload; signInput = 0xffff++"ton-connect"++sha256(message); sig = ed25519_sign(sha256(signInput)), 88-char base64) → `sync_wallet {wallet, public_key, wallet_state_init, network:-239, proof}`. Uses @ton/crypto+@ton/ton+@ton/core (WalletContractV4, non-bounceable UQ address, base64 state_init for non-deployed wallet), AES-256-GCM encrypted seed per tg_id (reuse=same address). Also carries the math-challenge solver + friend-share convention (casual CATATAN-FIX.md not stiff CHANGELOG; strip original author). Overlaps telegram-miniapp-math-challenge.md on the math half — curator may merge.
- `references/interstice-digital-signup-recon.md` - Interstice Digital (intersticedigital.io, Canton Network, ref `OPERATOR-W2EARN`) 4-step signup endpoint map (`/api/signup/send-code|verify-code|check-username|signup`); ref captured from `?ref=` query param + honeypot `website` field. Recon method for Next.js signup pages (chunk grep for `/api/` + fetch bodies, junk-POST probe to classify 400 verification_required vs invalid_or_expired vs 200). ⚠️ SUPERSEDED (Aug 24 2026): the "auto-register BLOCKED by Turnstile" verdict was WRONG — Turnstile IS solvable headless on the VPS with Camoufox, and tmail.exty.me DOES deliver Interstice's OTP (<3s). See `references/turnstile-camoufox-solve.md` for the working solve + verified send-code 200. Only `verify-code` remains open (likely session-bound).
- `references/provider-rule-change-cost-audit-and-endpoint-watcher.md` - **KELAS: provider ubah aturan program di tengah jalan** (biaya on-chain dipindah ke user, ID quest ganti, hari reset pindah, janji "jalur baru minggu depan"). Checklist audit 6 titik: (1) fee FLAT vs persen — fee flat MEMBALIK strategi sizing, cap/random yang mengecilkan order jadi merugikan; (2) reserve wajib >= 1 transaksi (buffer 3x fee) atau all-in bikin dana nyangkut; (3) **arah transaksi yang MENAMBAH aset JUGA kena fee** — titik paling sering kelewat, saldo nol = semua arah gagal termasuk yang mengisi ulang; (4) fee on-chain biasanya TIDAK ada di `quote.fees` → wajib kategori ledger manual atau P&L bohong; (5) model "1 modal muter ke N akun" MATI kalau tiap akun wajib punya saldo fee sendiri — hitung biaya per akun/hari; (6) hari reset jangan hardcode, sumber kebenaran = field `weekStartsAt`/`weekResetsAt` API bukan announcement. Plus: rumus **harga poin vs nilai poin** (`potCc / projectedWeekPoints` vs biaya per aksi) untuk menilai farming secara berbasis data; pola **watcher endpoint publik** (snapshot + diff katalog rute/quest) dengan PITFALL memisahkan field struktural dari field harga real-time (tanpa toleransi 10%, watcher spam tiap cek dan operator berhenti percaya); pola probe read-only sebelum menyalakan bot.
- `references/interstice-gmail-register-and-auth-migration.md` - **UPDATE Aug 31 2026 yang membatalkan sebagian ref Interstice lain.** (1) LOGIN pindah ke `/api/auth/request-code|verify-code` — `/api/signup/*` bukan jalur login lagi; domain wajib `www.` (307 redirect); request-code tanpa captchaToken → `{"ok":false,"code":"captcha"}`. (2) `role_select` WAJIB `revision` = **STRING UUID** (int → 400 `invalid_role_revision`) + `queuedAt` int ms; `product_pick` tidak butuh — ini sebab task role_select selalu gagal di 151 akun lama. (3) ADA **5 task**, tapi cuma **3 yang auto-credit** (`role_select`, `product_pick`, `attestation_kyc`); `follow_x` + `share_x` balas 200 TAPI masuk **PENDING** (+2.500 masing-masing, badge `border-dashed` = "X post/follow verification") — **RETRY TERBUKTI NOL EFEK** (4 akun ditembak ulang → poin 41.500 → 41.500), butuh akun X asli. Klaim awal "kelimanya auto-approve" SALAH, sudah dikoreksi di §3 + §10. (4) Register pakai Gmail = 2 tahap dengan `storage_state` dipersist ke disk (verify-code diikat ke sesi send-code). (5) Deteksi akun lama vs baru: `existing != null` + `signedIn:false` → bukan referral baru, dan backfill task ke akun itu 401. (6) Backfill task tanpa daftar ulang via storage_state (3 akun 1/5 → 5/5). (7) Bukti: ref operator-mbg2026 29.000 → 41.500 poin + 15.000 pending. (8) Anomali BELUM terpecahkan: akun referrer lama `{"ok":true}` tanpa `message` + OTP tak sampai — jangan sebut "banned" tanpa bukti; kehadiran `message` bukan indikator akun ada (email karangan juga dapat). (9) §10 = pelajaran kelas **HTTP 200 ≠ poin masuk**, verifikasi wajib pakai delta counter.
- `references/turnstile-camoufox-solve.md` - **Solve Cloudflare Turnstile headless ON THE VPS with Camoufox** — do NOT reflexively offload the manual solve to the operator (operator: "skill lu banyak load lah yang bisa, malah nyuruh gue"). Install `camoufox[geoip]` in a venv + `python3 -m camoufox fetch`, open the widget page headless, poll `[name="cf-turnstile-response"]` for the ~600-char single-use token (~5min TTL), feed it to the API in the SAME run. Includes verified Interstice signup recon, tmail-delivers-for-Interstice confirmation, and the OPEN session-bound `verify-code` issue (send-code + verify-code likely must share one browser context — verify ONE full account before building a mass-register bot).
- `references/kora-so-canton-dex-recon.md` - Kora (kora.so) private DEX on **Canton Network** recon: React/Vite SPA + **Privy** embedded-wallet auth (bot blocker — not simple refresh_token), 5 API microservices (`{auth,node,rfq,spot,rewards}.api.prod.kora.so`), PUBLIC `/public/leaderboard` (rank by volumeTraded+transactions) vs auth-gated `/internal/dashboard/rewards*`; weekly-epoch rewards (pool grows 30K→40K→50K CC+Points, W5 Aug20-27), 4 pillars incl. **CC reward CAPPED at fees paid** (farming ≠ free volume — model ROI first). Recon = deobfuscate the Vite `index-*.js` + per-screen chunk (`RewardsPage-*.js`) + inline i18n; probe each service `/public/*` unauth to split 200/403/404.
- `references/turnstile-camoufox-inbrowser-register.md` - **CLASS-LEVEL generalized** Turnstile-gated mass-registration pattern (reusable for ANY site, not just Interstice): Camoufox headless solve + in-browser-fetch (all gated POSTs via page.evaluate w/ credentials:'include', curl fails with invalid_or_expired), read-the-bundle referral attribution + verify via public counter delta, proxy integration (HTTP scheme only — SOCKS5-auth unsupported, auto-skip NS_ERROR_PROXY_BAD_GATEWAY), loop-by-SUCCESS-count, venv-not-relocatable, Camoufox ~2GB RAM is normal, share-package hygiene. Consolidates the durable lessons; the two files below are the Interstice-specific instances.
- `references/interstice-digital-turnstile-signup.md` - **RESOLVES the open items** from turnstile-camoufox-solve.md + interstice-digital-signup-recon.md. Interstice full working signup bot (`/root/interstice-bot/`, register.py + Camoufox venv). 3 breakthroughs: (1) Camoufox solves Turnstile headless (curl can't); (2) session-bound endpoints (verify-code) MUST use in-browser `page.evaluate` fetch w/ `credentials:'include'` — this FIXED the `verify-code invalid_or_expired` that was previously open; (3) REAL referral attribution = `POST /api/account/complete {promoCode:"<REF-UPPERCASE>"}`, NOT `/api/signup` (decoy) — verified referrer 24k→26.5k. Username style hewan+nama-luar no-angka. NOTE: overlaps turnstile-camoufox-solve.md + interstice-digital-signup-recon.md — curator may consolidate the three Interstice/Turnstile refs.
- `references/sweep-finance-points-and-socketio-game.md` - Sweep Finance (sweep.finance) points airdrop + bot at `/root/sweep-bot/`. Recon a Next.js App Router SPA with ZERO browser: the numbered chunks contain an **openapi-codegen API client**, so grepping `method:"POST",url:"/…"` yields the FULL endpoint map incl. header names (`h-captcha-response`) and documented error codes. PUBLIC `/airdrop/tasks` + `/airdrop/leaderboard` hand you the whole economy before you own an account (31 tasks / 129.4k pts / 31,758 participants). Fire-then-verify claim (`POST /airdrop/tasks/{key}/claim` + ~9s server verify, status enum PENDING|REJECTED|APPROVED). **AES-GCM-encrypted Socket.IO game**: `emit("start") → secure_key` → per-event `{iv,data,tag}` + seq; client OWNS progress by reporting `pipe`, so it's botable — pace off in-bundle physics (`pipeSpawnInterval 1650`). Register is hCaptcha-gated (sitekey in bundle) but `/auth/login` is not → register once manually, automate over login. Includes the `test-public.js` no-credential evidence pattern and an explicit verified-vs-untested boundary.
- `references/software-webauthn-authenticator-node.md` - **Passkey tanpa browser/CDP — pakai ini kalau target auth-nya WebAuthn-only (Lattice, Edel Runway).** Refleks lama = Chrome + CDP Virtual Authenticator; SKIP itu. Authenticator WebAuthn penuh = ~120 baris `node:crypto`: keypair P-256, CBOR `attestationObject` (`fmt:'none'`), `authenticatorData` = `sha256(rpId) ‖ flags ‖ signCount ‖ [aaguid ‖ credIdLen ‖ credId ‖ COSE_Key]` (flags `0x45` create / `0x05` get), login = `sign('sha256', authData ‖ sha256(clientDataJSON), {dsaEncoding:'der'})`. Unggul dari CDP: **private key MILIK KITA** — exportable, re-login headless tanpa batas, nol proses browser. Isi: byte layout lengkap + COSE_Key map, pitfall Node crypto (secp256k1 *compressed* harus dirakit manual dari JWK `prefix = y_last%2==0 ? 0x02 : 0x03`; AES-GCM WebCrypto = `ct‖tag`; Ed25519 `sign(null,...)`), 6 kelas test offline WAJIB (puncaknya `crypto.verify` signature `get()` sendiri = bukti matematis sebelum nyentuh API), skema simpan 3-file chmod 600, **trik ambil schema server: POST `{}` → error 400 memuntahkan FULL JSON Schema** (huma/Go/FastAPI). **AKUN ASLI BERHASIL Sep 1 2026** — §9–§12 dari eksekusi live: (§9) private key yang dienkripsi WAJIB **raw scalar 32B**, bukan PKCS8 DER (`must be 48 bytes (32-byte key + 16-byte GCM tag)` — aritmetika byte di pesan error = hadiah; tapi field bernama `...Pkcs8` tetap PKCS8, ikuti nama field); (§10) header **`X-Canton-Wallet-Client-Version`** wajib atau SEMUA `/api/v1/*` 401 walau Bearer valid — token hidup + 401 merata = bukan masalah auth, baca `onRequest` interceptor di bundle; (§11) party binding Canton 3 langkah (topology/generate → Ed25519-sign `multiHash` → topology/submit) + **WAJIB login ulang** setelah bind (token pre-bind tak punya `party_id`); `/auth/me` boleh tetap 401 dan itu bukan blocker (partyId dari `/wallet/parties`); (§12) aturan operator: `partyId: null` = belum selesai.
- `references/lattice-cash-canton-wallet-recon.md` - Lattice (app.lattice.cash), Canton mainnet wallet: WebAuthn passkey-only auth (login/begin|finish, register/begin|finish at /api/v1/auth), invite-code gate (invites/status public → required:true, invites/validate, invites/code w/ maxUses), rewards events/epochs auth-gated (tasks coming soon), faucet disabled on mainnet, SvelteKit recon technique (route→node map in entry_app.js, node chunk extraction, Bo= API prefix), full endpoint table. **UPDATED Aug 31 2026**: blocker passkey TERPECAHKAN via software authenticator (lihat ref di atas); schema `register/finish` VERIFIED (11 field crypto, secp256k1 compressed 33B, PBKDF2 600k, passwordSalt 32B); TIDAK ADA mnemonic (recovery = passkey+password saja, beda dari Nuxaris/Rocky/Grofty); `register/cancel` WAJIB dipanggil kalau finish gagal. **EKSEKUSI LIVE BERHASIL Sep 1 2026** — akun asli + party ke-bind, plus 3 hal wajib yang tak terlihat di recon: (1) `masterEncryptedSigningKey` = enkripsi **raw scalar 32B** bukan PKCS8 (ct 48B), sementara field `...Pkcs8` tetap PKCS8 (ct 64B) — ikuti nama field; (2) header **`X-Canton-Wallet-Client-Version: 0.0.106`** wajib di semua `/api/v1/*` atau 401 merata walau Bearer valid; (3) party binding topology/generate→sign→submit + **WAJIB relogin** (token pre-bind tak punya `party_id`, `/wallet/assets` tetap 401). Tabel status endpoint sesudah rantai lengkap + koreksi: `/auth/me` tetap 401 di alur pure-API dan itu BUKAN blocker (partyId dari `/wallet/parties`, refresh dari `login/finish`).
- `references/otp-login-walls-and-generic-responses.md` - Email-OTP / magic-code login walls, two durable lessons (Interstice, Aug 31 2026). (1) **"can't log in anymore" = MOVED endpoints, not a ban**: apex host 307→`www`, `/api/signup/*` → `/api/auth/{request,verify}-code`, `/login` → `/signin`; re-recon from a freshly downloaded bundle (Turbopack path `/_next/static/immutable/chunks/`), grep `"/api/…"` + Turnstile sitekey, and use the POST-`{}` error discriminator to map live endpoints cheaply. (2) **Two-stage Camoufox OTP tool** (`send` then `verify` as separate invocations so the human can read their inbox without holding a prompt open): solve Turnstile → `request-code` via in-browser fetch → `storage_state` persist → relaunch with that state → `verify-code` → snapshot `/api/account/progress` to a 0600 session file. (3) **The generic-response trap**: never infer account existence from body shape — add a known-negative control probe first. Also: `VENV=./.venv/bin/python3 && $VENV script.py` when a leading `./.venv/...` trips the shell wrapper.
- `references/rewards-program-viability-recon.md` - **Go/no-go triage for a NEW airdrop/points site, BEFORE writing any bot.** Step 1: is the program implemented or a landing-page tagline (bundle grep for reward/point/epoch endpoints + routes; BIP39-wordlist false positive) — worked negative: Trade.Fast/canton.exchange advertises "Liquidity Rewards" but ships only AMM settler endpoints → skip. Step 2: probe PUBLIC unauth endpoints (`/airdrop/tasks`, `/airdrop/leaderboard`) to get the full economy free — worked positive: Sweep Finance (api.sweep.finance) 31 tasks / 129.4k pts one-time / invite ladder to 50k / `chat_message` 20pts per 0.5h / flappy game streaks, `total_participants: 31685`, email+password auth (scriptable) but `POST /auth/register` → 403 "Bot verification required". Step 3: classify signal shape (complete code = listener swap; fill-in-the-blank riddle = needs solving + unknown submit endpoint, e.g. Selay `SELAY-____-7B9F`). Reporting rule: verified vs inferred vs unresolved; never upgrade a tagline into "this pays rewards".
- `references/api-error-responses-as-schema-source.md` - **Read the API's OWN 400s — the schema is usually IN the error.** (1) OpenAPI backends dump the FULL JSON Schema on a junk POST: Lattice `register/finish` `{}` → all 11 crypto fields w/ descriptions + byte hints; `{"username":"ab"}` → `minLength 4, maxLength 15`. Do this FIRST on any RFC7807/`#/components/schemas/` API — one junk POST per endpoint beats an hour of bundle grepping. (2) A named `reason` is a SEARCH KEY: Interstice `invalid_role_revision` → grep bundle for `revision` → validator says `"string"!=typeof r.revision` → generator is `crypto.randomUUID()`, so `revision` is a UUID string not a counter. Mirror the client's generator; don't invent a plausible value. (3) Log sibling sub-actions separately — `role_select` failing while `product_pick` passed on the same endpoint is what localized the bug (an aggregate boolean hid it for 151 accounts). (4) Counter-example on over-reading: a 3-sample probe where the "different" body could NOT be explained — state the raw observation, label hypothesis vs fact, and never compare bodies across different endpoints.
- `references/turnstile-gmail-two-stage-operator-otp.md` - **Turnstile-gated signup/login dengan mailbox ASLI (Gmail) — OTP direlai operator.** Gmail tidak punya inbox API → flow wajib 2 tahap, dan split naif gagal karena endpoint terikat sesi browser yang menyelesaikan challenge. Fix: `storage_state` setelah tahap 1 + `new_context(storage_state=...)` di tahap 2. Isi: bentuk CLI `send`/`finish`, peta `pending-<x>.json`, ritme 1 akun sekaligus, tabel drift nama field `turnstileToken` vs `captchaToken`.