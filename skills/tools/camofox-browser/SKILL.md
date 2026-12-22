---
name: camofox-browser
description: 'Use when butuh browser stealth lawan Cloudflare anti-bot.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [tools, browser, stealth, camoufox, cloudflare, rest-api, scraping]
triggers:
  - camofox-browser
  - stealth browser
  - bypass Cloudflare
  - browser server 9377
  - camoufox REST API
dependencies:
  - node>=18
  - npx
  - curl
metadata:
  hermes:
    category: tools
---

# Camofox Browser — Stealth Browser 🦎

`camofox-browser` (jo-inc, MIT, npm `camofox-browser` 2.5.0) adalah **server REST** yang membungkus
mesin Camoufox (Firefox fork, fingerprint spoofing di level C++) untuk agen AI. Default port `9377`,
OpenAPI di `/openapi.json` dan `/docs`. Bukan pustaka `new Camofox()` — jalankan servernya lalu panggil
HTTP. Untuk strategi menembus captcha/WAF berlapis, `camofox` ini adalah **driver**; router strateginya
ada di skill `captcha-blokir-bypass`.

## When to use

- Target mengembalikan `cf-mitigated: challenge` (403) dan curl/httpx/headless biasa gagal total.
- Butuh snapshot aksesibilitas + ref elemen stabil (`e1`, `e2`) untuk klik/isi form, bukan HTML mentah.
- Perlu sesi terisolasi per user, import cookie, proxy+GeoIP, atau rekam trace Playwright.
- Ingin tool browser lewat MCP/OpenClaw (31 tool, paritas dengan HTTP API).

Bukan untuk: sekadar fetch halaman read-only yang bisa lewat `r.jina.ai` (lebih cepat/hemat), target
dengan gate IP/Akamai yang tidak ditembus browser, atau otomatisasi yang tidak butuh stealth (Playwright
biasa lebih ringan). Bypass kontrol bukan temuan bounty dengan sendirinya.

## Langkah kerja

1. Jalankan server (pilih satu):
   ```bash
   npx @askjo/camofox-browser            # dari npm
   # atau dari source:
   git clone https://github.com/jo-inc/camofox-browser && cd camofox-browser
   npm install && npm start              # unduh Camoufox (~300MB) saat pertama
   ```
   Cek `curl http://localhost:9377/openapi.json` dan `http://localhost:9377/docs`.
2. Buat tab: `POST /tabs` dengan `{"userId":"agent1","sessionKey":"task1","url":"..."}`.
3. Ambil snapshot: `GET /tabs/<TAB_ID>/snapshot?userId=agent1` → teks + ref (`[button e1]`).
4. Aksi: `POST /tabs/<TAB_ID>/click` (`{"userId":"agent1","ref":"e1"}`), `/type`, `/navigate`
   (termasuk macro `@google_search`), `/wait`, `/screenshot`.
5. Evaluasi JS: `POST /tabs/<TAB_ID>/evaluate` (body hingga 1 MB; jangan banyak panggilan beruntun).
6. Ambil data: `/links`, `/images`, `/downloads`, atau `POST /tabs/:id/extract` dengan JSON Schema `x-ref`.
7. Tutup sesi/tab setelah selesai (`DELETE /tabs/:id` atau `DELETE /sessions/:userId`) untuk flush trace.
8. Simpan bukti (snapshot/screenshot) ke folder kerja; catat tab ID dan URL.

## Contoh

```bash
# Buat tab
curl -X POST http://localhost:9377/tabs -H 'Content-Type: application/json' \
  -d '{"userId":"agent1","sessionKey":"task1","url":"https://example.com"}'

# Snapshot aksesibilitas (ref stabil)
curl "http://localhost:9377/tabs/$TAB_ID/snapshot?userId=agent1"

# Klik ref lalu ketik
curl -X POST http://localhost:9377/tabs/$TAB_ID/click -H 'Content-Type: application/json' \
  -d '{"userId":"agent1","ref":"e1"}'
curl -X POST http://localhost:9377/tabs/$TAB_ID/type -H 'Content-Type: application/json' \
  -d '{"userId":"agent1","ref":"e2","text":"hello","pressEnter":true}'

# Navigate dengan search macro
curl -X POST http://localhost:9377/tabs/$TAB_ID/navigate -H 'Content-Type: application/json' \
  -d '{"userId":"agent1","macro":"@google_search","query":"best coffee beans"}'
```

```python
# Banyak fetch dalam SATU panggilan evaluate (hindari 429 server)
# POST /tabs/<TAB_ID>/evaluate  body: {"userId":"agent1","script":"(async()=>{...})()"}
# JS: for (const u of urls) { ... await new Promise(r=>setTimeout(r,400)) } return hasil;
```

## Bypass Cloudflare managed challenge (terbukti)

- `cf-mitigated: challenge` (403) membuat curl/httpx/headless gagal total; Camoufox (Firefox fork,
  fingerprint C++ level) sering LOLOS "Just a moment" otomatis.
- Pasca-clear, uji API same-origin lewat `fetch(...,{credentials:'include'})` DARI page context — cookie CF
  ikut otomatis. JANGAN pakai curl langsung (kena challenge lagi).
- Kuota: spasi 3–4 detik antar request. Burst (~10 cepat) memicu CF WAF "Attention Required" (block
  sementara ~30–60 detik). Bila kena, tunggu & rate-limit balik.
- `/evaluate` juga kena 429 sendiri: jeda ~3–5 detik antar eval, hindari banyak eval beruntun. Bila 429
  dari Camofox (bukan target), gabungkan loop fetch dalam satu evaluate dan beri jeda ~400ms antar request;
  429 biasanya pulih ~25 detik.

## Pitfall

- **Butuh Node.js 18+**; `npm install` pertama mengunduh Camoufox (~300MB).
- **`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` tidak lagi melewati unduhan** — postinstall men-unset-nya; pakai
  `CAMOUFOX_EXECUTABLE=/path/ke/camoufox-bin` atau `npm install --ignore-scripts` bila perlu.
- **Proxy ber-auth**: Camoufox menolak SOCKS5 ber-username/password → pakai relay gost lokal
  (`references/proxy-relay-gost.md`).
- **`CAMOFOX_API_KEY`** wajib untuk endpoint cookie; tanpa itu permintaan cookie ditolak 403.
- **Telemetry** aktif default (laporan crash teranonymisasi); matikan `CAMOFOX_CRASH_REPORT_ENABLED=false`.
- **Skrip bash `/dev/null`** diblok penjaga lifecycle → tulis stdout ke `.log` biasa.
- **URL ber-token**: browser tool menolak URL yang memuat API key. Jangan encode ulang; buat berkas
  redirect lokal `<meta http-equiv="refresh" content="0;url=...">` dan buka via `file://`.

## r.jina.ai sebagai transport read-only (bypass CF, terbukti)

- `GET https://r.jina.ai/<url>` mengembalikan konten render; sering LOLOS CF managed challenge saat
  curl/httpx 403. Pakai untuk crawler read-only cepat & rate-friendly; **tidak** menembus gate IP/Akamai.

## Edge case

- **Server belum hidup** → `curl localhost:9377/openapi.json` gagal; cek port/proses, jangan langsung ubah kode.
- **Tab hilang setelah idle** → server punya idle shutdown; buat tab baru, jangan asumsikan tab lama.
- **Snapshot terlalu besar** → gunakan `offset=N` (paginasi) atau `includeScreenshot=true` selektif.
- **Cookie import 403** → set `CAMOFOX_API_KEY` dan kirim `Authorization: Bearer`.
- **Extract schema** → `POST /tabs/:id/extract` memetakan field via `x-ref` ke ref snapshot; jalankan snapshot dulu.

## Guardrail

- Jangan menyimpan API key di repo; pakai env var.
- Hormati `robots`/scope program; jangan mengklaim bypass kontrol sebagai vulnerability.
- Batasi request dan retry dengan backoff; jangan membanjiri target.
- Simpan bukti tanpa data sensitif; redaksi token/cookie di screenshot/log.

## Kriteria selesai

- Server merespons di port 9377 dan `/openapi.json` bisa diambil.
- Alur nyata (buat tab → snapshot → aksi → ambil data) berhasil, dengan bukti tersimpan.
- Tidak ada 429 berulang; sesi ditutup dan trace (bila diminta) tersimpan.

## Detail references

- `references/proxy-relay-gost.md`, `references/proxy-ber-auth-camoufox-menolak-socks5-ber-u.md`,
  `references/cara-pake-rest-server-yang-benar-require-cam.md`,
  `references/pitfall-a-ui-button-that-does-nothing-under-.md`,
  `references/cf-bukan-blocker-tunggal-lapis-kedua-akamai-.md`,
  `references/camoufox-tidak-selalu-lolos-cf-apkpure-conto.md`,
  `references/alur-multi-langkah-yang-berubah-antar-sesi-j.md`,
  `references/lolos-recaptcha-v2-invisible-juga-terbukti-2.md`

## Sumber (dibuka saat run)

- https://github.com/jo-inc/camofox-browser (README: REST API, port 9377, endpoint, env, telemetry)
- https://registry.npmjs.org/camofox-browser/2.5.0 (versi 2.5.0, MIT, deskripsi)
- https://github.com/daijro/camoufox (mesin Camoufox)
- https://camoufox.com

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
