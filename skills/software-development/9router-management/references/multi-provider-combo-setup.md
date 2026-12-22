# Multi-Provider Combo Setup

## Trigger
When adding multiple LLM providers to a single 9router instance and building cross-provider combos.

## Recipe

### 1. Discover existing providers
```bash
curl -s http://127.0.0.1:<port>/api/providers -b cookies.txt
```
Returns `connections[]` with `id`, `prefix`, `defaultModel`, `baseUrl`.

### 2. Add each provider
```bash
# Zyvenox
curl -s http://127.0.0.1:<port>/api/providers -X POST \
  -H "Content-Type: application/json" -b cookies.txt \
  -d '{"provider":"zyvenox","apiKey":"sk-...","name":"Zyvenox","defaultModel":"mimo-v2.5","baseUrl":"https://api.zyvenox.tech/v1","apiType":"chat","providerSpecificData":{"prefix":"Venox"}}'

# ArtBloom
curl -s http://127.0.0.1:<port>/api/providers -X POST \
  -H "Content-Type: application/json" -b cookies.txt \
  -d '{"provider":"artbloom","apiKey":"...","name":"ArtBloom","defaultModel":"claude-opus-5","baseUrl":"https://api.artbloom.tech/v1","apiType":"chat","providerSpecificData":{"prefix":"artbloom"}}'
```

### 3. Get live model list per provider
```bash
# From 9router (after provider added)
curl -s http://127.0.0.1:<port>/api/models -b cookies.txt | jq '.models[].fullModel'

# From upstream directly
curl -s https://api.zyvenox.tech/v1/models -H "Authorization: Bearer sk-..." | jq '.data[].id'
```

### 4. Build cross-provider combos
Combo model format: `prefix/model`. Mix providers freely:
```json
{
  "name": "brainstorm",
  "models": ["Venox/mimo-v2.6", "artbloom/claude-opus-5"],
  "kind": null
}
```

### 5. Combo template (budget-conscious)
| Combo | Models | Strategy | Purpose |
|-------|--------|----------|---------|
| brainstorm | cheap + premium | fallback | Reasoning, creative |
| execute | fast only | fallback | Code, task execution |
| review | premium first | fallback | Code review, analysis |
| deploy | cheap | fallback | Deploy, ops |
| daily | cheap round-robin | round-robin | Casual queries |
| combo-master | ALL models | round-robin | Load balancing |

### 6. Budget strategy
- **Cheap primary, premium fallback**: put Zenyvenox/fast models first in fallback chain
- **Round-robin for daily**: distributes usage across providers
- **Reserve premium for review**: only Claude Opus in review combo
- **combo-master**: round-robin across all — auto-failover on rate limit

## Pitfalls
- PUT for provider update requires ALL fields, not just the changed one
- Some providers have image models (gpt-image-2.5) — don't mix with text combos
- Model name MUST match upstream exactly — case-sensitive
- `requireApiKey` PATCH may not persist — use cookie jar auth as workaround