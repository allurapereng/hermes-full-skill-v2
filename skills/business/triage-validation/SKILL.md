---
name: triage-validation
description: "Use when validating a bug bounty finding first."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [bug-bounty, triage, validation, chain, severity, gate]
triggers:
  - "validasi temuan sebelum menulis laporan"
  - "kandidat dari scanner: temuan, hardening note, atau sampah"
  - "temuan standalone perlu rantai (chain) agar berdampak"
  - "7-question gate / pre-submission gate"
dependencies: [bukti reproduksi, akses target, scope/policy program, referensi bugbounty.info]
metadata:
  hermes:
    category: business
---

# TRIAGE & VALIDATION

Gerbang sebelum sebuah kandidat jadi laporan. Jalan **lebih dulu** dari `report-writing`.

## When to use

- Sebelum menulis laporan/draf/PDF/email untuk temuan kandidat — gate ini jalan LEBIH DULU dari `report-writing`.
- Saat hasil alat/pemindai baru saja menghasilkan kandidat dan kamu harus memutuskan: temuan, hardening note, atau sampah.
- Saat sebuah lead terlihat kuat di satu lapisan kode dan kamu perlu memastikan lapisan di atasnya tidak menjaganya.
- Saat temuan mau dikirim ulang setelah ditolak / diminta klarifikasi.

**Bukan untuk:** menulis laporan final (`report-writing`); recon/pencarian target (skill recon);
deciding payout-based program selection (program selection).

## CONDITIONALLY VALID — CHAIN REQUIRED

Build the chain first, prove it works end to end, THEN report.

| Standalone Finding | Chain Required | Valid Result |
|---|---|---|
| Open redirect | + OAuth redirect_uri → auth code theft | ATO (Critical) |
| Clickjacking | + sensitive action + working PoC | Medium |
| CORS wildcard | + credentialed request exfils user PII | High |
| CSRF | + sensitive action (transfer funds, change email, delete account) | High |
| Rate limit bypass | + OTP/reset token brute force succeeds | Medium/High |
| SSRF DNS-only | + internal service access + data returned | Medium |
| Host header injection | + password reset email uses injected host | High |
| Prompt injection | + reads other user's data (IDOR) | High |
| S3 bucket listing | + JS bundles contain API keys or OAuth secrets | Medium/High |
| Self-XSS | + CSRF to trigger it on victim without their knowledge | Medium |
| Subdomain takeover | + OAuth redirect_uri registered at that subdomain | Critical |
| GraphQL introspection | + auth bypass mutation or IDOR on node() | High |

## ANTI-PATTERNS THAT LOSE MONEY

```
Writing a report before confirming the bug exists (most common)
Submitting theoretical impact without proof
"The API returns more fields than necessary" (sensitivity matters — is it actually sensitive?)
Chaining A+B into one report when they're separate bugs (two separate payouts)
Reporting B saying "similar to A in my other report" — fresh Gate 0 for every bug
Overclaiming severity — triagers trust you less next time
Under-describing impact — triager doesn't understand why it matters
```

## Langkah kerja

1. **Gate 0 — ulangi dari nol.** Reproduksi bug di sesi/akun baru, tanpa asumsi dari catatan
   sebelumnya. Catat request/response persis (curl + ID). Gagal ulang = bukan temuan.
2. **Scope & policy.** Cocokkan aset dengan scope program (in-scope, out-of-scope, DS, rate limit).
   Temuan di aset out-of-scope = berhenti. 10 menit cek policy **sebelum** menulis.
3. **Jawab 7 pertanyaan** (`references/the-7-question-gate.md`): apa bug-nya, apakah bisa
   direproduksi, dampak nyata ke data/uang/akun, apakah sudah ada kontrol yang menahan, apa
   rantai yang diperlukan, siapa yang terdampak, apa buktinya. Jawaban "mungkin" = belum lolos.
4. **Pilih bentuk**: standalone valid → lanjut; butuh rantai → buktikan rantai end-to-end;
   hanya hardening/informational → catat, jangan buat laporan bug.
5. **Uji dampak nyata.** Tunjukkan data yang benar-benar bocor/berubah, bukan "berpotensi".
   Untuk IDOR: dua akun, record milik akun lain, request dari akun pertama.
6. **Cek duplikat & prior art.** Cari laporan serupa di publik (writeup, changelog, CVE) dan
   history program; kalau duplikat, cari varian yang belum ditutup.
7. **Severity jujur.** CVSS/tabel program (`references/cvss-3-1-quick-reference.md`); turunkan
   bila butuh interaksi berat atau dampak terbatas. Jangan lebihkan.
8. **Putuskan**: kirim / parkir sebagai catatan / buang. Tulis alasannya 1 baris.

Alur bugbounty.info yang sejalan: Scope Analysis → Recon → Asset Triage → Targeted Testing →
(temuan) Chainable? → Chain Development atau Report → Submit. Asset triage dan chain check
adalah dua tempat kandidat biasanya mati.

## Companion Reference — `bugbounty-playbook` (additive, never overrides)

Impact-framing cross-check material (mirror of bugbounty.info) is not installed in this library. **The 7-Question Gate and the always-rejected list in THIS file always win** — sharpen the impact claim with the program's own impact list, never soften a gate.

## Edge case

- **Bug hanya muncul sekali (flaky)** → rekam beberapa percobaan; kalau tidak bisa diulang,
  jangan kirim sebagai confirmed.
- **Dampak butuh korban menekan link** → hitung interaksi; jangan setara dengan ATO.
- **Chaining dua bug terpisah** → dua laporan bila masing-masing berdiri sendiri; satu laporan
  hanya bila tanpa pasangannya bug tak berdampak.
- **Program bilang "informational only"** → berhenti, jangan debat severity.
- **Sudah ditolak sebelumnya** → baca alasan penolakan, perbaiki bukti, jangan kirim ulang sama.
- **Temuan hasil scanner** → verifikasi manual; scanner artefak (soft-404, SPA shell) ada di
  `references/scanner-artefacts-and-documented-errors.md`.
- **Retraksi** → bila ternyata salah, retract dengan sopan sebelum ditanya triager
  (`references/retraction-discipline.md`).

## Guardrail

- Jangan menulis laporan/draf sebelum langkah 1-4 lolos.
- Jangan melebihkan severity atau menyembunyikan syarat (auth, interaksi, race).
- Jangan menguji di luar scope atau melampaui rate limit program.
- Jangan menggabungkan dua bug terpisah demi satu payout.

## Kriteria selesai

- [ ] Bug direproduksi ulang di sesi bersih dengan bukti request/response.
- [ ] Scope/policy dicek; aset in-scope.
- [ ] 7 pertanyaan terjawab dengan bukti, atau kandidat diparkir/dibuang dengan alasan.
- [ ] Rantai (bila perlu) dibuktikan end-to-end.
- [ ] Severity + dampak dirumuskan jujur dan duplikat sudah dicek.

## Verifikasi

- Jalankan ulang langkah reproduksi 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.

## Detail references
- `references/scanner-artefacts-and-documented-errors.md` — scanner artefacts, documented errors, soft-404/SPA shells, public-by-design files, the probe's own anti-FP gate
- `references/the-7-question-gate.md` — THE 7-QUESTION GATE
- `references/gate-4-program-policy-compliance-10-minutes-.md` — GATE 4: PROGRAM-POLICY COMPLIANCE (10 minutes — run BEFORE you draft)
- `references/operator-notes-claude-bughunter.md` — Operator Notes (Claude-BugHunter)
- `references/cvss-3-1-quick-reference.md` — CVSS 3.1 QUICK REFERENCE
- `references/the-layer-ordering-trap-read-before-claiming.md` — THE LAYER-ORDERING TRAP — read before claiming any auth bypass
- `references/retraction-discipline.md` — RETRACTION DISCIPLINE
- `references/pre-severity-gate.md` — PRE-SEVERITY GATE
- `references/when-to-use.md` — When to Use
- `references/5-pre-submission-gates.md` — 5 PRE-SUBMISSION GATES
- `references/program-policy-compliance-gate.md` — berkas pendukung skill ini
- `references/kill-fast-rules.md` — KILL FAST RULES
- `references/portfolio-re-audit-when-the-operator-says-au.md` — PORTFOLIO RE-AUDIT — when the operator says "audit ulang semua temuan"
- `references/respons-triase-membaca-balasan-platform-dupl.md` — RESPONS TRIASE — membaca balasan platform (duplikat / informative / N-A)
- `references/related-skills-chains.md`
- `references/never-submit-list.md`
- `references/surfacing-rule-only-a-proven-way-in-is-shown.md`

## Sumber

- https://bugbounty.info/
- https://bugbounty.info/Methodology/
