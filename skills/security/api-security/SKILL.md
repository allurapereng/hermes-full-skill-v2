---
name: api-security
description: "Use when testing REST/GraphQL APIs per OWASP."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, api, rest, graphql, jwt, owasp, bola]
triggers:
  - "uji API REST atau GraphQL dengan OWASP API Top 10"
  - "BOLA/IDOR dan BFLA lewat dua akun"
  - "uji JWT alg none, key confusion, kid injection"
dependencies: [burp-suite, jwt-tool, ffuf, kiterunner, curl, jq]
metadata:
  hermes:
    category: security
    tags: [api, rest, graphql, jwt, owasp]
    related_skills: [hx-api-top10-audit, hx-spec-audit-keamanan, api-key-verification]
---

# API Security

Pengujian keamanan API untuk REST / GraphQL / WebSocket / SOAP: dari penemuan endpoint sampai
pengujian otorisasi, otentikasi, dan penyalahgunaan resource. Rujukan utama: **OWASP API Security
Top 10 2023**.

## When to use

- Pengujian API REST (berbasis OpenAPI/Swagger atau blind) pada target berizin.
- Audit GraphQL: introspeksi, batch/alias overload, mutasi via GET, kebocoran field.
- Menguji JWT/OAuth 2.0: alg none, key confusion, kid injection, redirect_uri, PKCE.
- Mencari BOLA/IDOR/BFLA: perbandingan dua akun/dua peran.
- Menguji batas laju/DoS terkontrol dan kebocoran data berlebih di respons.

Bukan untuk: audit kode sumber API (pakai `code-audit`); audit spesifikasi saja (pakai
`hx-spec-audit-keamanan`); uji LLM (pakai `llm-security`).

## ACTION REQUIRED (kerjakan setelah membaca)

1. `NOW`: pastikan target dan izin tertulis (scope + akun uji) ada sebelum permintaan aktif.
2. `NOW`: catat base URL, versi API, dan dua peran minimum (user biasa + admin/readonly).
3. `NEXT`: cek alat: `command -v jwt_tool ffuf kiterunner curl jq` (Burp untuk manual).
4. `NEXT`: simpan semua request/respons mentah; temuan tanpa bukti mentah tidak dihitung.
5. `ACT`: mulai fase 1 (penemuan) — jangan lompat ke eksploitasi.

## Langkah kerja (10 fase)

1. **Penemuan & recon** — endpoint, versi, spec, GraphQL schema.
2. **Otentikasi** — JWT/OAuth, kebocoran token, state/redirect.
3. **Otorisasi objek** — BOLA/IDOR lewat dua akun.
4. **GraphQL khusus** — introspeksi, alias, batch, directive.
5. **Validasi input REST** — mass assignment, NoSQL, SSRF, XXE, parameter pollution.
6. **Logika bisnis & diff** — v1 vs v2, matriks peran, race condition.
7. **WebSocket** — asal, injeksi pesan, ukuran, CSWSH.
8. **Batas laju/DoS** — bypass header, variasi path, payload mahal.
9. **Kebocoran data** — respons berlebih, paginasi, pesan error.
10. **Integrasi CI/CD** — simpan temuan sebagai tes regresi.

## Perintah kunci

```bash
BASE=https://api.example.com
TOKEN_A=...   # akun user biasa
TOKEN_B=...   # akun lain / admin

# Fase 1 — spec, endpoint umum, fuzzing path
curl -s $BASE/openapi.json $BASE/swagger.json $BASE/api-docs | head -c 400
ffuf -u $BASE/FUZZ -w /usr/share/seclists/Discovery/Web-Content/api/objects.txt \
  -H "Authorization: Bearer $TOKEN_A" -mc 200,201,204,401,403,405 -ac

# Fase 3 — BOLA dengan dua sesi (kodifikasi manual, lalu Burp Autorize)
for id in 1 2 3 4 5; do
  curl -s -o /dev/null -w "%{http_code} $id\n" $BASE/v1/users/$id \
    -H "Authorization: Bearer $TOKEN_A"
done
curl -s $BASE/v1/users/1 -H "Authorization: Bearer $TOKEN_B" | jq '.email'

# Fase 2 — JWT (jwt_tool v2.3.0)
python3 jwt_tool.py $JWT                       # decode + cek
python3 jwt_tool.py $JWT -T                    # tamper klaim (exp/role/sub)
python3 jwt_tool.py $JWT -X a                  # alg none
python3 jwt_tool.py $JWT -V -pk public.pem     # RS256→HS256 key confusion
python3 jwt_tool.py -t $BASE/v1/me -rc "jwt=$JWT" -M at   # probe aktif

# Fase 5 — input REST
curl -s -X POST $BASE/v1/users -H "Authorization: Bearer $TOKEN_A" \
  -H 'Content-Type: application/json' \
  -d '{"username":"x","password":"y","is_admin":true,"role":"admin"}'
curl -s "$BASE/v1/search?q=1&role=user&role=admin" -H "Authorization: Bearer $TOKEN_A"
```

GraphQL:

```bash
# Introspeksi penuh / minimal
curl -s $BASE/graphql -H 'Content-Type: application/json' -H "Authorization: Bearer $TOKEN_A" \
  -d '{"query":"{__schema{types{name kind fields{name}}}}"}' | jq '.data.__schema.types | length'

# Alias overload (DoS terkontrol) — 100 alias dalam satu query
python3 - <<'PY'
print('{"query":"{' + ' '.join(f'a{i}:__typename' for i in range(100)) + '}"}')
PY

# Mutasi via GET (CSRF) — cek apakah server menerima
curl -s "$BASE/graphql?query=mutation%7BdeleteUser(id:1)%7Bok%7D%7D" -H "Authorization: Bearer $TOKEN_A"
```

## OWASP API Security Top 10 — 2023

| # | Risiko |
|---|---|
| API1 | Broken Object Level Authorization (BOLA) |
| API2 | Broken Authentication |
| API3 | Broken Object Property Level Authorization (mass assignment/excessive exposure) |
| API4 | Unrestricted Resource Consumption |
| API5 | Broken Function Level Authorization (BFLA) |
| API6 | Unrestricted Access to Sensitive Business Flows |
| API7 | Server Side Request Forgery (SSRF) |
| API8 | Security Misconfiguration |
| API9 | Improper Inventory Management |
| API10 | Unsafe Consumption of APIs |

## Matriks pengujian otorisasi

```text
                   anon   userA   userB   admin
GET /me             ?      ✓       —       ✓     (identitas sendiri)
GET /users/{id}     ?      ?       ?       ✓     (BOLA: id milik userB)
POST /admin/x       403    403     403     ✓     (BFLA: coba method lain)
PATCH /users/{id}   ?      ?       —       ✓     (role/isAdmin field)
DELETE /users/{id}  ?      ?       —       ✓
```

## Fase lanjutan yang spesifik

- **OAuth 2.0**: `redirect_uri` (open redirect / path traversal), `state` hilang, token bocor di
  `Referer`, PKCE tidak dipakai, campuran `response_type=token`.
- **GraphQL**: introspeksi (tiga tingkat: penuh → ringkas → `__schema{types{name}}`),
  alias overload, batch, duplikasi field `__typename`, `@skip/@include` rekursif, field suggestion
  pada pesan error, GraphiQL/Playground terbuka, mutasi via GET, mode tracing.
- **WebSocket**: asal tidak dicek (CSWSH), injeksi pesan, ukuran besar, tipe pesan ambigu.
- **Rate limit**: header `X-Forwarded-For`/`X-Real-IP`, variasi path `/api/`, `/Api/`, `/API/`,
  rotasi IP (proxy pool). Batasi volume di produksi.
- **Kebocoran**: bandingkan respons API vs UI, paginasi `?limit=10000`, stack trace, spec terbuka.
- **Logika bisnis**: diff v1 vs v2 (status/field/latensi), kupon/poin/harga, race condition TOCTOU.

## Tooling

| Alat | Kegunaan |
|---|---|
| Burp Autorize/AuthMatrix | perbandingan dua sesi untuk BOLA/BFLA |
| jwt_tool v2.3.0 | decode, tamper, alg none, key confusion |
| ffuf / Kiterunner | fuzz path dan endpoint tak terdokumentasi |
| Vespasian | tangkap traffic → OpenAPI/GraphQL SDL |
| Entropy | skenario serangan berbasis LLM (5 persona) |
| api.sh | pipeline serangan 8 fase |
| FireTail | 12 uji khusus GraphQL |
| StackHawk/Escape DAST | DAST dan gate CI/CD |

## Jebakan

- Menguji `role=admin` di body lalu menyimpulkan BFLA tanpa memverifikasi apakah field tersimpan.
- Hanya mencoba ID berurutan: coba UUID, preview endpoint, trailing slash, `?id=` alternatif.
- Menganggap 401 = aman; banyak BOLA mengembalikan 200 dengan data kosong.
- Lupa variasi versi: `/v2/admin` dilindungi sementara `/v1/admin` tidak.
- GraphQL: hanya mengandalkan introspeksi — server bisa mematikannya; coba field suggestion.
- Rate-limit: satu 429 bukan bukti aman; uji dengan header `X-Forwarded-For` berbeda.
- Jangan menjalankan DoS nyata di produksi; batasi ke lingkungan uji atau jumlah kecil.
- Menyimpan token asli di laporan — redaksi.
- `jwt_tool -X a` hanya berguna bila library target menerima `alg:none`; uji ulang dengan
  variasi huruf (`none`, `None`, `NONE`) dan nilai `alg` di payload.

## Kriteria selesai

- [ ] Dua peran/akun uji dipakai; matriks otorisasi terisi.
- [ ] Setiap temuan punya request mentah + respons mentah + status.
- [ ] BOLA dibuktikan dengan data milik akun lain (bukan asumsi dari status code).
- [ ] Severity dipetakan ke OWASP API Top 10 2023 dan dampak bisnis.
- [ ] Rekomendasi perbaikan spesifik (cek di server-side handler, bukan di klien).

## Sumber

- OWASP API Security Top 10 2023: <https://owasp.org/API-Security/editions/2023/en/0x11-t10/> (dibuka 2026-12-21)
- jwt_tool v2.3.0: <https://github.com/ticarpi/jwt_tool> (dibuka 2026-12-21)
- GraphQL batching/aliasing: <https://payloadplayground.com/blog/graphql-batching-and-aliasing-attacks> (dibuka 2026-12-21)
- JWT attack guide: <https://pentesterlab.com/blog/jwt-vulnerabilities-attacks-guide>
- `references/rest-graphql-testing.md` — pengujian REST + GraphQL mendalam
- `references/jwt-oauth-testing.md` — JWT + OAuth
- `references/internal-gateway-escalation.md` — gateway internal terbuka → `.env` bocor → registrasi klien → change request → bukti tulis via `Prefer: respond-async`
