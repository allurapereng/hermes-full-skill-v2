---
name: api-design
description: 'Use when designing REST routes, status codes and errors.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# api-design

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/api-design/SKILL.md` (sumber asli).

# API Design Patterns

Conventions and best practices for designing consistent, developer-friendly REST APIs.

## When to Activate

- Designing new API endpoints
- Reviewing existing API contracts
- Adding pagination, filtering, or sorting
- Implementing error handling for APIs
- Planning API versioning strategy
- Building public or partner-facing APIs

## Resource Design

### URL Structure

```
# Resources are nouns, plural, lowercase, kebab-case
GET    /api/v1/users
GET    /api/v1/users/:id
POST   /api/v1/users
PUT    /api/v1/users/:id
PATCH  /api/v1/users/:id
DELETE /api/v1/users/:id

# Sub-resources for relationships
GET    /api/v1/users/:id/orders
POST   /api/v1/users/:id/orders

# Actions that don't map to CRUD (use verbs sparingly)
POST   /api/v1/orders/:id/cancel
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
```

### Naming Rules

```
# GOOD
/api/v1/team-members          # kebab-case for multi-word resources
/api/v1/orders?status=active  # query params for filtering
/api/v1/users/123/orders      # nested resources for ownership

# BAD
/api/v1/getUsers              # verb in URL
/api/v1/user                  # singular (use plural)
/api/v1/team_members          # snake_case in URLs
/api/v1/users/123/getOrders   # verb in nested resource
```

## HTTP Methods and Status Codes

### Method Semantics

| Method | Idempotent | Safe | Use For |
|--------|-----------|------|---------|
| GET | Yes | Yes | Retrieve resources |
| POST | No | No | Create resources, trigger actions |
| PUT | Yes | No | Full replacement of a resource |
| PATCH | No* | No | Partial update of a resource |
| DELETE | Yes | No | Remove a resource |

*PATCH can be made idempotent with proper implementation

### Status Code Reference

```
# Success
200 OK                    — GET, PUT, PATCH (with response body)
201 Created               — POST (include Location header)
204 No Content            — DELETE, PUT (no response body)

# Client Errors
400 Bad Request           — Validation failure, malformed JSON
401 Unauthorized          — Missing or invalid authentication
403 Forbidden             — Authenticated but not authorized
404 Not Found             — Resource doesn't exist
409 Conflict              — Duplicate entry, state conflict
422 Unprocessable Entity  — Semantically invalid (valid JSON, bad data)
429 Too Many Requests     — Rate limit exceeded

# Server Errors
500 Internal Server Error — Unexpected failure (never expose details)
502 Bad Gateway           — Upstream service failed
503 Service Unavailable   — Temporary overload, include Retry-After
```

### Common Mistakes

```
# BAD: 200 for everything
{ "status": 200, "success": false, "error": "Not found" }

# GOOD: Use HTTP status codes semantically
HTTP/1.1 404 Not Found
{ "error": { "code": "not_found", "message": "User not found" } }

# BAD: 500 for validation errors
# GOOD: 400 or 422 with field-level details

# BAD: 200 for created resources
# GOOD: 201 with Location header
HTTP/1.1 201 Created
Location: /api/v1/users/abc-123
```

## Response Format

### Success Response

```json
{
  "data": {
    "id": "abc-123",
    "email": "alice@example.com",
    "name": "Alice",
    "created_at": "2025-01-15T10:30:00Z"
  }
}
```

### Collection Response (with Pagination)

```json
{
  "data": [
    { "id": "abc-123", "name": "Alice" },
    { "id": "def-456", "name": "Bob" }
  ],
  "meta": {
    "total": 142,
    "page": 1,
    "per_page": 20,
    "total_pages": 8
  },
  "links": {
    "self": "/api/v1/users?page=1&per_page=20",
    "next": "/api/v1/users?page=2&per_page=20",
    "last": "/api/v1/users?page=8&per_page=20"
  }
}
```

### Error Response

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": [
      {
        "field": "email",
        "message": "Must be a valid email address",
        "code": "invalid_format"
      },
      {
        "field": "age",
        "message": "Must be between 0 and 150",
        "code": "out_of_range"
      }
    ]
  }
}
```

### Response Envelope Variants

```typescript
// Option A: Envelope with data wrapper (recommended for public APIs)
interface ApiResponse<T> {
  data: T;
  meta?: PaginationMeta;
  links?: PaginationLinks;
}

interface ApiError {
  error: {
    code: string;
    messag

## When to Use

- Merancang endpoint REST baru: resource noun plural kebab-case, sub-resource, aksi.
- Meninjau kontrak API lama: method/status code, envelope error, pagination/filter/sort.
- Menyusun respons sukses/koleksi/error dan strategi versi API untuk klien publik.

- Bukan untuk: implementasi handler di framework tertentu atau audit keamanan API (pakai hx-security-review / hx-api-top10-audit).

## Alur kerja

1. Petakan resource dan relasi: `GET /orders`, `GET /orders/{id}/items`; hindari verb di URL kecuali aksi yang tak bisa dipetakan ke CRUD.
2. Tetapkan method + status: 200 baca, 201 + `Location` buat, 204 hapus, 400/422 validasi, 401/403 auth, 404/409, 5xx hanya error server.
3. Pilih satu bentuk envelope (mis. `{data, meta}` atau `{items, nextCursor}`) dan pakai konsisten di semua endpoint.
4. Error: `code`, `message`, `details[]` per field, `requestId`; jangan bungkus error dengan HTTP 200.
5. Pagination: cursor untuk data berubah, `page/limit` untuk data statis; filter/sort sebagai query param terdokumentasi.

## Perintah nyata

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:3000/orders
curl -s -D - 'http://localhost:3000/orders?limit=2' | sed -n '1,12p'
curl -s -X POST http://localhost:3000/orders -H 'Content-Type: application/json' -d '{}' -w '\n%{http_code}\n'
curl -s http://localhost:3000/orders | jq '.items | length'
```

## Jebakan

- Membalas 200 untuk semua kasus (termasuk created dan error) membuat klien tidak bisa membedakan state.
- 500 untuk validasi input; gunakan 400/422 dengan detail field.
- Envelope berubah antar endpoint (`data` vs `items` vs `results`) memecah klien dan dokumentasi.
- 202 tanpa endpoint status membuat klien menebak; sertakan `Location`/cara polling.

## Verifikasi

- Curl endpoint: status code dan `Location` sesuai aturan (201 saat create, 400/422 saat body invalid).
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Bandingkan envelope dua endpoint berbeda; bentuknya harus sama.

## Sumber

Sumber asli: `affaan-m/ECC` — `.agents/skills/api-design/SKILL.md`

- https://learn.microsoft.com/azure/architecture/best-practices/api-design
- https://restfulapi.net/http-status-codes/
- https://www.rfc-editor.org/rfc/rfc9110
- https://github.com/affaan-m/ECC
