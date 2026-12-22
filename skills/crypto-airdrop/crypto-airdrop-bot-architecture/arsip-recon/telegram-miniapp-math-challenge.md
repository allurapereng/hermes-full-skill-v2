# Telegram Mini-App server-side math-challenge gate (ATF Miner, verified Aug 2026)

Pattern for Telegram Mini-App airdrop/mining bots (`initData`/`tgWebAppData` auth) where a
**server-side math challenge** blocks the mutating action. Found on ATF Miner
(`atfminers.asloni.online/miner/index.php`). Diagnosed from the operator's error screenshot +
frontend bundle; another operator confirmed "belum ada di bot itu, harus konek manual".

## The cacat (bug) in the shared bot
Bot called `start_mine` directly → server rejected:
`"Please solve the security question before continuing"` → mining stuck at `partial`.
Symptom is **account-age dependent**: OLD accounts often aren't asked the challenge (so it "works
for my friend"), NEW accounts ALWAYS are (so it fails for the operator). Don't dismiss an
error just because someone else's run was clean — check whether they were on an old account.

## Real flow (verified from index.html bundle — 602KB inline JS)
`start_mine` requires solving a math challenge FIRST:
```
1. POST index.php?action=get_math_challenge  {initData, tg_id, scope:"start_mine"}
   → {status:"success", challenge_id, question}   question = math string e.g. "7 + 3"
2. answer = eval(question)                          (integer/float)
3. POST index.php?action=start_mine  {initData, tg_id, math_challenge_id, math_answer}
   (challenge merged into the SAME body, exactly like frontend Object.assign)
```
Only `scope:"start_mine"` uses the challenge (claim/boost do not). Question is a plain arithmetic
string rendered into a modal; the USER normally types the answer — the bot just evals it.

## Fix (api.js) — SOLVE, not bypass
Server-issued challenges cannot be "bypassed" client-side; you SOLVE them:
```javascript
async getMathChallenge(scope='start_mine'){ return this.sendAction('get_math_challenge',{scope}); }
solveMath(q){                      // sanitize: ONLY digits + - * / ( ) . space — no arbitrary eval
  const c = String(q).replace(/[^0-9+\-*/().\s]/g,'').trim();
  if(!c || !/[0-9]/.test(c)) return null;
  try{ const v = Function(`"use strict"; return (${c});`)(); return isFinite(v)? Math.round(v*1e4)/1e4 : null; }catch{ return null; }
}
async startMine(){
  const ch = await this.getMathChallenge('start_mine');
  if(ch?.status==='success' && ch.challenge_id && ch.question!=null){
    const a = this.solveMath(ch.question); if(a===null) throw new Error(`solve fail: "${ch.question}"`);
    return this.sendAction('start_mine',{ math_challenge_id: ch.challenge_id, math_answer: a });
  }
  return this.sendAction('start_mine',{});   // fallback: old accounts not challenged
}
```
solveMath is sanitized (strips everything except arithmetic) — safe, not a raw `eval`.
Tested: `"1 + 1"=2, "7 + 3"=10, "12 - 4"=8, "5 * 2"=10, "10 / 2"=5, "What is 3 + 4?"=7` (handles
surrounding words), `"100 + 250"=350`.

## Two related cacat that are NOT bot bugs (report honestly, don't fake-fix)
- **Task claim "0 claimed, N reported"** — ATF social tasks are `manual_review` (join TG / follow X /
  Instagram DM). Server intentionally withholds auto-claim; the bot reporting them is correct.
  This is platform design, not a code defect.
- **Referral / Team Wallet "Wallet not connected"** — ATF uses **TON Connect** (endpoints
  `get_wallet_proof_payload` → `sync_wallet`), needs a real TON wallet + signature proof. Cannot be
  faked with a random keypair like an EVM `Account.create()`. Left unimplemented; flag it as a
  separate (heavier) task rather than claiming it fixed.

## ATF endpoint map (from bundle)
`login, get_math_challenge, start_mine, claim, activate_boost, sync_mining_state, get_difficulty,
start_task, claim_task, claim_referrals, claim_team_wallet, get_wallet_proof_payload, sync_wallet,
verify_entry_captcha, captcha_status, withdraw, get_leaderboard, get_friends, get_level_journey`.
Session header after login: `X-ATF-TMA-Session: <tma_session_token>`. Body helper `withInitData()`
adds `{initData, request_id, device_id}`.

## Honesty discipline (operator demanded this repeatedly)
Code fixed + solver unit-tested + flow matches frontend = say exactly that. Do NOT claim "100%
fixed on the server" without a live run — `query.txt` was empty (no initData), so end-to-end vs the
real server was unverified. State: "code fixed & logic proven, server test pending (need 1 initData
from a NEW account)". Ship a `PATCH-NOTES.md` inside the fixed zip documenting what changed, what's
verified, and what's still open.
