---
name: web2-vuln-classes
description: "Use when memeriksa 26 kelas bug web2 berbasis root cause."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [bug-bounty, web2, vuln, checklist, root-cause]
triggers:
  - hunt web2 butuh daftar kelas bug lengkap
  - klasifikasi temuan ke root cause sebelum lapor
  - butuh tabel bypass/chaining untuk satu kelas
  - menentukan kelas mana yang butuh sesi login
dependencies: []
metadata:
  hermes:
    category: claude-code-imports
    tags: [bug-bounty, web2, vuln]
    related_skills: [web2-recon, triage-validation, report-writing, bug-bounty]
---

# WEB2 BUG CLASSES — 26 kelas

Referensi klasifikasi: **root cause → pola → tabel bypass → peluang chaining → contoh nyata**.
Dipakai setelah recon (endpoint + parameter sudah ada) dan sebelum menulis laporan.

## When to use

- Hunt web2 dimulai: butuh daftar kelas yang harus dicek beserta urutannya.
- Ada kandidat temuan dan harus menetapkan kelas/root cause-nya sebelum triage.
- Butuh tabel bypass atau jalur chaining untuk satu kelas (mis. XSS → ATO).
- Perlu tahu kelas mana yang mensyaratkan sesi login (`🔐`) agar tidak salah uji tanpa auth.
- **Bukan untuk:** recon/pengumpulan endpoint (pakai `web2-recon`); menulis laporan (pakai `report-writing`);
  penilaian layak-lapor (pakai `triage-validation`); audit kontrak Solidity (pakai `web3-audit`).

## Peta kelas

| # | Kelas | # | Kelas |
|---|---|---|---|
| 1 | IDOR / BOLA 🔐 | 14 | SSTI |
| 2 | Broken Auth / Access Control 🔐 | 15 | Subdomain takeover |
| 3 | XSS (reflected/stored/DOM) | 16 | Cloud / infra misconfig |
| 4 | SSRF | 17 | HTTP request smuggling |
| 5 | Business logic | 18 | Cache poisoning / deception |
| 6 | Race conditions | 19 | MFA / 2FA bypass 🔐 |
| 7 | SQL injection | 20 | SAML / SSO |
| 8 | OAuth / OIDC 🔐 | 21 | Error disclosure / debug |
| 9 | File upload | 22 | CSS injection |
| 10 | GraphQL | 23 | LFI → RCE |
| 11 | LLM / AI features 🔐 | 24 | Insecure deserialization |
| 12 | API security misconfig (JWT, CORS, mass assignment, prototype pollution) | 25 | Dependency confusion / supply chain |
| 13 | ATO taxonomy 🔐 | 26 | Padding oracle / crypto misuse |

🔐 = butuh minimal satu sesi login yang valid. IDOR/BOLA/priv-esc: muat **dua sesi** (low + high) lalu diff.

## Langkah kerja

1. **Pilih kelas sesuai bentuk input** yang terlihat di recon (parameter → 1,3,7,14; URL fetch → 4,23;
   state machine → 5,6; token → 8,12,19,20; upload → 9), jangan menguji semua buta.
2. **Muat berkas kelas** (`references/<n>-*.md` atau `bagian-02/03.md`) untuk root cause + tabel bypass.
3. **Siapkan sesi** bila kelas bertanda 🔐: `hunt.py --auth-file .private/T.json` atau `--cookie/--bearer`.
4. **Bandingkan dua peran** untuk kelas otorisasi: request sama, token berbeda; status/body harus berbeda.
5. **Catat kelas + root cause + bukti** (request/response, status, selisih) di satu baris per temuan.
6. **Chaining**: naikkan dampak (mis. SSRF → metadata → kredensial; XSS → CSRF token → ATO) sebelum menutup.
7. **Serahkan ke triage** — 7-Question Gate; tanpa bukti dampak, jangan lapor.

## Contoh

```bash
# cek API misconfig: CORS with credentials
curl -s -I -H "Origin: https://evil.com" https://target.example/api/user/me \
  | grep -i "access-control-allow"

# mass assignment: kirim field yang tidak ada di UI
curl -s -X PATCH https://target.example/api/me -H "Authorization: Bearer $T" \
  -H 'Content-Type: application/json' -d '{"name":"a","role":"admin"}'
```

## Edge case

- **Kelas butuh login, sesi belum ada** → uji tanpa sesi hanya menghasilkan 401/302; jangan catat "tidak rentan".
- **WAF memblokir payload** → pakai varian encoding dari tabel bypass, bukan menyimpulkan kelas tidak ada.
- **Dua sesi dengan peran sama** → uji otorisasi tidak valid; pakai akun low dan high yang benar.
- **Temuan hanya "informational"** (mis. introspection GraphQL) → catat sebagai permukaan serang, bukan laporan.
- **Duplikat kelas** (SSTI vs LFI→RCE) → pilih root cause terdekat; chaining dicatat terpisah.

## Guardrail

- Hanya uji target dalam lingkup program yang mengizinkan; jangan menyentuh data pengguna lain di luar PoC minimal.
- Jangan mempublikasikan data bocor; redigasi dalam bukti (lihat `evidence-hygiene`).
- Jangan melapor tanpa bukti dampak yang bisa direproduksi; "mungkin bisa" bukan temuan.
- Rate limit: berhenti bila target mulai 429/503 dan catat.

## Kriteria selesai

- Setiap kandidat temuan punya kelas + root cause + bukti request/response.
- Kelas bertanda 🔐 diuji dengan sesi yang benar (dua peran bila otorisasi).
- Chaining yang layak sudah dicoba dan hasilnya dicatat.
- Tidak ada klaim "tidak rentan" tanpa uji yang benar-benar dijalankan.

## Referensi kelas

- `references/1-idor-insecure-direct-object-reference.md` … `references/11-llm-ai-features.md` — kelas 1–11.
- `references/bagian-02.md` — kelas 12–13 memuat detail tabel bypass.
- `references/bagian-03.md` — kelas 14–26.
- `references/4-ssrf-server-side-request-forgery.md`, `8-oauth-oidc-bugs.md`, `9-file-upload.md`,
  `5-business-logic.md`.

## Sumber

- `https://www.stingrai.io/blog/owasp-web-security-testing-guide-penetration-testing-2026` — WSTG v4.2:
  12 kategori, 97 tes, penomoran `WSTG-v42-ATHZ-02` (dibuka 2026-12-21).
- `https://portswigger.net/web-security/all-topics` — daftar topik server-side, client-side, dan advanced
  termasuk MCP server vulnerabilities, web LLM attacks, GraphQL, request smuggling (dibuka 2026-12-21).
- `https://wstg.owasp.org/` — kerangka pengujian resmi OWASP (dibuka 2026-12-21).
