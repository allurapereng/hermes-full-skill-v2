# 9Router v2 — Provider & Custom Node API (v0.5.91)

How to add an OpenAI-compatible provider programmatically (no dashboard clicking).

## Auth
- Dashboard API is cookie-JWT. Login: `curl -c jar -X POST http://127.0.0.1:20128/api/auth/login -H 'Content-Type: application/json' -d '{"password":"<PW>"}'`
- Tailscale/LAN access still requires the password (no Tailscale bypass in v2).
- Endpoints under `/api/*` are auth-gated; `/v1/*` needs an API key from `/api/keys` (unless `requireApiKey` is off).
- `/root/.9router/auth/cli-secret` is for the CLI, NOT a substitute for the dashboard cookie (Bearer/cookie/x-api-key with that value all return 401 on /api/*).

## Two-step: node first, then connection
A custom OpenAI-compatible provider is TWO records: a **provider node** (id `openai-compatible-chat-<uuid>`) holding prefix + baseUrl + apiType, and a **connection** pointing at that node id.

### 1. Create the node
```
POST /api/provider-nodes
{"name":"Gitlawb","prefix":"gitlawb","apiType":"chat","baseUrl":"http://127.0.0.1:19911/v1","type":"openai-compatible"}
```
- `type` also accepts `custom-embedding`, `anthropic-compatible`.
- `apiType` for openai-compatible must be `chat` or `responses`.
- Missing name/prefix -> 400. Returns `{node:{id,prefix,apiType,baseUrl,name,...}}`.
- `GET /api/provider-nodes` lists all nodes.

### 2. Create the connection
```
POST /api/providers
{"provider":"openai-compatible-chat-<uuid>","apiKey":"<upstream key, or any non-empty string>","name":"Gitlawb"}
```
- `provider`: a built-in provider id OR a provider-node id. If the id is a custom node, 9router copies `prefix`/`apiType`/`baseUrl`/`nodeName` into `providerSpecificData` and rejects unknown nodes with 404 "OpenAI Compatible node not found".
- `apiKey` must be non-empty; a placeholder is fine for keyless upstreams.
- Name collision -> PROVIDER_NAME_CONFLICT.
- Model reference format everywhere downstream: `<prefix>/<model-id>` (e.g. `gitlawb/xiaomi/mimo-v2.5-pro`).

### 3. Verify
```
GET  /api/providers/<connectionId>/models   # 9router fetches <baseUrl>/models through the node
POST /api/providers/<connectionId>/test     # {"valid":true}\n```
Then a real call: `POST /v1/chat/completions` with `Authorization: Bearer <key from /api/keys>` and `{"model":"<prefix>/<model>"}`.

## Combo strategies live in settings, not the combo object
`POST /api/combos {name, models[]}` creates the combo; the strategy goes in `PATCH /api/settings {comboStrategies:{<name>:{fallbackStrategy:"fallback"|"round-robin"|"fusion"}}}`.

## Pitfalls
- A generic "-d '{}'" on a route that expects a body returns 400/500, not a schema. Probe with the real fields.
- 9router wraps upstream errors and appends its own backoff note: `[<provider>/<model>] [402]: {...} (reset after 2m)`. The bracket prefix identifies which provider/model actually answered, which is how you tell a routing problem from an upstream problem.
- `pm2 list` id for 9router on the new VPS is 14; the REST proxy sits beside it (id 15).
