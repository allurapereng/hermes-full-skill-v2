# Qoder Provider — Integration (VERIFIED WORKING Aug 14 2026)

## Credential Types (TWO, not interchangeable)

| Type | Prefix | Format | Purpose |
|------|--------|--------|---------|
| **Access Key** | `QD-` | `QD-R654LPHTHMBI` (14 chars after prefix) | Gateway/integration access |
| **PAT** | `pt-` | `pt-xxxx_<uuid>` | Personal access token for API — **this is what 9router accepts** |

PAT is added via 9router's `POST /api/providers` as an `apikey` connection. The 9router registry (`open-sse/providers/registry/qoder.js`) declares `authModes: ["oauth", "apikey"]`, so an API-key connection works even though Qoder's category is `oauth`.

## Add Qoder to 9router (VERIFIED)

```bash
# login (cookie jar required)
curl -s http://127.0.0.1:20127/api/auth/login -X POST \
  -H "Content-Type: application/json" -d '{"password":"admin123"}' -c /tmp/9r_cookies.txt

# create connection — PAT goes in apiKey
curl -s http://127.0.0.1:20127/api/providers -X POST \
  -H "Content-Type: application/json" -b /tmp/9r_cookies.txt \
  -d '{"provider":"qoder","apiKey":"pt-<PAT>","name":"Qoder","priority":1,"isActive":true}'
# → {connection: {id, provider:"qoder", authType:"apikey", ...}}

# test connection (uses 9router's provider test endpoint, no quota consumed beyond a tiny stream ping)
curl -s http://127.0.0.1:20127/api/providers/<id>/test -X POST \
  -H "Content-Type: application/json" -b /tmp/9r_cookies.txt -d '{}'
# → {"valid": true, "refreshed": false}

# quota check
curl -s http://127.0.0.1:20127/api/usage/<id> -b /tmp/9r_cookies.txt
# → {"quotas": {"user": {total, used, remaining, resetAt}, "organization": ...}, "isQuotaExceeded": false}
```

Multiple PATs: create a SECOND connection with a different name (e.g. "Qoder 2") — each PAT gets its own connection id, its own `/api/usage/<id>` quota row, and both stay `isActive`. Confirmed working. Set `priority` per connection to control which PAT is drained first (soonest reset = lowest priority number). Full multi-connection routing mechanics (fill-first vs round-robin, quota per connection, "merge or separate" answer): see `references/multi-connection-routing.md`.

## 🔴 VERIFY MODELS AGAINST THE LIVE CATALOG — never trust the static registry or a seller's list

The **static registry** (`open-sse/providers/registry/qoder.js`) lags behind what Qoder actually serves, and **reseller model lists can contain fakes** (e.g. `qd/cmodel`/Cantus does not exist server-side). Always fetch the live catalog per connection:

```bash
curl -s http://127.0.0.1:20127/api/providers/<connectionId>/models -b /tmp/9r_cookies.txt
# → {models: [{id: "qoder/<key>", name, contextLength, isReasoning, isVL, ...}]}
```

This hits Qoder's COSY-signed `/algo/api/v2/model/list` via `open-sse/services/qoderModels.js` → **zero quota consumed** (it is a GET catalog, not a chat call). Same endpoint is wired as `GET /api/providers/[id]/models` → `customResolver.qoder` → `resolveQoderModels(credentials, {forceRefresh:true})`.

### Live catalog as of Aug 14 2026 (15 models — both PATs returned identical list)
```
qoder/auto          Auto             ctx=180000   reasoning=F vl=T
qoder/ultimate      Ultimate         ctx=1000000  reasoning=T vl=T
qoder/performance   Performance      ctx=1000000  reasoning=F vl=T
qoder/efficient     Efficient        ctx=180000   reasoning=F vl=T
qoder/lite          Lite             ctx=180000   reasoning=F vl=F
qoder/qmodel_38max  Qwen3.8-Max      ctx=180000   reasoning=T vl=T
qoder/qmodel_latest Qwen3.7-Max      ctx=1000000  reasoning=F vl=T
qoder/qmodel        Qwen3.7-Plus     ctx=1000000  reasoning=F vl=T
qoder/kmodel_latest Kimi-K3          ctx=180000   reasoning=F vl=T
qoder/kmodel        Kimi-K2.7-Code   ctx=256000   reasoning=F vl=T
qoder/gmodel        GLM-5.3          ctx=180000   reasoning=T vl=T   ← NOT in seller list
qoder/gm51model     GLM-5.2          ctx=1000000  reasoning=T vl=T
qoder/dmodel        DeepSeek-V4-Pro  ctx=1000000  reasoning=T vl=T
qoder/dfmodel       DeepSeek-V4-Flash ctx=1000000 reasoning=T vl=T
qoder/mmodel        MiniMax-M3       ctx=1000000  reasoning=F vl=T
```

### Model-name corrections discovered Aug 14 2026
- `qd/gm51model` = **GLM-5.2** (NOT 5.3). The GLM-5.3 model is **`qd/gmodel`**.
- `qd/qmodel_preview` (Qwen3.8-Max-Preview) is **GONE** from the live catalog — replaced by `qd/qmodel_38max` (Qwen3.8-Max).
- `qd/lite`, `qd/qmodel_38max`, `qd/gmodel` were missing from the static registry → patched in (see below).
- `qd/cmodel` (Cantus) does **NOT exist** on the server — do not add it; it is a phantom model from the reseller's list.

### Patching the static registry (3 files) + rebuild
1. `open-sse/providers/registry/qoder.js` `models[]`: add `{id:"lite"}` (Lite), `{id:"qmodel_38max"}` (Qwen3.8-Max, replacing `qmodel_preview`), `{id:"gmodel"}` (GLM-5.3). Keep `gm51model` labeled GLM-5.2.
2. `open-sse/shared/qoder/constants.js` `QODER_MODEL_MAP`: add `qmodel_38max` and `gmodel`.
3. `npm run build` + `pm2 restart 9router` (registry is compiled into `PROVIDER_MODELS` at build time).
4. Verify: `GET /v1/models` with 9router's own API key → all 15 `qd/*` present. Note `/v1/models` itself merges the live catalog, so even without the static patch the server-present models can appear — the patch is what lets them resolve in chat routing.

## Testing / Invoking — TWO CRITICAL PITFALLS

### 1. Use 9router's OWN API key as Bearer, not the Qoder PAT
`/v1/*` is gated by 9router's own key from the `apiKeys` table. Sending `Authorization: Bearer pt-...` (the upstream PAT) returns `{"error":"API key required for remote API access"}`. Retrieve 9router's key:
```bash
node --input-type=module -e "import {DatabaseSync} from 'node:sqlite'; const db=new DatabaseSync('/root/.9router/runtime/db/data.sqlite',{readOnly:true}); console.log(db.prepare('SELECT key FROM apiKeys WHERE isActive=1 LIMIT 1').get().key); db.close();"
```

### 2. Responses are SSE streams — `python3 -m json.tool` will fail
`/v1/chat/completions` streams `data: {...}` lines even for a normal chat request (model `qd/auto` emits `reasoning_content`). Expect `Expecting value: line 1 column 1` if you pipe to `json.tool`. Inspect raw output with `head -c 800` instead — a valid response starts with `data: {"choices":[{"delta":{...`. To parse a streamed combo response, read line by line, collect `delta.content`, and also track `usage.credits` (that's the proof quota was actually consumed — e.g. 0.37 credits for a tiny probe). A combo invoked as `model:"combo-coder"` resolves to whichever upstream model answers (observed `model:"auto"`).

## 🔴 USER CONSTRAINT — DO NOT BURN QUOTA ON TEST CALLS
User (Aug 14 2026): *"Buat qoder jgn jalanin dicli nanti bonusnya kereset"* — do NOT run Qoder test calls / CLI invocations because the trial bonus gets consumed (reset/used up). Rules:
- **Validate the connection ONCE** via `/api/providers/<id>/test` (minimal), then STOP.
- Do NOT send repeated `/v1/chat/completions` probes to prove it works — each one consumes quota.
- Report "connected & valid, models ready" from the connection test + **live catalog** (zero-quota); skip live-chat verification unless the user explicitly asks.
- If the user does ask for a live proof, ONE tiny `max_tokens` probe (~0.37 credits) is acceptable — never more.

## Combos
Combos are plain arrays of `qd/*` model strings (e.g. `["qd/gmodel","qd/dmodel","qd/kmodel","qd/dfmodel"]`). Create via `POST /api/combos` `{"name":"combo-coder","models":[...]}`; update via `PUT /api/combos/<id>`. For a coding combo prefer `gmodel` (GLM-5.3), `dmodel` (DeepSeek-V4-Pro), `kmodel` (Kimi-K2.7-Code), `dfmodel` (DeepSeek-V4-Flash).

### Qoder model role map (for choosing combo models by capability, Aug 14 2026)
Based on the live catalog's `isReasoning` / `isVL` / `contextLength`:

| Role | Best pick(s) | Why |
|------|-------------|-----|
| Brainstorm / architecture / big-context thinking | `qd/ultimate` (1M ctx, reasoning+V) | Largest context |
| Hard code authoring | `qd/dmodel` (DeepSeek-V4-Pro, reasoning+V) then `qd/kmodel` (Kimi-K2.7-Code, 256K) | Strongest code models |
| Code review / bug hunt / optimization | `qd/qmodel_38max` (Qwen3.8-Max, reasoning+V) then `qd/gm51model` (GLM-5.2) | Reasoning-heavy |
| Deploy / config / production | `qd/performance` (1M ctx, V) then `qd/qmodel_latest` | Fast + long ctx |
| Daily / cheap / quick | `qd/dfmodel` (DeepSeek-V4-Flash) then `qd/auto` | Fast + auto |

### Combo family convention (mirror `buddy-*`)
For a provider-family combo set, create 5 role sub-combos + a master that lists them, e.g. for Qoder: `coder-brainstorm`, `coder-execute`, `coder-review`, `coder-deploy`, `coder-daily`, then master `combo-coder-plus` = `["coder-brainstorm","coder-execute","coder-review","coder-deploy","coder-daily","combo-coder"]`. Set the master's strategy with `PATCH /api/settings` `{"comboStrategies":{"combo-coder-plus":{"fallbackStrategy":"round-robin"}}}` (same pattern as `buddy-master`). One tiny live probe through the master proves routing; then STOP (quota constraint below).

## Infrastructure Notes (from earlier probing)
- `qoder.ai` serves a web SPA, not a raw API — the raw OpenAI-compatible endpoint lives behind 9router's registry config (`api3.qoder.sh/algo/api/v2/service/pro/sse/agent_chat_generation`), so you do NOT need to discover a base URL yourself. The earlier conclusion ("credentials cannot be added until base URL confirmed") is **WRONG** — adding via PAT through 9router works out of the box.
- Trial: `PLAN_TIER_PRO_TRIAL`, 300 credits, 14 days.
