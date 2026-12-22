---
name: airtable
description: "Use when calling Airtable REST API with a PAT."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [airtable, api, rest, curl, records, pagination]
triggers:
  - "baca/tulis record Airtable lewat curl"
  - "Airtable personal access token / scopes / base access"
  - "pagination offset, filterByFormula, typecast"
  - "update/delete record Airtable"
dependencies: [curl, token PAT Airtable di .env, python3 atau jq untuk parse JSON]
metadata:
  hermes:
    category: productivity
---

# Airtable — Bases, Tables & Records

Akses REST API langsung dengan `curl` + Personal Access Token. Tanpa MCP, tanpa OAuth flow,
tanpa SDK.

## When to use

- User sebut Airtable base/tabel dan minta baca, filter, buat, update, atau hapus record.
- Perlu query `filterByFormula`, paginasi `offset`, atau batch create/update.
- Setup PAT/scopes/akses base atau mendiagnosis 401/403/429.

**Bukan untuk:** data di spreadsheet lokal (`xlsx`); Notion (`notion`); katalog/checkout toko
(`shop`/`shopify`); membaca schema saja tanpa record.

## Prasyarat & auth

1. PAT di https://airtable.com/create/tokens (prefix `pat...`).
2. Scopes minimum: `data.records:read`, `data.records:write`, `schema.bases:read`.
3. **Akses base**: di UI token yang sama, tambahkan tiap base ke daftar **Access**. PAT
   di-scope per base — token valid di base yang salah → `403`.
4. Token di `${HERMES_HOME:-~/.hermes}/.env`: `AIRTABLE_API_KEY=pat_...`.
5. Header: `Authorization: Bearer $AIRTABLE_API_KEY`. Semua request HTTPS.
   Legacy key `key...` sudah mati (Feb 2024); `api_key` di URL query tidak didukung.

## Dasar API

- Endpoint `https://api.airtable.com/v0`. Body JSON; `Content-Type: application/json` untuk POST/PATCH/PUT/DELETE berbody.
- Object ID: base `app...`, table `tbl...`, record `rec...`, field `fld...` — ID tak berubah, nama bisa; pakai ID di otomasi.
- **Rate limit 5 request/detik/base**; `429` → back off. `pageSize` maks 100, paginasi via `offset`.
- Create/update batch: maks **10 record per request**.
- Selalu `curl -s`; pipe `python -m json.tool` atau `jq`.

```bash
curl -s "https://api.airtable.com/v0/$BASE_ID/$TABLE?maxRecords=5" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" | python -m json.tool
```

## Bentuk field saat menulis

| Tipe | Shape |
|---|---|
| Text / Long text | `"Name": "hello"` |
| Number | `"Score": 42` |
| Checkbox | `"Done": true` |
| Single select | `"Status": "Todo"` (opsi harus ada kecuali `typecast:true`) |
| Multi-select | `"Tags": ["urgent","bug"]` |
| Date / DateTime UTC | `"Due": "2026-04-01"` / `"At": "2026-04-01T14:30:00.000Z"` |
| URL/Email/Phone | `"Link": "https://…"` |
| Attachment | `"Files": [{"url":"https://…"}]` (Airtable fetch + rehost) |
| Linked record | `"Owner": ["recXXXXXXXXXXXXXX"]` |
| User | `"AssignedTo": {"id":"usrXXXXXXXXXXXXXX"}` |

`typecast:true` di level atas body = konversi otomatis best-effort (mis. `"42"`→`42`, opsi select
baru). Default mati untuk integritas data.

## Langkah kerja

1. **Resolve base & table**: pakai ID dari URL/API; bila hanya nama, `GET /v0/meta/bases` (scope `schema.bases:read`).
2. **Baca**: `filterByFormula`, `view`, `fields[]`, `sort[0][field]`, `pageSize`. Encode formula dengan `--data-urlencode`/`python -c urllib.parse.quote`.
3. **Paginasi loop** sampai `offset` hilang.
4. **Tulis**: kirim `records` (≤10), cek `createdRecords`/`updatedRecords`/`records` di respons; simpan ID.
5. **Verifikasi**: `GET /v0/{base}/{table}/{recordId}` untuk record yang diubah; cocokkan field.
6. **Hapus**: satu per satu (`DELETE .../{id}`) atau batch ≤10; baca ulang untuk memastikan 404/NOT_FOUND.

```bash
OFFSET=""
while :; do
  URL="https://api.airtable.com/v0/$BASE_ID/$TABLE?pageSize=100"
  [ -n "$OFFSET" ] && URL="$URL&offset=$OFFSET"
  RESP=$(curl -s "$URL" -H "Authorization: Bearer $AIRTABLE_API_KEY")
  echo "$RESP" | python -c 'import json,sys; d=json.load(sys.stdin); [print(r["id"], r["fields"].get("Name","")) for r in d["records"]]'
  OFFSET=$(echo "$RESP" | python -c 'import json,sys; print(json.load(sys.stdin).get("offset",""))')
  [ -z "$OFFSET" ] && break
done
```

```bash
curl -s -X POST "https://api.airtable.com/v0/$BASE_ID/$TABLE" \
  -H "Authorization: Bearer $AIRTABLE_API_KEY" -H "Content-Type: application/json" \
  -d '{"typecast":true,"records":[{"fields":{"Name":"Union Square","Visited":true}}]}'
```

## Edge case

- **403 pada base benar** → base belum masuk daftar Access token, atau scope kurang.
- **422 `INVALID_MULTIPLE_CHOICE_OPTIONS`** → opsi select belum ada; kirim `typecast:true` atau buat opsinya.
- **Formula gagal (`INVALID_FILTER_BY_FORMULA`)** → kutip nama field dengan `{Nama}`, escape kutip tunggal jadi `\'`.
- **>10 record** → pecah batch; jangan kirim 20 sekaligus.
- **429** → jeda + retry; jangan loop cepat.
- **Field kosong** tidak muncul di `fields` response (bukan `null`) — jangan salah kira hilang.
- **Attachment** butuh URL publik; Airtable mengunduh sendiri, URL private gagal.

## Guardrail

- Jangan menghapus record massal tanpa daftar ID + konfirmasi.
- Jangan menaruh token di command line history/log; pakai env var.
- Jangan kirim field yang tak dikenal (422); ambil schema dulu bila ragu.
- Setelah menulis, selalu baca balik sebelum melapor sukses.

## Kriteria selesai

- [ ] Request sukses (2xx) dan respons diparse; error Airtable dibaca, bukan ditelan.
- [ ] Paginasi berhenti karena `offset` habis (bukan ditebak).
- [ ] Record hasil tulis dibaca balik dan cocok.
- [ ] Tidak ada batch >10 atau loop tanpa backoff.

## Sumber

- https://airtable.com/developers/web/api/authentication
- https://airtable.com/developers/web/api/create-records
