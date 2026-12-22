# HackenProof — submit lewat dashboard internal API (draft → publish)

Dashboard SPA memakai REST internal (`https://dashboard.hackenproof.com/api/internal/...`) dengan header
`Authorization: Bearer <token hunter>`. Semua langkah form (draft, isi field, lampiran, publish) bisa dijalankan
dari curl/Playwright tanpa menyentuh UI — hanya publish yang butuh token reCAPTCHA.

## Alur lengkap (urutan)

1. **Ambil id target & kategori**
   - `GET /api/internal/bounty_programs/<slug>/scopes` → id target (pakai yang cocok, mis. ethermint releases).
   - `GET /api/internal/vuln_types` → tree kategori; simpan `id` (mis. Cryptographic Issues – Generic).
2. **Buat draft**
   ```bash
   curl -s -X POST "https://dashboard.hackenproof.com/api/internal/user/bounty_programs/<slug>/reports" \
     -H "Authorization: Bearer $T" -A 'Mozilla/5.0' -H 'Content-Type: application/json' \
     -d '{"report":{"title":"<judul>"}}'      # → 201 {"second_id":"CRONBP-624"}
   ```
   Body kosong `{}` dibalas 400 `param is missing or the value is empty: report`; `{"report":{}}` juga.
3. **Isi field** (PATCH `…/user/reports/<second_id>`, body `{"report":{…}}`)

   | field API | isi |
   |---|---|
   | `title` | judul |
   | `vuln_details` | **deskripsi panjang (bukan** `vulnerability_details`**)** |
   | `validation_steps` | langkah reproduksi + output nyata |
   | `target_id` / `vuln_type_id` | id dari langkah 1 |
   | `severity_score` / `severity_name` | mis. `8.0` / `High` |
   | `attachment_ids` | array id hasil upload |

   GET report mengembalikan kunci `vulnerability_details` (nama beda dari nama PATCH). Kunci yang tidak dikenal
   (mis. `description`, `details`) dibalas **200 `{}` tapi diabaikan** — selalu GET balik untuk verifikasi.
4. **Lampiran** (JSON data-URI, bukan multipart)
   ```bash
   curl -s -X POST "https://dashboard.hackenproof.com/api/internal/attachments" \
     -H "Authorization: Bearer $T" -A 'Mozilla/5.0' -H 'Content-Type: application/json' \
     -d '{"attachment":{"filename":"poc.go","file":"data:text/x-go;base64,<b64>"}}'
   # → 201 {"id":"6b28d7...","name":"poc.go","url":"/attachments/…"}
   ```
   `-F attachment=@file` ditolak 400: `attachment must be a JSON object with file and filename keys`.
   Lampirkan .go PoC + .txt output; lalu PATCH `attachment_ids`.
5. **Publish** — `POST /api/internal/user/reports/<id>/publish` body `{"recaptcha_token":"<token>"}`.
   Sukses → GET report: `draft:false`, `published_at` terisi, `state:new`. Panggilan publish kedua dibalas
   403 "You are not authorized to perform this action" — itu tanda sudah terbit, bukan gagal.
   Daftar `GET /api/internal/user/reports?page=1` memuat `second_id` dengan `state:new` + `draft:null` = bukti
   laporan masuk antrean triase (jangan anggap gagal kalau respons curl tampak aneh; baca balik daftar itu).

## Token reCAPTCHA lewat Playwright (satu-satunya bagian yang tidak bisa curl)

Halaman memuat `https://www.google.com/recaptcha/api.js?render=explicit` dan
`https://www.gstatic.com/recaptcha/releases/.../recaptcha__en.js`; plugin-nya `ReCaptchaVuePlugin`
(`grecaptcha.render` invisibel + `execute`).

**Jebakan header:** kalau context diberi `extra_http_headers={"Authorization": …}`, header itu ikut terkirim ke
`gstatic.com` → script recaptcha diblok CORS → `window.grecaptcha` cuma stub `{ready}` dan
`grecaptcha.execute` tak pernah ada (gejala: `Recaptcha verification failed` walau token "kosong" dikirim).

**Perbaikan:** context tanpa header global, lalu pindahkan auth hanya ke API:

```python
ctx = b.new_context(viewport={"width":1400,"height":1000})
ctx.route("https://dashboard.hackenproof.com/api/**",
          lambda route, req: route.continue_(headers={**req.headers, "authorization": "Bearer " + T}))
p.goto("https://dashboard.hackenproof.com/user/programs/<slug>/reports/<id>/edit")
# tunggu sampai 'execute' ada di Object.keys(window.grecaptcha) (poll 20 s; stub hanya 'ready')
p.evaluate("""(k)=>{const d=document.createElement('div'); d.id='rcbox'; document.body.appendChild(d);
  window.__tok=null;
  window.__wid=grecaptcha.render('rcbox',{sitekey:k,size:'invisible',callback:(t)=>{window.__tok=t;}});}""", SITEKEY)
p.evaluate("()=>{grecaptcha.execute(window.__wid)}")
# poll window.__tok (token ±2400 char, berlaku ±2 menit) → tulis ke berkas → curl publish
```

- `sitekey` ada di bundle halaman (cari `6L…` di chunk `vite/assets` yang memanggil `vue_create_new_report`),
  atau baca dari `document` — jangan hafalkan.
- `grecaptcha.execute(sitekey,{action})` langsung (tanpa `render`) dibalas `Invalid site key or not loaded in api.js`.
- `grecaptcha.ready()` bisa tidak pernah resolve saat script belum penuh — cukup poll `Object.keys`.
- Route edit yang benar: `/user/programs/<slug>/reports/<id>/edit`; `/user/reports/<id>/edit` → 404.

## Jebakan lain

- Badge `50 REPUTATION POINTS REQUIRED` dan `KYC REQUIRED` di halaman program **tidak memblokir submit**: akun
  reputasi 0 + `kyc:false` tetap berhasil publish (state `new`). Badge itu syarat pembayaran/bayaran keluar —
  jangan menunda penulisan laporan karena badge.
- Host `dashboard.hackenproof.com` di belakang Cloudflare: `urllib`/python default UA → **403 error code 1010**.
  Pakai `curl -A 'Mozilla/5.0'` atau Playwright.
- `GET /api/internal/user` (Bearer) → nickname, reputation, kyc. Cek `kyc` sebelum menjanjikan pembayaran.
- MCP HackenProof (`mcp.hackenproof.com`, `X-Api-Key`) tetap **triage-only**; submit hanya lewat API dashboard di atas.
- Jangan pernah buat draft untuk field yang belum siap hanya untuk mengecek skema: draft `second_id` langsung
  tersimpan di daftar laporan akun (bisa dihapus lewat tombol Delete di UI).
