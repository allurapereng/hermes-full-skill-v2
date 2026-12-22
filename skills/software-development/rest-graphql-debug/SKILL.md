---
name: rest-graphql-debug
description: 'Use when debugging REST or GraphQL API failures.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# API Testing & Debugging

Drive REST and GraphQL diagnosis through Hermes tools — `terminal` for `curl`, `execute_code` for Python `requests`, `web_extract` for vendor docs. Isolate the failing layer before guessing at the fix.

## When to Use

- API returns unexpected status or body
- Auth fails (401/403 after token refresh, OAuth, API key)
- Works in Postman but fails in code
- Webhook / callback integration debugging
- Building or reviewing API integration tests
- Rate limiting or pagination issues

Skip for UI rendering, DB query tuning, or DNS/firewall infra (escalate).

- Bukan untuk: kode UI yang menampilkan error → `software-development/frontend-patterns`; root cause setelah lapisan gagal terisolasi → `software-development/systematic-debugging`; menguji keamanan endpoint → `security/api-security`.

**Pemicu tambahan:**
- HTTP 200 tetapi isi kosong/salah, atau 401 setelah refresh token.
- GraphQL membalas 200 dengan `errors[]` dan data null.
- Works di Postman tetapi gagal di kode (header/body/encoding beda).

## Core Principle

**Isolate the layer, then fix.** A 200 OK can hide broken data. A 500 can mask a one-character auth typo. Walk the chain in order; never skip a step.

```
1. Connectivity   → can we reach the host at all?
1.5 Timeouts      → connect-slow vs read-slow?
2. TLS/SSL        → cert valid and trusted?
3. Auth           → credentials correct and unexpired?
4. Request format → payload shape match server expectations?
5. Response parse → does our code accept what came back?
6. Semantics      → does the data mean what we assume?
```

## Pagination & Idempotency

**Pagination.** Verify you're getting *all* results. Look for `next_cursor`, `next_page`, `total_count`. Two patterns:
- Offset (`?limit=100&offset=200`) — simple, can skip items if data shifts.
- Cursor (`?cursor=abc123`) — preferred for live or large datasets.

**Idempotency.** For non-idempotent operations (POST), send `Idempotency-Key: <uuid>` so retries don't double-charge / double-create. Mandatory for payments and orders.

## Contract Validation

Catch schema drift before it hits production:

```python
execute_code('''
import requests

def validate_user(data: dict) -> list[str]:
    errors = []
    required = {"id": int, "email": str, "created_at": str}
    for field, expected in required.items():
        if field not in data:
            errors.append(f"missing field: {field}")
        elif not isinstance(data[field], expected):
            errors.append(f"{field}: want {expected.__name__}, got {type(data[field]).__name__}")
    return errors

resp = requests.get(f"{BASE}/users/1", headers=HEADERS, timeout=10)
issues = validate_user(resp.json())
if issues:
    print(f"contract violations: {issues}")
''')
```

Run after API upgrades, when integrating new third parties, or in CI smoke tests.

## Correlation IDs

Always capture the provider's request ID — fastest path to vendor support:

```python
execute_code('''
import requests
resp = requests.post(url, json=payload, headers=headers, timeout=10)
request_id = (
    resp.headers.get("X-Request-Id")
    or resp.headers.get("X-Trace-Id")
    or resp.headers.get("CF-Ray")  # Cloudflare
)
if resp.status_code >= 400:
    print(f"failed status={resp.status_code} req_id={request_id} ts={resp.headers.get('Date')}")
''')
```

**Vendor bug-report template:**

```
Endpoint:    POST /api/v1/orders
Request ID:  req_abc123xyz
Timestamp:   2026-03-17T14:30:00Z
Status:      500
Expected:    201 with order object
Actual:      500 {"error":"internal server error"}
Repro:       curl -X POST … (auth: <REDACTED>)
```

## Regression Test Template

Drop this into `tests/` and run via `terminal('pytest tests/test_api_smoke.py -v')`:

```python
import os, requests, pytest

BASE_URL = os.environ.get("API_BASE_URL", "https://api.example.com")
TOKEN    = os.environ.get("API_TOKEN", "")
HEADERS  = {"Authorization": f"Bearer {TOKEN}"}

class TestAPISmoke:
    def test_health(self):
        resp = requests.get(f"{BASE_URL}/health", timeout=5)
        assert resp.status_code == 200

    def test_list_users_returns_array(self):
        resp = requests.get(f"{BASE_URL}/users", headers=HEADERS, timeout=10)
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data.get("data", data), list)

    def test_get_user_required_fields(self):
        resp = requests.get(f"{BASE_URL}/users/1", headers=HEADERS, timeout=10)
        assert resp.status_code in (200, 404)
        if resp.status_code == 200:
            user = resp.json()
            assert "id" in user and "email" in user

    def test_invalid_auth_returns_401(self):
        resp = requests.get(
            f"{BASE_URL}/users",
            headers={"Authorization": "Bearer invalid-token"},
            timeout=10,
        )
        assert resp.status_code == 401
```

## Security

### Token handling
- Never log full tokens. Redact: `Bearer <REDACTED>`.
- Never hardcode tokens in scripts. Read from env (`os.environ["API_TOKEN"]`) or `${HERMES_HOME:-~/.hermes}/.env`.
- Rotate immediately if a token surfaces in logs, error messages, or git history.

### Safe logging

```python
def redact_auth(headers: dict) -> dict:
    sensitive = {"authorization", "x-api-key", "cookie", "set-cookie"}
    return {k: ("<REDACTED>" if k.lower() in sensitive else v) for k, v in headers.items()}
```

### Leak checklist

- [ ] **Credentials in URLs.** API keys in query strings end up in server logs, browser history, referrer headers — use headers.
- [ ] **PII in error responses.** `404 on /users/123` shouldn't reveal whether the user exists (enumeration).
- [ ] **Stack traces in prod.** 500s shouldn't leak file paths, framework versions.
- [ ] **Internal hostnames/IPs.** `10.x.x.x`, `internal-api.corp.local` in error bodies.
- [ ] **Tokens echoed back.** Some APIs include the auth token in error details. Verify they don't.
- [ ] **Verbose `Server` / `X-Powered-By`.** Stack-info leaks. Note for security review.

## Output Format

When reporting findings:

```
## Finding
Endpoint: POST /api/v1/users
Status:   422 Unprocessable Entity
Req ID:   req_abc123xyz

## Repro
curl -X POST https://api.example.com/api/v1/users \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer <REDACTED>' \
  -d '{"name":"test"}'

## Root Cause
Missing required field `email`. Server validation rejects before processing.

## Fix
-d '{"name":"test","email":"test@example.com"}'
```

## Related

- `systematic-debugging` — once the failing API layer is isolated, root-cause your code
- `test-driven-development` — write the regression test before shipping the fix

## Detail references
- `references/layered-debug-flow.md` — Layered Debug Flow
- `references/http-status-playbook.md` — HTTP Status Playbook
- `references/hermes-tool-patterns.md` — Hermes Tool Patterns
- `references/5-minute-quickstart.md` — 5-Minute Quickstart

## Alur Kerja

1. **Ulangi tangga di Core Principle** dari atas; satu langkah satu hipotesis.
2. **Simpan bukti per langkah**: status, header, body (redaksi token) ke berkas.
3. **GraphQL: HTTP 200 belum sukses** — periksa `errors[]`, `extensions.code`, dan `data` null.
4. **Tulis reproduksi `curl` minimal** sebelum menyentuh kode aplikasi.
5. **Perbaiki di lapisan yang gagal**, lalu tambahkan tes regresi yang gagal sebelum perbaikan.

## Perintah

```bash
curl -sS -o /dev/null -w '%{http_code} dns=%{time_namelookup} conn=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n' https://api.example.com/health
curl -sS -D /tmp/h.txt -H "Authorization: Bearer $TOKEN" https://api.example.com/v1/me -o /tmp/b.json
head -20 /tmp/h.txt; jq . /tmp/b.json
curl -sS https://api.example.com/graphql -H 'Content-Type: application/json' -d '{"query":"{__typename}"}'
printf '{"query":"{__schema{queryType{name}}}"}' | curl -sS -H 'Content-Type: application/json' --data-binary @- https://api.example.com/graphql | jq .
openssl s_client -connect api.example.com:443 -servername api.example.com </dev/null | openssl x509 -noout -dates -subject
```

## Jebakan

- GraphQL selalu 200; cek `errors[0].message` dan `extensions.code`, bukan hanya status.
- `curl -I` = HEAD; server bisa membalas 405. Pakai GET dengan `-D -`.
- Token dari file membawa newline → 401; `TOKEN=$(tr -d '\n' < token.txt)`.
- JWT `exp` memakai UTC; clock skew > beberapa menit → `date -u` dan `nbf`/`exp`.
- `HTTP_PROXY`/`NO_PROXY` mengubah jalur; bandingkan dengan `curl --noproxy '*'`.
- 429 perlu `Retry-After`; retry tanpa backoff memperburuk rate limit.
- 415 karena `Content-Type` hilang; 400 dengan body HTML biasanya WAF, bukan API.
- Pagination: cek `hasNextPage`/cursor; parameter `page` yang diabaikan server menghasilkan data berulang.

## Sumber

- https://www.rfc-editor.org/rfc/rfc9110
- https://graphql.org/learn/serving-over-http/
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
