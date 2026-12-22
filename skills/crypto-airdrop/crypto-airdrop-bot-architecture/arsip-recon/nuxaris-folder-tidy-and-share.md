# In-Place Folder Tidy + Safe-Share Examples (Nuxaris bot, Aug 14 2026)

Context: operator asked to "rapihin file foldernya" on the LIVE `/root/nuxaris-bot/` project
(not a `-share` copy), forbade touching ANY script contents ("gak ngijinin lu buat ubah isi isi
script dan sentuh lagi sebelum emang ada perintah buat eksekusi perbaikan dan fix scriptnya"),
and wants the bot shareable with a friend. This reference is the exact workflow that kept the
project tidy + safe + fully verified with ZERO script edits.

## Golden rules for this operator's tidy requests

1. **Tidy = structure/docs/examples ONLY.** Scripts (`swap-bot.js`, `dashboard_server.js`,
   `register.js`, `status.js`) are untouchable. `register.js` is "perfect" — never edit it.
2. **Prove a file is junk before deleting.** Grep `path.join(__dirname, ...)` and
   `require('./...')` across all scripts. Files that LOOK like leftovers are often live:
   - `results/fee-store.json` → runtime fee tracker. `loadFeeStore()` returns defaults when
     missing, so deletion is *safe* but only after confirming the loader — don't assume.
   - `status.js` → CLI status checker (not dead code).
   - `register.js` → mass-registration engine.
3. **No-junk-found is a valid outcome.** If the scan finds nothing to delete, say so explicitly
   instead of deleting useful files to look productive.
4. **`examples/` folder = safe share artifacts.** Copy the real shape, replace every
   secret/username/address with `GANTI_...` sentinels. Never hand over real `registered.json`,
   `swap-config.json`, session files, or Solana wallets.
5. **README must be self-contained and credential-free** — it goes to a friend.
6. **Verify after tidy**: `node --check` every script, JSON-validate configs, `pm2 describe
   nuxaris-dash` still online, `curl` every dashboard endpoint → HTTP 200, browser-render check.
7. **`ecosystem.config.js` is JS, not JSON** — a `json.load` failure on it is EXPECTED; don't
   flag it as a broken file.

## Files created this session (templates to reuse)

- `examples/swap-config.example.json` — full config shape with `GANTI_DENGAN_...` placeholders
  (rotation.order → `["GANTI_DENGAN_USERNAME_AKUN"]`, seedAccount → `GANTI_DENGAN_AKUN_UTAMA`).
- `examples/registered.example.json` — one account entry with `GANTI_...` placeholders for
  accountId/username/email/inviteCode/mnemonic/privateKey/publicKeyHex/fingerprint/partyId.
- `README.md` — rewritten: fitur (smart protection, premium & rotasi, pencatatan, quest real
  data), quick start (install → register 2-step → import manual → PM2 → activate swap), full
  folder tree, 12-endpoint API table, config field table, security notes, route & fee table,
  dependencies, DRY RUN warning.

## Verified-safe checks for sensitive files (permissions)

- `config/session-*.json` and `config/solana-wallets.json` → mode 0600 (root only).
- `results/registered.json` → 0600 (contains mnemonic + privateKey).
- `.gitignore` blocks `results/registered.json`, `results/execution-ledger.jsonl`,
  `results/fee-store.json`, `config/session-*.json`, `config/solana-wallets.json`.
- `/api/solana-wallets` returns addresses only, never private keys.
- Dashboard serves HTML via explicit `res.sendFile`, no static dir → no project-dir exposure.

## Share-package notes (from `crypto-airdrop-bot-architecture` SKILL.md)

For a full hand-off (not in-place tidy): `cp -r /root/<bot>/ /root/<bot>-share/`, strip secrets,
write README + `.env.example`, grep for leaked keys, tar.gz (zip often missing on VPS). But this
operator's Aug 14 request was the in-place variant above — tidy live folder + examples/ + README.
