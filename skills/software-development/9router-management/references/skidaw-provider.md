# Skidaw Provider (api.skidaw.my.id/v1)

## API Key Format
```
kp-Ln9tn-lQ5lS_B6MFGS08gwT5G6kbeKGAhTOcvBXIqi4
```
Auth header: `Authorization: Bearer kp-...`

## Base URL
```
https://api.skidaw.my.id/v1
```

## Available Models (verified 2026-08-09)
| Model ID | Provider | Type |
|---|---|---|
| `blackboxai/moonshotai/kimi-k3` | Moonshot AI | General / Reasoning |
| `gcli/grok-4.5` | Grok | Strong execution |
| `z-ai/glm-5.2` | Zhipu GLM | Solid review / reasoning |

**Total: 3 models only.** No routing model (no `auto` equivalent).

## Combo Strategy (skidaw-only, no buatprem)

```
brainstorm:   kimi-k3 → glm-5.2 (fallback)
execute:      grok-4.5 → glm-5.2 (round-robin)
review:       glm-5.2 → kimi-k3 (fallback)
deploy:       grok-4.5 → kimi-k3 (fallback)
daily:        glm-5.2 → grok-4.5 (round-robin)
combo-master: brainstorm → execute → review → deploy → daily (round-robin)
```

## Discovery
```bash
curl -s https://api.skidaw.my.id/v1/models \
  -H "Authorization: Bearer kp-Ln9tn-lQ5lS_B6MFGS08gwT5G6kbeKGAhTOcvBXIqi4"
# → {"object":"list","data":[{id, object, created, owned_by},...]}
```

## Notes
- Only 3 models — every combo must recycle from this set
- No autoreload/auto model (unlike buatprem/auto)
- Works with 9router provider type: `openai-compatible-chat`
- Prefix in 9router: `api.skidaw.my.id/v1`
