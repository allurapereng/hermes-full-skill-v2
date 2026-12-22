---
name: client-reverse
description: "Use when replay fails due to request signing or bot token."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [reverse-engineering, request-signing, anti-bot, bug-bounty, javascript]
triggers:
  - "request yang sama gagal di-replay dengan 401 invalid signature atau 403 bot detected"
  - "ada parameter sign, sig, nonce, _token, atau encrypted body di klien"
  - "butuh memulihkan signer JavaScript atau interceptor Android untuk menguji API"
  - "anti-bot token (Akamai/DataDome/PerimeterX) memblokir replay"
dependencies: [node, python3, burpsuite, frida]
metadata:
  hermes:
    category: claude-code-imports
    tags: [reverse-engineering, request-signing, anti-bot, javascript]
    related_skills: [mobile-pentest, web2-vuln-classes, js-reverse]
---

# CLIENT-SIDE REQUEST-SIGNING / ANTI-BOT TOKEN REVERSAL

Anda menemukan request yang tidak bisa di-replay: Repeater mengembalikan `401 invalid signature`
atau `403 bot detected`, padahal klien melakukannya baik-baik. Skill ini memulihkan **secukupnya**
signer untuk mereproduksi request di luar klien. Signature bukan temuan; ia kunci pintu menuju API
yang biasanya belum teruji.

## When to use

- Request yang sah gagal saat di-replay karena signature, timestamp, nonce, atau token anti-bot.
- Ada field `sign`, `sig`, `X-Signature`, `_token`, `X-Acf-Sensor-Data`, atau body terenkripsi.
- Perlu memulihkan logika signer dari bundle JS atau interceptor Android/iOS.
- Ingin menguji API di balik signature (IDOR/BOLA/business logic) setelah replay berhasil.
- **Bukan untuk:** melaporkan "algoritma signing berhasil dibalik" sebagai temuan (N/A); melewati
  kontrol pembayaran/anti-fraud untuk penipuan; target tanpa izin.

## Langkah kerja

1. **Tangkap request asli** dari browser/aplikasi (Burp, mitmproxy, atau DevTools Copy as cURL).
2. **Temukan titik signature** dengan breakpoint XHR/fetch atau hook `fetch`/`XMLHttpRequest`; cari
   pemanggilan `sign(`, `nonce`, header kustom di bundle.
3. **Pulihkan minimal**: de-shell/trace sampai nilai signature bisa dihitung dari input yang Anda
   kendalikan; jangan membongkar seluruh aplikasi bila satu fungsi cukup.
4. **Isolasi input**: tentukan apakah signature menutupi method, path, body, timestamp, nonce, atau
   hanya token sesi. Ini menentukan apakah replay bisa dilakukan.
5. **Uji runtime**: jalankan signer di Node/Python atau hook Frida; bandingkan dengan request asli.
6. **Replay + fuzz**: kirim request bertanda tangan ke endpoint dan cari IDOR/BOLA/auth bypass; bukti
   dampaknya, bukan signature-nya.
7. Untuk mobile, ikuti aturan packet-first: traffic dulu, `jadx`/`frida` hanya bila perlu.

## Contoh

```javascript
// DevTools: log argumen fungsi signing tanpa mengubah perilaku
const orig = window.fetch;
window.fetch = async (...args) => {
  console.log('[fetch]', args[0], args[1]?.headers);
  return orig(...args);
};

// cari nama fungsi signer di bundle
// Ctrl+Shift+F: "sign" atau "X-Signature"
```

```bash
# Android: hook OkHttp lewat Frida (lihat referensi Doyensec)
frida -U -f com.target.app -l hook-okhttp.js --no-pause

# replay dengan header hasil hitung sendiri
curl -s https://target.example/api/me -H "X-Signature: $SIG" -H "X-Timestamp: $TS"
```

## Edge case

- **Timestamp/nonce**: signature valid tetapi kedaluwarsa; hitung ulang per request dan jangan
  mengandalkan replay lama.
- **Pinning/TLS fingerprint**: JA3/JA4 klien bisa membedakan Python/curl dari browser; samakan
  stack TLS atau gunakan klien nyata bila endpoint memeriksanya.
- **Signer native `.so`**: hook Java tidak cukup; perlu analisis native atau patch runtime.
- **Anti-bot token**: token sering berumur pendek dan terikat sesi/IP; mint ulang lewat browser nyata.
- **Obfuscation**: pakai pretty-print dan pencarian string/konstanta; jangan menebak algoritma.
- **Signature tidak menutupi endpoint/body**: justru ini temuan request forgery; uji dan laporkan.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan mengekstrak atau mempublikasikan secret, token, atau data pengguna nyata.
- Jangan melaporkan pembalikan signature sebagai temuan tanpa dampak; laporkan bug yang dicapai.
- Jangan menyerang layanan anti-bot pihak ketiga; fokus pada API target yang berizin.
- Simpan bukti request/response dan redaksi kredensial.

## Kriteria selesai

- [ ] Request asli dan titik signature terdokumentasi.
- [ ] Signer berhasil direproduksi di luar klien (atau batas teknisnya dijelaskan).
- [ ] Replay request bertanda tangan berhasil dan stabil.
- [ ] Minimal satu uji dampak (IDOR/authz/logic) dilakukan pada API di baliknya.
- [ ] Temuan memuat bukti dampak, bukan hanya algoritma signing.

## WHAT'S SUBMITTABLE vs N/A

| Finding | Verdict |
|---|---|
| "I reversed your client signing algorithm" | **N/A** — not a vuln by itself |
| Signed request replays unchanged forever (no timestamp/nonce freshness) | **Low/Medium** — replay-attack window; report it |
| Sign omits endpoint/payload → forge requests without the secret (CoinMate pattern) | **Medium/High** — request forgery |
| Secret key hardcoded in JS bundle / APK → forge any request | **Medium** alone; **High/Critical** chained to the API you unlock |
| Reached a protected API via reversed sign → **IDOR / BOLA / mass assignment** found there | **High/Critical** — the real prize; report the downstream bug |
| One user's anti-bot token validates another user's request | **Medium** — broken token binding |

> The deliverable is almost never the signing weakness. It is the **access-control or business-logic bug on the endpoint the signature was guarding.** Reach it, then run the IDOR / Broken Auth / Mass Assignment / Business Logic playbooks from `web2-vuln-classes`.

---

## TOOL MAP (standard tools — no special MCP needed)

| Need | Tool |
|---|---|
| capture the real request | Burp Suite proxy, or mitmproxy, or DevTools Network → Copy as cURL |
| break on the signed request | Chrome DevTools → Sources → XHR/fetch Breakpoints |
| read minified code | DevTools `{}` pretty-print + `Ctrl+Shift+F` global search |
| hook fetch/XHR / log sign() | DevTools console snippet (`Object.defineProperty` / method override) |
| grep bundle for the secret | `wget -r -A '*.js'` + `grep`, or `/secrets-hunt --js-bundle` |
| find hidden endpoints in JS | LinkFinder / jsluice (see `web2-recon`) |
| replay + fuzz at scale | Python `requests` (Stage 5 template) |
| mint anti-bot tokens | Selenium / Playwright headless bridge |
| mobile app variant (signer in APK) | `apktool` + `jadx` (static), `objection` / `frida` CLI (runtime hook) — same locate→recover→runtime→replay spine, packet-first |

> **Mobile note:** for an authorized Android app, the packet-first rule still wins — drive the app, watch Burp/mitmproxy, and only `jadx`/`frida` the APK when the packet is encrypted or unreplayable. Decompiling first is the rookie move.

---

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/stage-2-recover-de-shell-only-what-blocks-yo.md` — STAGE 2 — RECOVER: de-shell only what blocks you
- `references/stage-1-locate-trace-backward-from-the-signa.md` — STAGE 1 — LOCATE: trace backward from the signature field
- `references/stage-3-isolate-the-inputs-the-part-that-dec.md` — STAGE 3 — ISOLATE THE INPUTS (the part that decides if replay is even possible)
- `references/real-paid-examples.md` — REAL PAID EXAMPLES
- `references/stage-spine-locate-recover-runtime-validatio.md` — STAGE SPINE: locate → recover → runtime → validation → replay
- `references/stage-5-replay-build-the-request-you-ll-actu.md` — STAGE 5 — REPLAY: build the request you'll actually fuzz

## Rujukan lanjutan

- `references/stage-4-runtime-validation-prove-your-sign-t.md`
- `references/the-core-principle-packet-first.md`
- `references/anti-bot-tokens-akamai-datadome-perimeterx-h.md`

## Sumber

- `https://developers.cloudflare.com/bots/additional-configurations/ja3-ja4-fingerprint/` — JA3/JA4
  mengidentifikasi klien TLS dari cara memulai koneksi; relevan saat klien non-browser ditolak
  (dibuka 2026-12-21).
- `https://blog.doyensec.com/2026/01/22/frida-instrumentation.html` — instrumentasi OkHttp saat
  runtime dengan Frida untuk mengintip request Android (dibuka 2026-12-21).
- `https://developers.cloudflare.com/bots/concepts/ja3-fingerprint` — konsep fingerprint JA3
  (dibuka 2026-12-21).
