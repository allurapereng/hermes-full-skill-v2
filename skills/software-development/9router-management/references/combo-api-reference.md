# 9router Combo API Reference

## Source Code Locations

| File | Purpose |
|------|---------|
| `src/app/api/combos/route.js` | Combo CRUD: GET (list), POST (create) |
| `src/app/api/combos/[id]/route.js` | Combo by-id: PUT (update), DELETE |
| `src/app/api/settings/route.js` | Settings: GET, PATCH (merge update) |
| `src/lib/db/repos/combosRepo.js` | SQLite combo repository (CRUD) |
| `src/lib/db/repos/settingsRepo.js` | Settings repo — `comboStrategies` lives here |
| `src/sse/handlers/chat.js` | Request entry — detects combo, resolves strategy |
| `src/sse/services/model.js` | `getComboModels()` — checks if model string is a combo |
| `open-sse/services/combo.js` | Combo engine: `handleComboChat` (fallback/round-robin), `handleFusionChat` |
| `src/shared/components/ComboFormModal.js` | Dashboard UI for combo create/edit |
| `src/lib/db/schema.js` | SQLite schema (combos table definition) |

## Settings Defaults (from settingsRepo.js)

```javascript
const DEFAULT_SETTINGS = {
  comboStrategy: "fallback",              // global default
  comboStickyRoundRobinLimit: 1,          // requests per model before RR switch
  comboStrategies: {},                    // per-combo overrides
  requireApiKey: false,                   // gate /v1/* endpoints
  // ... other settings
};
```

## Strategy Resolution Logic (chat.js lines 89-128)

```javascript
// 1. Check if model is a combo
const comboModels = await getComboModels(modelStr);

// 2. Resolve strategy: per-combo > global default
const comboStrategies = settings.comboStrategies || {};
const comboSpecificStrategy = comboStrategies[modelStr]?.fallbackStrategy;
const comboStrategy = comboSpecificStrategy || settings.comboStrategy || "fallback";

// 3. Dispatch
if (comboStrategy === "fusion") {
  return handleFusionChat({body, models, handleSingleModel, log, comboName, judgeModel, tuning});
}

const comboStickyLimit = settings.comboStickyRoundRobinLimit;
return handleComboChat({body, models, handleSingleModel, log, comboName, comboStrategy, comboStickyLimit});
```

## Combo Rotation State (combo.js)

Round-robin uses an in-memory Map to track rotation:
```javascript
// Map<comboName, { index: number, consecutiveUseCount: number }>
const comboRotationState = new Map();

function getRotatedModels(models, comboName, strategy, stickyLimit = 1) {
  if (!models || models.length <= 1 || strategy !== "round-robin") {
    return models;  // no rotation needed
  }
  // rotate based on consecutiveUseCount >= stickyLimit
}
```

**Important**: Rotation state is in-memory only — restarts reset round-robin position.

## Fallback Error Detection (accountFallback.js)

```javascript
function checkFallbackError(status, errorText) {
  // Fallback triggers on: 429, 500, 502, 503, 504, and specific error messages
  // Returns { shouldFallback: boolean, cooldownMs: number }
}
```

## Provider Connection Structure (from GET /api/providers)

```json
{
  "connections": [{
    "id": "uuid",
    "defaultModel": "buatprem/auto",
    "testStatus": "active",
    "providerSpecificData": {
      "prefix": "buatprem",
      "apiType": "chat",
      "baseUrl": "https://autoapp.biz.id/v1",
      "nodeName": "autoapp.biz.id"
    },
    "lastUsedAt": "2026-08-05T...",
    "consecutiveUseCount": 1
  }]
}
```

## Models Endpoint (GET /api/models)

```json
{
  "models": [{
    "provider": "buatprem",
    "model": "auto",
    "name": "Auto",
    "fullModel": "buatprem/auto",
    "routedModel": "buatprem/auto",
    "alias": "auto",
    "caps": {
      "vision": true,
      "search": false,
      "reasoning": true,
      "contextWindow": 1000000,
      "maxOutput": 65536
    }
  }]
}
```

## curl Recipes

### Login + Create + Set Strategy + Test (full flow)
```bash
# 1. Login
TOKEN=$(curl -s http://127.0.0.1:20127/api/auth/login \
  -X POST -H "Content-Type: application/json" \
  -d '{"password":"admin123"}' -D - 2>/dev/null \
  | grep -i "set-cookie" | sed 's/.*auth_token=//;s/;.*//')

# 2. Create combo
curl -s http://127.0.0.1:20127/api/combos \
  -X POST -H "Content-Type: application/json" \
  -H "Cookie: auth_token=$TOKEN" \
  -d '{"name":"mycombo","models":["buatprem/gpt-5.6","buatprem/claude-opus-4.8"]}'

# 3. Set strategy (PATCH, not PUT!)
curl -s http://127.0.0.1:20127/api/settings \
  -X PATCH -H "Content-Type: application/json" \
  -H "Cookie: auth_token=$TOKEN" \
  -d '{"comboStrategies":{"mycombo":{"fallbackStrategy":"fallback"}}}'

# 4. Disable API key requirement for testing
curl -s http://127.0.0.1:20127/api/settings \
  -X PATCH -H "Content-Type: application/json" \
  -H "Cookie: auth_token=$TOKEN" \
  -d '{"requireApiKey":false}'

# 5. Test combo
curl -s http://127.0.0.1:20127/v1/chat/completions \
  -X POST -H "Content-Type: application/json" \
  -d '{"model":"mycombo","messages":[{"role":"user","content":"Say OK"}],"stream":false,"max_tokens":50}'
```

### Batch Create Multiple Combos
```bash
COMBOS='[
  {"name":"brainstorm","models":["api.nilovr.studio/oc/nemotron-3-ultra-free"]},
  {"name":"execute","models":["api.nilovr.studio/oc/nemotron-3-ultra-free"]},
  {"name":"review","models":["buatprem/gpt-5.6","buatprem/claude-opus-4.8"]},
  {"name":"deploy","models":["api.nilovr.studio/oc/nemotron-3-ultra-free","buatprem/deepseek-v4-mod"]},
  {"name":"daily","models":["api.nilovr.studio/oc/nemotron-3-ultra-free"]}
]'

echo "$COMBOS" | jq -c '.[]' | while read combo; do
  curl -s http://127.0.0.1:20127/api/combos \
    -X POST -H "Content-Type: application/json" \
    -H "Cookie: auth_token=$TOKEN" \
    -d "$combo"
  echo
done

# Batch set strategies
curl -s http://127.0.0.1:20127/api/settings \
  -X PATCH -H "Content-Type: application/json" \
  -H "Cookie: auth_token=$TOKEN" \
  -d '{"comboStrategies":{
    "brainstorm":{"fallbackStrategy":"fallback"},
    "execute":{"fallbackStrategy":"round-robin"},
    "review":{"fallbackStrategy":"fallback"},
    "deploy":{"fallbackStrategy":"fallback"},
    "daily":{"fallbackStrategy":"round-robin"}
  }}'
```

## Fusion Strategy Details

Fusion = multi-model panel + judge synthesis:
1. Fan-out: all panel models called in parallel (non-streaming, tools stripped)
2. Collect: quorum-based (`minPanel` answers needed before grace timer)
3. Judge: one model synthesizes final answer from all panel responses
4. Degrade: 0 answers → 503, 1 answer → return directly (no fusion)

### Judge Prompt Structure
```
You are the JUDGE in a model-fusion panel. N expert models independently answered.
[Source 1] ...
[Source 2] ...
Do NOT mention multiple models. Produce ONE authoritative final answer.
First analyze: consensus, contradictions, partial coverage, unique insights, blind spots.
Then write the best possible final answer.
```

### Fusion Tuning Defaults
```javascript
{
  minPanel: 2,              // answers needed before straggler grace
  stragglerGraceMs: 8000,   // wait for laggards after quorum
  panelHardTimeoutMs: 90000 // absolute cap
}
```
