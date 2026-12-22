# v2.0.0 release blockers (Okt 2026) — the 3 bugs that shipped a dead extension

Session: rebuild Conso pinger v2.0 (serial CPU-standard + ZAP-optimized).
First ZIP passed node --check but was DEAD on arrival — all 3 bugs are
MV3-specific and invisible to offline syntax checks. Reproduce these 3
tests BEFORE every extension zip delivery.

## B1. `module.exports` in an importScripts file = silent service-worker death
- Wrote prompts.js with `module.exports = {PROMPTS, FOLLOW_UPS}` (Node format).
  background.js does `importScripts('prompts.js')` → ReferenceError
  `module is not defined` → whole worker fails to evaluate → EVERY popup
  message (GET/SAVE/RUN/STOP) never responds → operator symptom:
  "gak bisa pencet izin terus jalan sekarang juga gak bisa" (buttons do
  NOTHING, no error visible anywhere).
- FIX: service-worker files must use `var X = {...}` + explicit global aliases
  (`const PROMPTS = ...`). Verify offline by concatenating the importScripts
  chain and running `node -e "<file1 content>; console.log(typeof PROMPTS)"`
  — NOT just `node --check` per file (each file passes alone).

## B2. `chrome.permissions.request()` must be called FROM THE POPUP, not the background
- Popup sent `{type:'ASK_PERMS'}` via runtime.sendMessage → background called
  chrome.permissions.request → Chrome says user-gesture lost → dialog NEVER
  appears (silent).
- FIX: popup.js calls `await chrome.permissions.request({origins})` DIRECTLY
  in its own click handler. Background keeps only `permissions.contains()`
  for read-only state display.
- In the RUN button flow: check contains() first, only call request() when
  false, and STILL gate RUN on the result (never run without origins).

## B3. Requested origins must be STRING-IDENTICAL to optional_host_permissions
- Error: `Only permissions specified in the manifest may be requested.`
  Cause: popup requested `https://*.chatgpt.com/*` while manifest declared
  `https://chatgpt.com/*` (subdomain-wildcard mismatch). Chrome match-pattern
  rules: request is checked against declared patterns and `*.` variants do
  not auto-match their non-wildcard declaration for PERMISSIONS purposes.
- FIX: single source of truth — generate BOTH from one array:
  `['https://*.chatgpt.com/*','https://*.chat.openai.com/*','https://*.claude.ai/*','https://gemini.google.com/*','https://*.perplexity.ai/*']`
  then assert programmatically: `all(o in popup_js for o in manifest.optional_host_permissions)`.

## Ship checklist (all 5 must pass)
1. `node --check` each JS file.
2. SW-chain eval test (concat prompts.js + check globals resolvable).
3. manifest JSON valid + `all(origins in popup AND in manifest)` assertion.
4. No Node-isms anywhere in extension files (`module.exports`, `require(`).
5. After file changes → operator must REMOVE + Load unpacked again
   (manifest/optional_host_permissions changes are not picked up by reload).

## Related
- ZAP formula + model multiplier table: references/conso-v014-zap-formula-and-crediting.md
- Older MV3 lessons (stop-button collision, discarded tabs, keep-alive): references/chrome-mv3-activity-pinger-and-supabase-waf.md
