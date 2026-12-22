---
name: 9router-management
description: Use when managing 9router combos or strategies.
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# 9router Combo & Routing Management

## When to Use

- Creating, modifying, testing, or debugging **model combos** (`POST/PUT/DELETE /api/combos`) in the local 9router AI gateway (deployed at `/root/9router/`, port 20127, PM2 process `9router`).
- Setting or auditing **routing strategies** per combo (`comboStrategies`, `comboStrategy`, `comboStickyRoundRobinLimit`) via `/api/settings`.
- Auditing provider/model health and rebuilding combos from survivors (see `references/model-health-testing.md`).
- Diagnosing a combo that "doesn't answer": auth gate, upstream key expiry, or a broken page route after a build.
- Bukan untuk: memilih model/provider untuk sesi Hermes ini (itu `hermes-model-panel`), menambah akun provider baru di luar gateway, atau menyunting berkas di `payments/`/kategori agen lain.

## Trigger
Use when creating, modifying, testing, or debugging model combos and routing strategies in the 9router local AI gateway.

## Alur Kerja

1. **Login sekali** dengan cookie jar (`/tmp/9r_cookies.txt`) — jangan ekstrak token pakai grep/sed (terpotong).
2. **Baca state**: `GET /api/combos` dan `GET /api/settings` → catat combo + strategy yang ada sebelum mengubah.
3. **Buat/ubah combo**: `POST /api/combos` (name regex `[a-zA-Z0-9_.\-]+`, unik) atau `PUT /api/combos/:id`.
4. **Set strategi**: `PATCH /api/settings` dengan objek `comboStrategies` (bukan `PUT`).
5. **Verifikasi**: `GET` ulang combos & settings; bandingkan dengan yang diminta.
6. **Uji satu request per combo** lewat `/v1/chat/completions`; baca `response.model` untuk tahu model mana yang menjawab.
7. **Bila menyentuh UI/route**: build → salin `.next/static` ke standalone → `pm2 restart 9router` → `curl` halaman `/dashboard/<route>` harus 200 sebelum lapor selesai.

---

## Auth Flow (CRITICAL)

1. **Login**: `POST /api/auth/login` with `{"password":"<INITIAL_PASSWORD>"}` → returns `{"success":true}` + `Set-Cookie: ***`
2. **All API calls**: Use `Cookie: ***` header
3. **Bearer token does NOT work** — only cookie auth
4. Default password: `admin123` (from `.env` `INITIAL_PASSWORD`)

### Cookie Jar Method (RECOMMENDED — reliable)

The `grep + sed` token extraction method TRUNCATES the JWT (returns ~13 chars instead of ~140). **Always use a cookie jar file** instead:

```bash
# Login — saves auth_token cookie to jar
curl -s http://127.0.0.1:20127/api/auth/login \
  -X POST -H "Content-Type: application/json" \
  -d '{"password":"admin123"}' -c /tmp/9r_cookies.txt

# All subsequent calls use the jar (-b)
curl -s http://127.0.0.1:20127/api/combos -b /tmp/9r_cookies.txt
curl -s http://127.0.0.1:20127/api/settings -b /tmp/9r_cookies.txt
```

When scripting with `execute_code` (Python), run login once, then pass `-b /tmp/9r_cookies.txt` to every subsequent curl call. The cookie jar persists across terminal() calls since the filesystem is shared.

---

## Combo API Endpoints

### List Combos
```
GET /api/combos
→ {"combos": [{id, name, kind, models[], createdAt, updatedAt}]}
```

### Create Combo
```
POST /api/combos
Body: {"name": "<combo-name>", "models": ["<model1>", "<model2>"], "kind": null}
→ 201 {id, name, kind, models[], createdAt, updatedAt}
```
- Name regex: `/^[a-zA-Z0-9_.\-]+$/` (letters, numbers, `-`, `_`, `.` only)
- Name must be unique (409 if exists)
- `models` = array of `prefix/model` strings (e.g. `"buatprem/gpt-5.6"`)

### Delete Combo
```
DELETE /api/combos/:id
→ {"success": true}
```

### Update Combo
```
PUT /api/combos/:id
Body: {"name": "...", "models": [...], "kind": null}
```

---

## Strategy Configuration (Settings API)

Strategies are stored per-combo in settings, NOT in the combo itself.

### Read Current Strategies
```
GET /api/settings
→ {..., "comboStrategies": {"comboName": {"fallbackStrategy": "fallback"}}, ...}
```

### Set Strategy Per Combo (PATCH, not PUT!)
```
PATCH /api/settings
Body: {
  "comboStrategies": {
    "brainstorm": {"fallbackStrategy": "fallback"},
    "execute": {"fallbackStrategy": "round-robin"},
    "review": {"fallbackStrategy": "fallback"},
    "deploy": {"fallbackStrategy": "fallback"},
    "daily": {"fallbackStrategy": "round-robin"}
  }
}
```

### Global Default Strategy
- `comboStrategy`: global default (`"fallback"`) — used when combo has no specific strategy
- `comboStickyRoundRobinLimit`: default `1` — requests per model before round-robin switches
- Per-combo override via `comboStrategies[name]` takes precedence over global

### Fusion-Specific Settings
```json
{
  "comboStrategies": {
    "my-fusion": {
      "fallbackStrategy": "fusion",
      "judgeModel": "buatprem/gpt-5.6",
      "fusionTuning": {"minPanel": 2, "stragglerGraceMs": 8000, "panelHardTimeoutMs": 90000}
    }
  }
}
```

---

## Testing Combos

### Audit all provider models + rebuild combos from survivors

When asked to "test every provider/model, drop the dead ones, rebuild the combos": follow `references/model-health-testing.md` — pull the live catalog per connection, batch test with Cookie + Bearer, apply the classification table (HTTP 200 with empty content is NOT dead: reasoning models need a large `max_tokens`), rebuild combos from the alive set with reasoning models last, prune providers only after asserting no combo references them, then one test request per combo.

### Test via /v1/chat/completions
```bash
curl -s http://127.0.0.1:20127/v1/chat/completions \
  -X POST -H "Content-Type: application/json" \
  -d '{"model":"<combo-name>","messages":[{"role":"user","content":"Say TEST OK"}],"stream":false,"max_tokens":50}'
```

### requireApiKey Gate
- When `requireApiKey: ***` in settings, `/v1/*` requests need `Authorization: Bearer <apikey>`
- Disable for local testing: `PATCH /api/settings` with `{"requireApiKey": false}`
- Re-enable after testing if exposing externally

### Provider "API key expired" Errors
- When upstream provider key expires, 9router returns `[provider/model] [401]: API key expired (reset after 2m)`
- This is an **upstream provider issue**, NOT a combo/routing issue
- Combo routing itself is working correctly — the error proves the request reached the provider
- Fallback strategy will auto-try next model if one exists

---

## Full Workflow: Create + Configure + Test Combos

1. Login → extract `auth_token` cookie
2. `POST /api/combos` for each combo (name + models array)
3. `PATCH /api/settings` with `comboStrategies` mapping each combo to its strategy
4. Verify: `GET /api/combos` + `GET /api/settings`
5. Test each: `POST /v1/chat/completions` with `model: <combo-name>`
6. Check `response.model` field — shows which upstream model actually answered
7. Fallback combos: if first model fails, check if second model answered (proves fallback works)

---

## Perintah Nyata

```bash
# 0. Proses & port hidup?
pm2 list | grep -E '9router|name'
curl -s -o /dev/null -w 'health %{http_code}\n' http://127.0.0.1:20127/

# 1. Login sekali, lalu cek cookie tersimpan (jangan print isinya)
curl -s http://127.0.0.1:20127/api/auth/login -X POST \
  -H 'Content-Type: application/json' -d '{"password":"admin123"}' -c /tmp/9r_cookies.txt
grep -c auth_token /tmp/9r_cookies.txt

# 2. Snapshot state sebelum mengubah (buat pembanding nanti)
curl -s -b /tmp/9r_cookies.txt http://127.0.0.1:20127/api/combos | jq -c '.combos[]|{name,models}' \
  | sort > /tmp/9r-combos-before.txt
curl -s -b /tmp/9r_cookies.txt http://127.0.0.1:20127/api/settings | jq '.comboStrategies' \
  > /tmp/9r-strat-before.json

# 3. Buat combo (name harus cocok [a-zA-Z0-9_.-]+)
curl -s -b /tmp/9r_cookies.txt http://127.0.0.1:20127/api/combos -X POST \
  -H 'Content-Type: application/json' \
  -d '{"name":"daily","models":["buatprem/gpt-5.6","buatprem/gpt-5.6-mini"],"kind":null}' | jq .

# 4. Set strategi per combo (PATCH!)
curl -s -b /tmp/9r_cookies.txt http://127.0.0.1:20127/api/settings -X PATCH \
  -H 'Content-Type: application/json' \
  -d '{"comboStrategies":{"daily":{"fallbackStrategy":"round-robin"}}}' | jq '.comboStrategies.daily'

# 5. Verifikasi state == yang diminta
curl -s -b /tmp/9r_cookies.txt http://127.0.0.1:20127/api/combos | jq -c '.combos[]|{name,models}' \
  | sort | diff /tmp/9r-combos-before.txt - ; echo "diff_exit=$?"

# 6. Uji request + lihat model yang menjawab
curl -s http://127.0.0.1:20127/v1/chat/completions -X POST \
  -H 'Content-Type: application/json' \
  -d '{"model":"daily","messages":[{"role":"user","content":"Say TEST OK"}],"stream":false,"max_tokens":50}' \
  | jq '{model, content: (.choices[0].message.content // empty), error}'

# 7. Route UI (kalau build): standalone + restart + curl 200
npm run build 2>&1 | grep -E '/dashboard/(combo|model)'
cp -r .next/static .next/standalone/.next/static
pm2 restart 9router
curl -s -o /dev/null -w 'page %{http_code}\n' \
  http://127.0.0.1:20127/dashboard/combo-llm -b /tmp/9r_cookies.txt
```

---

## Verification Rule (MANDATORY)

**Never declare a 9router feature "done/selesai" without real HTTP output proving it works.** Build success ≠ route correctness. A page can compile as `/combo-llm` while the sidebar links to `/dashboard/combo-llm` — silent 404 in browser. After ANY build or route change:

1. Check route path in build output: `npm run build 2>&1 | grep <route>` — verify it shows `/dashboard/<route>` not just `/<route>`
2. Copy static assets: `cp -r .next/static .next/standalone/.next/static`
3. Restart: `pm2 restart 9router`
4. Curl the actual page URL: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:20127/dashboard/<route> -b /tmp/9r_cookies.txt` — MUST return 200
5. Only THEN report success to the user

---

## Jebakan

- **Ekstrak JWT dengan grep/sed** → token terpotong (~13 vs ~140 char) dan semua panggilan 401. Pakai `-c/-b` cookie jar.
- **`PUT /api/settings` untuk strategi.** Endpoint settings menerima `PATCH`; `PUT` tidak mengubah `comboStrategies` seperti yang diharapkan.
- **Mengira strategi tersimpan di combo.** Letaknya di settings (`comboStrategies[name]`), combo hanya `name/models/kind`.
- **`requireApiKey` masih true** saat uji `/v1/*` → 401 yang dikira combo rusak. Matikan sementara lalu hidupkan lagi.
- **Menganggap "API key expired" sebagai bug routing.** Itu 401 dari upstream; rute sudah benar. Fallback akan mencoba model berikutnya.
- **Nama combo dengan spasi/simbol** → ditolak regex atau 409 bila duplikat.
- **Build tanpa menyalin `.next/static` ke standalone** → halaman 200 tapi tanpa CSS/JS.
- **Route `/combo-llm` vs `/dashboard/combo-llm`** — cek keluaran build; sidebar bisa menunjuk path yang tidak ada.
- **Melaporkan selesai dari "npm run build sukses".** Wajib `curl` 200 pada URL sebenarnya dan `response.model` untuk combo.
- **Port bukan 20127 / host lain** — cek `pm2 list` dan `.env`, jangan hardcode tanpa verifikasi.

---

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://nextjs.org/docs/app/guides/self-hosting — mode standalone, penyalinan `.next/static`, menjalankan `server.js`.
- https://pm2.keymetrics.io/docs/usage/process-management/ — `pm2 restart/list/logs` untuk proses `9router`.
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies — cookie jar, `Set-Cookie`, dan header `Cookie`.
- https://platform.openai.com/docs/api-reference/chat — bentuk request/response `/v1/chat/completions` (`model`, `choices`, `max_tokens`).

## Detail references
- `references/detail-references.md` — Detail references
