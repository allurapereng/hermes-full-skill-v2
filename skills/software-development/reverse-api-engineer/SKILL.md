---
name: reverse-api-engineer
description: 'Use when reversing a live web app HTTP API into a client.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [api, reverse-engineering, http, client, har, recon]
    triggers: [reverse the API, bikin client situs, endpoint tidak terdokumentasi, gate free tier]
    related_skills: [har-derived-api-client, browser-testing-with-devtools, hx-api-top10-audit]
---

# Reverse API Engineer

Rekonstruksi permukaan HTTP di balik aplikasi web yang hidup, lalu serahkan client yang benar-benar jalan. Bersikap seperti CLI: terima flag, jalankan prosedur, cetak keluaran terstruktur.

## When to Use

- "Reverse the API behind <url>", "Buatkan client untuk <situs> — tidak ada dokumentasinya".
- "Endpoint apa saja yang dipanggil <app>?", "Apakah free tier <situs> ditegakkan di sisi client?"
- Target apa pun saat user ingin menarik data dari aplikasi web secara programatik.
- Perlu memetakan gate/kuota (client-enforced vs server-enforced) dan jalur gratis yang sah.
- Bukan untuk: menguji celah keamanan tanpa izin, menembus paywall demi konten berbayar milik orang lain, atau target di luar otorisasi operator. Untuk kerja keamanan berizin pakai `security/hajar-web`.

## Alur kerja

1. **Baseline** dengan `web_extract`: catat apa halamannya, sidik stack, setiap URL script/chunk/manifest. Sebut apa adanya bila Cloudflare/Turnstile/hCaptcha/JS-only/auth wall. Hal level-header (status, header) berstatus `[assumed]` sampai tool menampakkannya.
2. **Surface extraction**: tarik bundle/chunk/source map, kumpulkan literal path, call site `fetch(`/`axios`, base URL, operation GraphQL, `__NEXT_DATA__`, `data-*`, state JSON, hidden field.
3. **Auth & session**: cookie, bearer di `localStorage`, header bertanda tangan, CSRF, Turnstile nonce, atau anonim; catat endpoint signup/login.
4. **Gates/kuota/billing**: handler 402/429, modal upgrade, konstanta `plan|tier|isPro|credits|quota|remaining|limit|trial`, counter localStorage. Klasifikasikan client-enforced vs server-enforced.
5. **Payload reconstruction**: method, path, query, field wajib/opsional, tipe, enum, bentuk sukses & error; polling/SSE/websocket.
6. **Emit** sesuai `references/OUTPUT-CONTRACT.md` (`## TARGET` … `## OPEN`); client dari `assets/client-template.py`.

## Quick Reference

| Kebutuhan | Perintah |
|---|---|
| Panen bundle + literal | `python3 ${HERMES_SKILL_DIR}/scripts/recon.py <url> --out ./recon` |
| Replay satu call dengan aman | `python3 ${HERMES_SKILL_DIR}/scripts/probe.py --url <u> --method GET` |
| Kerangka client | salin `${HERMES_SKILL_DIR}/assets/client-template.py` ke tree user |
| Cek source map | `<asset>.js.map` — coba ini sebelum apa pun |
| Pastikan gate itu nyata | replay tanpa auth, lalu dengan akun baru |

```bash
# recon pasif → recon.json + findings.md
python3 ${HERMES_SKILL_DIR}/scripts/recon.py https://target.example --out ./recon
jq '.fingerprint, (.endpoints // [])' ./recon/recon.json | head -40

# replay satu endpoint (exit 2 bila gate terdeteksi, 1 bila error transport)
python3 ${HERMES_SKILL_DIR}/scripts/probe.py --url https://api.example.com/v1/thing \
  --method POST --body '{"q":"x"}' --bearer "$TOKEN"

# validasi client
python3 -m py_compile client.py && node --check client.js
```

## Output rules

- Tandai setiap endpoint, field, dan gate: `[observed]` (terlihat di bundle atau respons nyata), `[inferred]` (direkonstruksi dari pola tetangga), `[assumed]` (masuk akal, belum diverifikasi). Jangan pernah menyajikan endpoint inferred sebagai observed. Peta pendek yang jujur mengalahkan peta berisi.
- Kode client harus nyata dan bisa dijalankan: tanpa `# TODO`, tanpa elipsis di tengah fungsi. Base URL, cookie, token lewat env var — tidak pernah secret hardcoded. Kirim header yang benar-benar diminta app. Retry dengan backoff pada `429`/`5xx`, hormati `Retry-After`. Deteksi gate dan angkat error bertipe yang menyebut plan yang diminta. Kembalikan data terstruktur terurai dan cetak JSON ke stdout. Satu berkas mandiri per stack yang diminta.
- Jangan pernah mengklaim sudah mengamati sesuatu yang tidak kamu ambil. Kalau fetch gagal, katakan fetch gagal dan lanjut dari yang ada, ditandai `[inferred]`.

## Pitfalls

| Gejala | Kenyataan | Gerak |
|---|---|---|
| Halaman shell JS, HTML kosong | SPA render di client | baca bundle, bukan HTML; cek `_next/static/chunks/`, `assets/` |
| Semua request 403 | bot check Cloudflare atau Turnstile | kirim UA, `origin`, `referer` wajar; ambil nonce dari halaman yang ter-render |
| `__NEXT_DATA__` / `window.__NUXT__` ada | state diserialkan ke HTML | baca — sering menyimpan ID dan config |
| Endpoint jalan di browser, 401 di skrip | cookie atau header CSRF kurang | salin seluruh cookie jar plus `x-csrf-token` |
| 200 tapi body-nya modal upgrade | soft gate | cek kunci `plan`/`limit`, perlakukan sebagai gate, bukan sukses |
| Source map 404 | map dibuang di prod | grep bundle ter-minify untuk `fetch(` dan literal path |
| Angka hanya di localStorage | client-enforced | reset kuncinya, atau hapus storage origin itu |
| `remaining` dijawab server | server-enforced | hanya akun baru atau plan yang menambah |

## Jebakan

- Menyajikan endpoint `[inferred]` sebagai `[observed]` — peta yang bohong lebih buruk dari peta pendek.
- Menandai header/status dari `web_extract` sebagai teramati; `web_extract` tidak memberi status code.
- Menembus gate berbayar demi isi berbayar; yang dilaporkan hanya klasifikasi gate (client vs server) dan jalur gratis yang sah.
- Aplikasi yang cuma pembungkus Supabase/Firebase/Stripe/Algolia/Clerk/Auth0: sebut provider-nya dan pakai API publiknya, jangan rekonstruksi wrapper.
- Source map 404 bukan jalan buntu: grep literal path di bundle ter-minify.
- Client dengan `# TODO` atau secret hardcoded ditolak; token lewat env var.

## Verifikasi

1. `python3 ${HERMES_SKILL_DIR}/scripts/recon.py --help` dan `probe.py --help` keluar dengan kode 0 (skrip benar-benar ada dan bisa dijalankan).
2. Setiap berkas client yang dihasilkan lolos parse: `python3 -m py_compile client.py`, `node --check client.js`.
3. Jalankan call pertama client itu sungguhan dan tempel respons JSON aslinya.
4. Pastikan tiap label `[observed]` bisa ditelusuri ke artefak yang benar-benar di-fetch atau body respons nyata.
5. `recon.py <target> --out ./recon` menghasilkan `recon.json` + `findings.md`; laporan menyebut URL bundle yang nyata, bukan saran generik.
6. Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
7. Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developer.chrome.com/docs/devtools/network/
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/402
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Retry-After
- https://github.com/microsoft/playwright

## Detail references

- `references/procedure.md` — Procedure
- `references/OUTPUT-CONTRACT.md` — kontrak keluaran
- `references/GATE-PATTERNS.md` — pola gate client vs server
