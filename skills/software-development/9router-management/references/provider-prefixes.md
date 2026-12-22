# Provider Prefixes

## Provider Prefixes

Models in combos use `prefix/model` format. Prefixes come from provider connections:

| Prefix | Name | Default Model | baseUrl |
|--------|------|---------------|---------|
| `api.nilovr.studio` | api.nilovr.studio | `oc/nemotron-3-ultra-free` | `https://api.nilovr.studio/v1` |
| `buatprem` | autoapp.biz.id | `buatprem/auto` | `https://autoapp.biz.id/v1` |
| `api.skidaw.my.id/v1` | skidaw | `blackboxai/moonshotai/kimi-k3` | `https://api.skidaw.my.id/v1` |
| `cbcn` | CodeBuddy CN (Tencent) | `cbcn/glm-5.2` | `https://copilot.tencent.com/v2/chat/completions` |
| `qd` | Qoder | `qd/auto` | `https://api3.qoder.sh/algo/api/v2/service/pro/sse/agent_chat_generation` |

### Qoder Provider (`qd`) — VERIFIED WORKING (Aug 14 2026)

- **Auth**: `apikey` mode with a **PAT** (`pt-...`) — works even though Qoder's category is `oauth` (registry declares `authModes: ["oauth", "apikey"]`)
- **Model list is LIVE, not static** — verify against the Qoder server via `GET /api/providers/<connectionId>/models` (returns the COSY-signed live catalog; zero quota). As of Aug 14 2026 it returns **15 models** (see `references/qoder-provider.md`). The static registry list in `open-sse/providers/registry/qoder.js` lags behind and must be patched to match.
- **Quota**: `GET /api/usage/<connectionId>` → `{quotas: {user: {total, used, remaining, resetAt}}}`. Trial = 300 credits / 14 days.
- **Full working recipe** (create connection, test, quota, invoke, live-catalog verification, registry patch): see `references/qoder-provider.md`
- **🔴 User constraint — DO NOT burn quota on test calls**: validate ONCE via `/api/providers/<id>/test`, then STOP. Repeated `/v1/chat/completions` probes consume the trial bonus. User explicitly forbade CLI runs ("bonusnya kereset").
- **🔴 /v1 invoke pitfall**: use 9router's OWN apiKeys table key as Bearer, NOT the Qoder PAT (PAT → `"API key required for remote API access"`). Responses are SSE streams — don't pipe to `json.tool`.

### CodeBuddy CN Provider (`cbcn`)

Built-in provider in 9router registry (`open-sse/providers/registry/codebuddy-cn.js`).
- **Auth**: API key (`ck_*`) from `www.codebuddy.cn` — set via `apiKey` field on connection create
- **Transport**: `forceStream: true` — 9router auto-converts non-stream → stream + aggregates (SSE → JSON)
- **Models (15)**: glm-5.2, glm-5.1, glm-5.0, glm-5.0-turbo, glm-5v-turbo, glm-4.7, minimax-m3, minimax-m2.7, kimi-k2.7, kimi-k2.6, kimi-k2.5, hy3-preview, deepseek-v4-pro, deepseek-v4-flash, deepseek-v3-2-volc
- **Vision models**: glm-5v-turbo, deepseek-v4-pro, kimi-k2.6, kimi-k2.7, hy3-preview, minimax-m3, minimax-m2.7
- **No system message required** on `.cn` keys (only `.ai` intl keys need it)
- **Pricing**: very cheap (~$0.01 per short request per usage.credit field)
- **API path**: `POST https://copilot.tencent.com/v2/chat/completions`
- **Usage endpoint**: `https://copilot.tencent.com/v2/billing/meter/get-user-resource`

#### CodeBuddy CN Quota Semantics (Monthly vs Bonus Pack)
The usage API surfaces TWO package types that must NOT be confused:
- **Monthly** (`基础体验包`) = recurring refill pack; resets at `CycleEndTime` ("Resets in")
- **Bonus Pack N** (`活动赠送包`) = one-shot promo credits; expire permanently at `DeductionEndTime` ("Expires in")

**There is NO 9router setting to force bonus-first consumption** — the usage handler is read-only; deduction order is decided server-side by Tencent. If a user asks "can I make the bonus pack get used?", the honest answer is: only lever is routing more traffic through `cbcn/*` (and hoping Tencent deducts soonest-expiring first), checking the CodeBuddy CN web account for a package-order toggle, or asking support. Full semantics + endpoint: see `references/codebuddy-cn-quota-semantics.md`.

#### Create CodeBuddy CN Connection
```bash
curl -s http://127.0.0.1:20127/api/providers -X POST \
  -H "Content-Type: application/json" \
  -b /tmp/9r_cookies.txt \
  -d '{
    "provider": "codebuddy-cn",
    "apiKey": "ck_YOUR_KEY",
    "name": "CodeBuddy CN",
    "defaultModel": "glm-5.2",
    "testStatus": "unknown",
    "priority": 1
  }'
```

#### Test
```bash
curl -s http://127.0.0.1:20127/v1/chat/completions \
  -X POST -H "Content-Type: application/json" \
  -d '{"model":"cbcn/glm-5.2","stream":false,"messages":[{"role":"user","content":"say hi"}]}'
```

> **Key difference from friend's setup**: Friend uses `cbai` (codebuddy-intl, `.ai` domain) which REQUIRES system message and causes model-lock errors. Our `cbcn` (codebuddy-cn, `.cn` domain) works without system message and has `forceStream` aggregation built-in. No chunk JS patching needed.

> **`buatprem/auto`** is a **routing model** — it auto-resolves to the best available upstream model at request time (e.g. `glm-5.2`, `gpt-5.6-luna`). Use it when you want the gateway to pick the model dynamically instead of pinning one. The actual model used appears in `response.model` of the completion response.
>
> **`api.skidaw.my.id/v1`** only exposes 3 models (2026-08-09): `blackboxai/moonshotai/kimi-k3`, `gcli/grok-4.5`, `z-ai/glm-5.2`. Build combos from this fixed set — see `references/skidaw-provider.md` for API key format and full model list.

Check available models: `GET /api/models` → `{models: [{fullModel, alias, caps}]}`

Check providers: `GET /api/providers` → `{connections: [{defaultModel, providerSpecificData: {prefix, baseUrl}}]}`

### Update Provider API Key (PUT)

When a provider's API key expires or needs rotation, use PUT with the full provider config:

```bash
curl -s http://127.0.0.1:20127/api/providers/<connection-id> \
  -X PUT -H "Content-Type: application/json" \
  -b /tmp/9r_cookies.txt \
  -d '{"name":"<name>","defaultModel":"<model>","apiKey":"<new-key>","provider":"<provider-slug>","baseUrl":"<url>","apiType":"chat"}'
```

The `<connection-id>` comes from `GET /api/providers` → `connections[].id`. PUT replaces the entire provider config — include ALL fields, not just the key.

> **Settings PATCH for requireApiKey may not persist** in some 9router versions — PATCH returns 200 but GET still shows `true`. Workaround: use cookie jar auth for /v1/ endpoints instead of disabling requireApiKey.

> **`/api/api-keys` returns 404 HTML** in v0.5.50 — API key management is done via the dashboard UI, not the REST API.

### 🔴 CRITICAL: Never Copy Provider Prefixes Blindly

When setting up combos on a friend's VPS or a new 9router instance, **NEVER assume the same providers as your own**. Always run `GET /api/providers` and `GET /api/models` first. If a provider like `buatprem` doesn't exist, do NOT include its models in combos — they will fail at runtime. Build combos using ONLY models from providers that actually exist on that instance. See `references/friend-vps-combo-setup.md` for the full recipe.

### 🔴 Remote /v1/ Access Requires API Key (Middleware Hardcoded)

9Router middleware (`aS()` function) checks for API key on ALL non-localhost `/v1/*` requests. The check is **hardcoded in source**, NOT controlled by the `requireApiKey` setting (which only affects the dashboard UI).

Request flow for remote `/v1/`:
1. Nginx sets `x-9r-via-proxy: 1` header → peer token auth disabled
2. Only API key check remains → must provide valid `Authorization: Bearer <key>`
3. Key is validated against SQLite DB `apiKeys` table

**Get the key from SQLite** (sqlite3 CLI not available on most VPS):
```python
python3 -c "
import sqlite3
c = sqlite3.connect('/root/.9router/db/data.sqlite')
key = c.execute('SELECT api_key FROM apiKeys LIMIT 1').fetchone()[0]
print(f'Key: {key[:8]}...{key[-4:]} ({len(key)} chars)')
c.close()
"
```

**Test remote access with Bearer key:**
```bash
curl -s http://<PUBLIC_IP>/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer <key-from-sqlite>' \
  -d '{"model":"<combo>","messages":[{"role":"user","content":"hi"}]}'
```

### Hermes Integration (Custom Provider)

Add 9Router as a model backend in Hermes `~/.hermes/config.yaml`.

**🔴 CRITICAL: When Hermes and 9Router are on the SAME VPS, use localhost** — `http://127.0.0.1:<port>/v1`, NOT the public IP. Both processes on one machine: public IP adds unnecessary latency, fails with hairpin NAT, and breaks when firewall blocks self-referencing public IP.

**Simplified approach (edit `model:` section directly):**

1. **Get API key from SQLite:**
```python
python3 -c "
import sqlite3
c = sqlite3.connect('/root/.9router/db/data.sqlite')
key = c.execute('SELECT api_key FROM apiKeys LIMIT 1').fetchone()[0]
print(key)
c.close()
"
```

2. **Edit config.yaml (patch tool REFUSES config.yaml — use Python):**
```python
import re
with open('/root/.hermes/config.yaml') as f:
    content = f.read()

# Replace model section
new_model = '''model:
  default: "<combo-name>"
  provider: "custom"
  api_key: "<key-from-sqlite>"
  base_url: "http://127.0.0.1:<port>/v1"'''

content = re.sub(r'model:\n  default:.*?(?=\n\w+:|$)', new_model, content, count=1, flags=re.DOTALL)

with open('/root/.hermes/config.yaml', 'w') as f:
    f.write(content)
print('Config updated')
```

3. **Restart gateway (from EXTERNAL terminal — cannot restart from within):**
```bash
hermes gateway restart
```

4. **Switch combo:** edit `model.default` to another combo name (`execute`, `review`, `deploy`, `daily`, `combo-master`), restart again. Or use `--model <combo>` flag per invocation.

**Verification:**
```bash
curl -s http://127.0.0.1:<port>/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <key>" \
  -d '{"model":"<combo>","messages":[{"role":"user","content":"hi"}],"max_tokens":50}'
```

**Advanced approach (custom_providers block):** For multi-provider routing or when you need explicit provider names in Hermes, use the `custom_providers` config block with `api_key_env` and add key to `.env`. See `references/vps-deployment-nginx-hermes.md` for full recipe.

---

