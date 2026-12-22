# Discord Gateway Sniper (invite-code / signal monitor)

Built to snipe Nuxaris FCFS invite-code drops from a Discord channel. Reusable for any
signal source that drops codes/CAs/keywords in a Discord channel.

## Architecture
- **REST history scan on startup** (catches codes already dropped):
  `GET /api/v10/channels/{channelId}/messages?limit=N`
- **Gateway websocket for real-time MESSAGE_CREATE** (no polling):
  `wss://gateway.discord.gg/?v=10&encoding=json`
- **On code match**: persist to `results/sniped-codes.json` (dedup by code) → spawn action,
  e.g. `node register.js register <username> <email> <code>` in the main bot's cwd.

## Gateway essentials
- Install: `npm install ws`
- IDENTIFY (op 2) payload: `{ token, intents, properties: { os, browser, device } }`
- `intents: 33280` = GUILD_MESSAGES (1<<9 = 512) + MESSAGE_CONTENT (1<<15 = 32768)
- op 10 Hello → send heartbeat (op 1) every `heartbeat_interval`
- op 0 Dispatch; handle `READY` (confirm login) and `MESSAGE_CREATE` (the event to act on)
- op 7 Reconnect / op 9 Invalid Session / ws close → reconnect with exponential backoff (cap ~15s)
- ws needs `Origin: https://discord.com` + a browser-ish `User-Agent`, else connection refused.

## CRITICAL: user token vs bot token REST auth
- Gateway IDENTIFY sends the token **raw** either way — Gateway login works for both.
- REST auth header differs:
  - **bot token** → `Authorization: Bot <token>`
  - **user token** → `Authorization: <token>` (NO `Bot ` prefix!)
- Symptom: Gateway connects + READY fine, but REST history scan returns `401 Unauthorized`.
  Cause: user token sent with `Bot ` prefix. Fix: `"tokenType": "user"` and omit the prefix.

## Pitfalls
- **Old codes re-fire on history scan** → register spawns 400 "already used" / 429 spam.
  Dedup by code in the results JSON before acting.
- **Nuxaris auth rate-limit**: after ~10 fast register tries server returns HTTP 429
  ("Too many requests"). 429 ≠ code invalid — stop, wait minutes for cooldown, retry.
  All 400 "Invite code already used" = genuinely consumed single-use codes.
- **Discord user-token automation violates ToS** (ban risk); bot tokens need server invite
  + intents. Operator's call — flag it, don't moralize.
- Store token config `chmod 600`; env may mask printed tokens → persist to file immediately,
  print only `[SAVED]`/length status.
- **Folder separation**: the sniper lives in its OWN top-level folder (`/root/discord-sniper/`),
  never inside the main bot project. It reaches the main bot's register.js via absolute path
  (`cwd: '/root/nuxaris-bot'` in `spawn`).

## Config shape (sniper-config.json)
```json
{
  "token": "…",
  "tokenType": "user",          // "bot" or "user" — changes REST auth prefix
  "channels": ["1536043724369305620"],
  "codeRegex": "\\\\b[A-Z0-9]{10}\\\\b",
  "scanLimit": 20,
  "intents": 33280,
  "telegramToken": "…",         // OTP relay bot
  "telegramChatId": "1385832342"
}
```

## Telegram OTP-relay bot (auto-create on code hit)

Once a code registers successfully, the OTP goes to email. The operator's preferred
flow is a **Telegram relay** so they never touch the VPS: sniper → Telegram notif →
operator replies with email → bot asks for OTP → operator sends OTP → bot runs the
verify+wallet flow → saves account. (Full discussion BEFORE building this — the operator
wanted the register logic MERGED into the sniper folder, not spawned.)

- **Files**: `telegram-bot.js` (long-poll `getUpdates`) + `nuxaris-register.js` (register
  logic copied from the main bot's `register.js` — do NOT modify the original; keep it
  intact for manual use). Results go to the sniper folder's `results/accounts.json` +
  `results/pending.json`, NOT the swap bot's registered.json.
- **Results isolation (operator rule)**: accounts created by the sniper stay in the
  sniper folder. Do NOT merge them into the main swap bot's data until the operator
  explicitly asks — "yang penting hasil semua datanya aman dulu berhasil register
  perkara nanti gue mau masukin ke dalam bot swap belakangan".
- **Long-polling**: `POST getUpdates?offset=<last+1>&timeout=30`; advance `offset` per
  update; `409 Conflict` on getUpdates = another instance already polling (only one
  allowed per bot token). Auto-save chat id from first incoming message into config.
- **Conversation flow**: incoming message → email regex match → find in `pending.json`
  → reply "kirim OTP"; bare 4-8 digit message → treat as OTP for the newest pending
  entry → run verify+wallet → Telegram notif with partyId + canton status.
- **Email pool is DYNAMIC (operator's later decision — NO hardcoding)**: the operator
  types emails into the Telegram bot and they are stored in `results/emails.json`
  (`addEmail`/`loadEmails`/`removeEmail` in nuxaris-register.js). Commands: bare email
  text = add; `/emails` = list; `/hapus <email>` = remove; `/username <email>` = preview.
  The sniper picks the FIRST unused email from this pool (skips emails already in
  `accounts.json` = used, or `pending.json` = awaiting OTP). Emails must be banked
  ("tabung") BEFORE a code drops — FCFS is won in milliseconds, so the bot cannot wait
  for the operator to type an email at drop time.
- **Auto-clean email pool on success (operator rule: "biar gak numpuk")**: the moment a
  code registers successfully (`stepRegister` returns without throwing), REMOVE the used
  email from the pool with `removeEmail(email)`. Do not just mark it `used` in the panel —
  the operator explicitly wants used emails gone from the list. Pending verification is
  safe because `pending.json` (not the pool) is what binds email → OTP → verify. Failures
  (400/429/other) leave the email in the pool so it can be retried on the next valid code.
- **Username generation — FULLY RANDOM two-word human name (operator's FINAL preference,
  Aug 14 2026)**: do NOT derive from the email local-part. Email-derived names
  (`iqbalhaadi03@gmail.com` → `Iqbalhaadi03`) look bot-like and leak the email, and the
  operator rejected them. Generate random `First+Last` human-name style, no numbers,
  e.g. `AidenVega`, `LunaPark`, `KaiMercer`, `ElsaReed`. Use two word lists (~100 first +
  ~100 last = 10k combos) in `register-engine.js` `autoUsername()`, and DEDUP in
  `getNextAccount()` (sniper-core.js): retry up to ~20 times against usernames already in
  `accounts.json` + `pending.json` before accepting. Earlier preferences (funny-noun
  `CupangRobin`, then email-derived) are superseded.
- **Telegram getUpdates cannot be self-seeded**: messages the BOT itself sends via
  `sendMessage` do NOT appear in `getUpdates` (only user-initiated messages do). So you
  cannot test the incoming-message handler by having the bot message itself — `emails.json`
  stays empty and nothing is banked. Test the handler by invoking the function directly
  (e.g. `node -e` calling `reg.addEmail(...)`) or have the operator actually send a
  message to the bot.
- **Nuxaris verify+wallet** (copy from register.js): verify-email → access/refresh tokens
  → derive Ed25519 wallet (SLIP-0010) → wallet/init → topology-submit → waitMs →
  preapproval prepare → sign `hashB64` (base64 input!) → execute → `GET /api/auth/me`
  for `canton_party_id`. See `references/nuxaris-architecture.md`.

## Code extraction regex (verified against real drops)
- `\b[A-Z0-9]{10}\b` matches the 10-char uppercase alnum codes, **independent of any
  surrounding text** — the operator explicitly wants code detection by the code shape
  itself, NOT anchored to a label like `FCFS:` (a message may contain both text and codes).
- Add a guard filter so a pure-number or pure-letter 10-char string is rejected:
  `/[A-Z]/.test(c) && /[0-9]/.test(c)`. All 13 Nuxaris codes (e.g. `FBC3AE1B29`) pass.
- Code appears once per message → snipe each; dedup in `sniped-codes.json` prevents
  re-firing the same code across history scan + live events.

## Smart register-failure loop (don't burn emails)
`tryRegister(code)` in the sniper treats failures by type — email is only written to
`pending.json` on SUCCESS, so a failed attempt leaves the email available for the next
valid code:
- **HTTP 400 / "already used"** → code consumed by someone else; log + Telegram notif,
  return (email NOT burned). If one message carried multiple codes, the next code in the
  same message is tried next (loop continues).
- **HTTP 429 (rate limit)** → sleep ~3s and retry ONCE (`attempt < 1`); if it 429s again,
  skip that code and keep the email available. Do NOT keep hammering — you burn speed and
  risk a longer cooldown.
- **Other errors** → log + notif, email stays available.
- Keep the failure notifications non-spammy: notify on skip/rate-limit, but don't blast
  Telegram for every intermediate 429 during a backfill scan.

## Telegram notification summaries (operator preference: "biar jadi enak")
The operator wants FULL data in every Telegram notification — success AND failure — not
just a one-liner. Standard formats:
- **Code valid / OTP sent**: `🎯 KODE VALID!` + username, email, invite code, timestamp,
  instruction to reply with email then OTP.
- **Account created (verify success)**: `✅ AKUN JADI — SUKSES!` + username, email,
  invite code, account ID, party ID, canton_ready, status, registered_at, save path.
- **Code failed (already used)**: `❌ KODE GAGAL` + code, username, email, reason
  ("sudah dipake orang"), note that email is not burned.
- **Verify failed**: `❌ GAGAL VERIFY` + username, email, invite code, error message.
- **Rate limited**: `⚠️ RATE LIMITED` + code, email still available, skip message.
Use `parse_mode: HTML` with `<b>`/`<code>` and a `━━━` divider for legibility.

## OTP targeting — multiple pending accounts (FIXED Aug 14 2026)
**Original bug**: when a bare OTP arrived, the bot picked `pending[pending.length - 1]`
(the NEWEST entry) with no way to bind the OTP to a specific email. With several pending
accounts the operator saw "GAGAL VERIFY" for the wrong email — the OTP they sent for
email A was used against email B (whoever happened to be newest). Operator rule that
drove the fix: "bener-bener bisa kontrol mana OTP yang perlu gue kirim duluan".

**Fixed behavior — 3 input formats + button picker (all in `telegram-bot.js`)**:
1. **`email OTP`** (e.g. `onlyskylark123@gmail.com 230784`) → verify THAT email directly.
   Parsed in the email branch: strip the matched email, regex the trailing `\b(\d{4,8})\b`.
2. **`nomor OTP`** (e.g. `2 230784`) → verify pending entry #2 (1-based, per the Pending
   panel order). Regex: `^\s*(\d{1,3})\s+(\d{4,8})\s*$` — check this BEFORE the bare-OTP
   regex or `2 230784` won't match.
3. **Bare OTP** (`^\s*(\d{4,8})\s*$`):
   - pending == 1 → verify directly (can't be wrong).
   - pending > 1 → store `otpInput = { otp, at: Date.now() }` (5-min TTL), print the
     numbered pending list, and send an inline-keyboard picker (`otp_<index>` callbacks)
     — operator taps the email the OTP belongs to, bot verifies. Also offer
     `nomor OTP` in the prompt as the text-only alternative.
   - `awaitingOtpFor` (set when operator taps an email BEFORE sending OTP) → next bare
     OTP verifies that email.

**Shared verify path**: all routes call one `attemptVerify(entry, otp, sourceLabel)`
helper (sends "⏳ Verifikasi …" then runs `reg.stepVerifyAndWallet(entry.email, otp)` and
posts the success/failure summary). Never inline the verify block per branch — that's how
the original newest-pending logic duplicated and drifted. Clear `otpInput`/`awaitingOtpFor`
after consume. `register-engine.js` is untouched: `stepVerifyAndWallet(email, otp)` already
took the email, so the fix is purely in the Telegram handler.

## Pitfall: @noble/curves v2 dropped the `./ed25519` subpath
- `require('@noble/curves/ed25519')` works on **1.9.7** but throws
  `ERR_PACKAGE_PATH_NOT_EXPORTED` on **2.3.0** (exports map no longer exposes it).
- Symptom: sniper runs but `telegram-bot.js`/`nuxaris-register.js` crash at import.
- Fix: pin the SAME versions the original register.js uses:
  `npm install @noble/curves@1.9.7 @noble/hashes@1.8.0 bip39@3.1.0`
- Always mirror the original script's dependency versions in a copied module — never
  `npm install <pkg>` bare (resolves to latest, may break subpath imports).
- Verify import after install: `node -e "const {ed25519}=require('@noble/curves/ed25519'); console.log(!!ed25519.getPublicKey)"`

## Telegram inline-keyboard UI (operator wants buttons, not slash commands)
The operator asked for tap-able buttons ("tombol button gitu") instead of typing `/commands`.
That is Telegram **InlineKeyboardMarkup** — buttons under the bot message that emit
`callback_query` updates when tapped. Pattern used in `telegram-bot.js` v2:

- `sendMessage` with `reply_markup: { inline_keyboard: [[{text, callback_data}, ...], ...] }`
  (serialize `reply_markup` as a JSON STRING in the HTTP body).
- One `mainKeyboard()` function returning the standard menu; pass it as the second arg of
  every panel message so the menu is always one tap away:
  ```js
  function mainKeyboard() {
    return { inline_keyboard: [
      [{ text: '📊 Status', callback_data: 'status' }, { text: '📧 Email List', callback_data: 'emails' }],
      [{ text: '👤 Akun Register', callback_data: 'accounts' }, { text: '⏳ Pending', callback_data: 'pending' }],
      [{ text: '🎯 Kode Snipe', callback_data: 'sniped' }, { text: '⚙️ Kelola Email', callback_data: 'manage_emails' }],
      [{ text: '❓ Bantuan', callback_data: 'help' }]
    ] };
  }
  ```
- Long-poll loop must branch on update type: `if (upd.callback_query) { handleCallback(upd.callback_query); continue; }`
  BEFORE reading `upd.message` (a callback_query has no `.message.text`).
- `handleCallback(cb)` reads `cb.data` and ALWAYS answers with
  `POST answerCallbackQuery { callback_query_id: cb.id }` (otherwise the button shows a
  spinning clock forever), then sends the panel via `sendMsg(text, keyboard)`.
- Per-row callbacks carry arguments in `callback_data`, e.g. delete-email buttons use
  `del_email_${index}` and the handler parses the index and calls `removeEmail`.
  Index-based callbacks are fine for a small local pool; for stable IDs use the email or
  an id, not a shifting array index.
- Dynamic keyboard: a "Kelola Email" panel returns `{ text, keyboard }` where the keyboard
  is rebuilt from the current email pool each time, with one row per email plus a
  `🔙 Kembali` (`callback_data: 'menu'`) row.
- Keep `/start`, `/menu`, `/emails` etc. as text fallbacks — they call the same panels.
- Keep OTP entry as typed text (it's a secret digit string; buttons are for navigation only).

## Manual code entry via Telegram (operator asked: "bisa gue ketik juga")
The operator wants to type an invite code straight into the Telegram bot and have it
processed IDENTICALLY to a Discord drop. Key design points:

- Run `core.extractCodes(text)` on every incoming message; if it returns a code and the
  message is NOT an email (`!text.includes('@')`) and NOT a slash command, treat it as a
  manual code → `core.snipeCode(code, 'telegram-manual')`. Source label makes manual
  entries distinguishable in `sniped-codes.json` / logs.
- The regex already disambiguates: code = 10-char uppercase+alnum, OTP = bare 4-8 digits,
  email = contains `@`. Check the code branch BEFORE the email branch (a code string can
  be confused with an email local-part otherwise), and guard against `@` and `/`.
- Same code path as Discord (dedup + register + notif), so a code typed by hand that's
  already in `sniped-codes.json` is skipped, and valid codes trigger the normal
  "KODE VALID → OTP → verify" Telegram flow.

## Shared core module (single engine for Discord + Telegram)
After both the Discord sniper and the Telegram bot grew the same snipe/register/notif
logic, the operator approved a refactor into `sniper-core.js` (was spread across both):

- `sniper-core.js` exports: `loadConfig, log, sleep, loadSniped, saveSniped,
  extractCodes, getNextAccount, sendTelegram, snipeCode, tryRegister`.
- `discord-sniper.js` keeps ONLY the Discord-specific plumbing (REST history scan,
  Gateway ws connect/heartbeat/reconnect) and calls `core.snipeCode`/`core.extractCodes`.
- `telegram-bot.js` keeps only Telegram plumbing (polling, inline keyboard, panels,
  incoming handlers) and calls the same core functions.
- One `tryRegister`/`getNextAccount`/`sendTelegram` implementation = consistent behavior
  and no drift between the two entry points. Rename the copied register module
  `nuxaris-register.js` → `register-engine.js` and update all `require()` paths (sed the
  JS files) — this is the internal module, so renaming is safe as long as every require
  is updated; verify with `node --check` on all files.

## Rebranding rule (internal names ≠ user-facing name)
Operator asked to rename the bot from "Nuxaris" to "Sniper Code Discord V.1". Only the
USER-FACING strings change:
- Change: Telegram message titles/panels/start text, console log headers, ws User-Agent /
  `properties.browser` / `properties.device` strings.
- Do NOT change: the `require('./nuxaris-register')` module filename (all scripts reference
  it — renaming breaks requires), or the API domain `auth.nuxarisapiv1.xyz` (that's the
  platform's real endpoint, not branding). Grep for the old brand and confirm the only
  remaining hits are the internal module name + API host.
