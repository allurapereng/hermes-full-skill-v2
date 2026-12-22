# CodeBuddy INTL (codebuddy-intl) Troubleshooting — Verified 2026-08-18

## Symptoms seen
- 10 connections named `Key 1`..`Key 10`, provider `codebuddy-intl`, `isActive: true`
- `testStatus: error`, `lastError: "Provider test not supported"`
- Any `/v1/chat/completions` with `model: "Key 1/deepseek-v4-flash"` → `{"error":"API key required for remote API access"}`
- Direct curl to `https://api.codebuddy.ai/v1/chat/completions` with the stored JWT Bearer → **HTTP 000** (connection failed)

## Root cause
NOT a bad key. The JWT is present (1323 chars) in SQLite. The VPS IP
(103.190.0.122 / Lubu.biz) cannot reach CodeBuddy INTL's upstream
(`api.codebuddy.ai` → resolves to `43.163.17.187`, Tencent Cloud China).
HTTP 000 = blocked / geo-blocked / unreachable. Same result via flashproxy.
9router reports "API key required" only because the upstream request
never completes — it's a downstream connectivity symptom.

## How to inspect without editing
```bash
# List all codebuddy-intl connections + their stored key (read-only)
sqlite3 /root/.9router/runtime/db/data.sqlite \
  "SELECT name, provider, json_extract(data,'$.apiKey') FROM providerConnections WHERE provider='codebuddy-intl';"

# Confirm connectivity from VPS
curl -s -o /dev/null -w "HTTP: %{http_code}\n" --connect-timeout 8 https://api.codebuddy.ai/
# Expect 000 from this VPS.
```

## Delete a dead provider (CN quota-exhausted example)
```bash
curl -s -b /tmp/9r_cookies.txt -X DELETE \
  http://localhost:20127/api/providers/<connection-id>
# returns {"message":"Connection deleted successfully"}
```

## What would make INTL work
- Run 9router from an IP that CAN reach `api.codebuddy.ai` (e.g. a China /
  residential proxy, or a different VPS region), OR
- Route 9router's CodeBuddy INTL traffic through a working China proxy
  (set `connectionProxyUrl` on the connection — note: flashproxy test gave
  HTTP 000 too, so proxy choice matters).

## CN vs INTL recap
| | CodeBuddy CN (`cbcn`) | CodeBuddy INTL (`codebuddy-intl`) |
|---|---|---|
| Domain | copilot.tencent.com (.cn) | api.codebuddy.ai (.ai) |
| Auth | API key `ck_*` | JWT Bearer (stored in data.apiKey) |
| Self-test | works after testUtils.js patch | "not supported" (normal) |
| Common failure | 429 quota exhausted | HTTP 000 unreachable from VPS |
| Fix | buy pack at codebuddy.cn/pro | reachable network / proxy |
