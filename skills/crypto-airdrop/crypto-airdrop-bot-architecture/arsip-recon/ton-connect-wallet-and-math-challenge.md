# TON Connect wallet auto-connect (Telegram mini-app airdrops)

Verified logic Aug 2026 for ATF Miner (atfminers.asloni.online) — a Telegram WebApp
mining bot. Two gates blocked new accounts; both fixed by adding what the base bot lacked.

## Gate 1: math challenge before start_mine (anti-automation)
NEW accounts get a math challenge; old accounts often don't (why one operator's bot
"worked" and the other's failed on fresh regs). Symptom:
`"Please solve the security question before continuing"` → mining never starts.

Frontend flow (bot must replicate):
```
POST action=get_math_challenge {scope:"start_mine"}  → {challenge_id, question:"7 + 3"}
solve question                                        → 10
POST action=start_mine {math_challenge_id, math_answer}   ← merge challenge into start_mine body
```
Solver = sanitized eval (only `0-9 + - * / ( )`, reject everything else — no arbitrary code):
```js
solveMath(q){ const e=String(q).replace(/[^0-9+\-*/().\s]/g,'').trim();
  if(!e||!/[0-9]/.test(e)) return null;
  try{const v=Function(`"use strict";return(${e})`)(); return isFinite(v)?Math.round(v*1e4)/1e4:null}catch{return null} }
```
Handles "What is 3 + 4?" (strips words → "3 + 4" → 7). Keep a fallback: if server issues
no challenge, call start_mine directly.

## Gate 2: TON wallet connect (unlocks referral + team-wallet claims)
Symptom: referral/team claim → "Wallet not connected". ATF uses TON Connect. The bot must
GENERATE a TON wallet and connect it via signed proof (there's no "just send address").

Flow:
```
POST action=get_wallet_proof_payload {force:0}  → {payload: "<server nonce string>"}
build ton_proof signed with wallet key
POST action=sync_wallet {wallet, public_key, wallet_state_init, network, proof}
```
`network` = `-239` (TON mainnet) and `wallet_state_init` (base64 BOC) is required so the
server can verify a NON-deployed wallet. Domain for the proof comes from
`tonconnect-manifest.json` (`url` field, e.g. atftoken.com).

### ⚠️ `wallet` field MUST be RAW address, NOT friendly UQ (verified live Aug 2026)
Earlier this ref said "non-bounceable friendly address" — that is WRONG for the sync_wallet
`wallet` field. ATF server rejects the `UQ...` friendly form with
`{"status":"error","reason":"wallet_address_format_invalid"}`. TON Connect sends the RAW form.
Send `wallet.address.toRawString()` → `"0:1cf67840bfba65dba12b570a63f18d5d..."`. Keep the
friendly UQ form only for display/logging. (Build the proof's addrHash from the same Address,
either form parses to the same hash.)

### `busy` status + retry — RETRY THE WHOLE FLOW WITH A FRESH PAYLOAD (RESOLVED Aug 25 2026)
sync_wallet can return `{"status":"busy","message":"Wallet sync is busy right now"}`.
`busy` is INTERMITTENT ("kadang bisa kadang gak" per operators) — NOT a permanent block on
generated wallets.

⚠️ The naive fix (retry `sync_wallet` alone with the SAME payload) does NOT reliably clear it.
The payload from `get_wallet_proof_payload` has a TTL, and the server wants a fresh challenge
per attempt. **The working fix: retry the ENTIRE flow** — each attempt re-calls
`get_wallet_proof_payload(force=true)` → rebuild proof → `sync_wallet`, up to ~8× with growing
sleep. On a fresh generated wallet this DID flip to `status:"success"` + `wallet_verified` and
mining/boost then succeeded (verified live on operator's own account Aug 25 2026:
`Wallet TON berhasil dikoneksikan & diverifikasi`, `results.json wallet_connected:true`).

```js
let connected = false;
for (let t = 1; t <= maxTries && !connected; t++) {
  const p = await client.getWalletProofPayload(t > 1);           // FRESH payload each try
  if (p?.user?.wallet_verified == 1) { connected = true; break; } // already verified
  if (p?.status !== 'success' || !p.payload) { await sleep(2000*t); continue; }
  const proof = await buildTonProof(walletInfo, p.payload);
  const r = await client.syncWallet({ wallet: walletInfo.addressRaw, ...proof });
  if (r?.status === 'success' || r?.user?.wallet_verified == 1) connected = true;
  else await sleep(2500 * t);                                    // busy → wait, longer each time
}
```
So a GENERATED (empty) wallet DOES verify — no real Tonkeeper/@wallet needed. The earlier
"UNRESOLVED / friend must be using a real wallet" note was wrong; the friend's bot also
generates + stores its own wallet ("Memakai wallet TON tersimpan" in their log). Isi TON still
not required for tuyul accounts.

### Referral activation truth (from operators who run this, Aug 2026)
- Isi TON (funding the wallet) is NOT required to make a tuyul/farm account's referral count.
- Referral activates on: wallet CONNECTED (verified) + social tasks done. Funding TON + holding
  ATF is only needed on the MAIN account (so withdrawals land). So the blocker is the
  wallet-VERIFY step (the `busy` issue above), not "must deposit TON".

### TON wallet generation (@ton/crypto, @ton/ton, @ton/core) — PREFER 24-word mnemonic
Verified live Aug 25 2026: generate a 24-word mnemonic (not a raw seed) so the operator can
IMPORT the wallet into Tonkeeper/Tonhub later. `wallet.address.toRawString()` ("0:hex") is what
`sync_wallet` needs; keep the UQ friendly form only for display.
```js
import { mnemonicNew, mnemonicToWalletKey, sha256, sign } from '@ton/crypto';
import { WalletContractV4 } from '@ton/ton';
import { beginCell, storeStateInit, Address } from '@ton/core';

const mnemonic = await mnemonicNew();                    // 24 words, BIP39-style TON
const keyPair  = await mnemonicToWalletKey(mnemonic);
const wallet   = WalletContractV4.create({ workchain: 0, publicKey: keyPair.publicKey });
const address    = wallet.address.toString({ urlSafe:true, bounceable:false, testOnly:false }); // UQ… (display)
const addressRaw = wallet.address.toRawString();          // "0:1cf67840…" ← sync_wallet `wallet` field
const stateInit  = beginCell().store(storeStateInit(wallet.init)).endCell().toBoc().toString('base64');
```
Persist the MNEMONIC ENCRYPTED (AES-256-GCM, key in a 0600 `.wallet_key` file), keyed by tg_id,
so each account reuses the same wallet (verify: create twice → same address). Echo the full
24-word phrase (encrypted store + per-account results JSON) so the operator can fund it later.
Legacy raw-seed path (`getSecureRandomBytes(32)` + `keyPairFromSeed`) also works but can't be
imported into a wallet app — use mnemonic.

### ton_proof signature (TON Connect v2 spec — get this exact or server rejects)
```
message   = "ton-proof-item-v2/" ++ workchain(4B BE) ++ addrHash(32B)
            ++ domainLen(4B LE) ++ domain ++ timestamp(8B LE) ++ payload
signInput = 0xffff ++ "ton-connect" ++ sha256(message)
signature = ed25519_sign( sha256(signInput), secretKey )   // 88-char base64
```
Submit as `proof:{ timestamp, domain:{lengthBytes,value}, signature, payload, state_init }`.

## Referral code — send in login body, config-driven (not hardcoded, Aug 25 2026)
Operator asked "masukin code reff-nya dimana pas jalanin bot?" — the mechanism must NOT be
hardcoded. ATF captures the referrer two ways:
- **Organic (manual)**: opening the mini-app the first time via `t.me/<bot>?startapp=<referrer_tg_id>`
  → `start_param` captured at first login, set permanently as `referred_by`.
- **Bot (config-driven)**: send `ref_code` in the `login` body. Server honours it ONLY for an
  account that has no referrer yet (first login); accounts already referred ignore it.
```js
async login(refCode = null) {
  const body = { tg_id: this.tgId, username: this.username };
  if (refCode && String(refCode).trim() && String(refCode) !== String(this.tgId))
    body.ref_code = String(refCode).trim();
  ...
}
// index.js: client.login(config.settings.ref_code || null)
```
Put `"ref_code": ""` in `config.json` → operator fills their MAIN account's TG ID ONCE, and it
auto-applies to every tuyul in query.txt. For a share package leave it blank so the friend fills
their own ID. `referred_by` is one-time/permanent — an already-referred account can't be moved.

## Pitfalls
- @ton/ton version drifts; pin @ton/core alongside it (`^0.60`, `@ton/ton ^16`, `@ton/crypto ^3`).
- Wallet is empty (0 balance) — fine, it's only for proof/unlock, not funds.
- Prefer a 24-word MNEMONIC over a raw seed for generated wallets: `mnemonicNew()` +
  `mnemonicToWalletKey(words)` from `@ton/crypto`. Store the mnemonic (not just seed) so the
  operator can IMPORT the wallet into Tonkeeper/Tonhub later to fund it. Operator explicitly
  asked "generate aja yang penting phrase-nya lengkap" — persist the full 24-word phrase
  (encrypted) and echo it into the per-account results JSON.
- `sign` is a named export of `@ton/crypto` — import it at the top, don't
  `await import('@ton/crypto')` inline mid-function (works but noisy).
- Telegram `initData`/session ≠ access to the user's TON wallet. initData only authenticates
  the mini-app login; it carries NO TON keys. "Pakai wallet Telegram gue sendiri" requires a
  manual TON Connect approve in the Telegram @wallet app per account — cannot be done from
  initData alone. For full automation you must generate a wallet (above).
- Social tasks (TG join, X follow, YouTube) are server-side `manual_review` — NOT automatable,
  do not present as a fixable bug. (On some accounts they DID auto-claim +34 ATF on first run —
  behaviour is account/task dependent, so check the live response, don't assume either way.)
- initData required to test end-to-end (`Telegram.WebApp.initData` from F12 console). Without
  it you can only unit-test the solver + wallet/proof generation, not the live server accept.
- Order matters: connect+verify wallet BEFORE claim mining — ATF `claim` returns
  `"Please connect and verify your wallet first"` until the wallet is verified.
- Per-account results file: write a `results.json` merged-by-tg_id (overwrite same id) with
  `{tg_id, username, level, mined_balance, wallet_address, wallet_mnemonic, wallet_connected,
  referred_by, ref_success}` (mode 0600).

## Sharing a fixed bot to a friend (operator preference)
When the operator will forward the fix to a friend and wants it to look like THEIR own
professional work: put technical comments in the code (concise, Bahasa Indonesia is fine),
and write the change notes as a CASUAL peer-to-peer note ("Bro, ini gue jelasin apa yang
gue benerin...") NOT a stiff CHANGELOG. Operator rejected the formal "## [1.1.0] Added"
changelog as "terlalu kaku". Name it `CATATAN-FIX.md`. Strip all traces of the original
author and any third-party handles/credits.

⚠️ **Follow-up preference (Aug 25 2026): the operator may then want NO notes file at all.**
After the casual note was accepted, the next instruction was "gak usah pake changelog, yang
penting hasil codingnya bersih dan kayak profesional coding aja" → delete
`CATATAN-FIX.md`/`CHANGELOG.md`/`PATCH-NOTES.md` from the share package entirely and let the
code + `README.md` speak. So: ask/read the room — code comments stay professional either way,
but a separate notes file is optional and gets removed on request. Ship package = only
`api.js`/`index.js`/`ton-wallet.js`/`utils.js`/`config.json`/`README.md`/`query.txt`/`proxy.txt`
(+ `package.json`), with runtime/secret files excluded (`ton_wallets.json`, `.wallet_key`,
`results.json`, `node_modules`).

Config-driven knobs belong in `config.json` with a self-documenting placeholder value (e.g.
`"ref_code": "ISI_TG_ID_AKUN_UTAMA_KAMU"`) and a README section explaining where to get it —
the operator explicitly asked for "bener pakai config.json" rather than a hardcoded value.

