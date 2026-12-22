---
name: report-writing
description: 'Use when writing a bug bounty report triagers accept.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [bug-bounty, report, hackerone, bugcrowd, cvss]
triggers:
  - "writing a report for HackerOne, Intigriti or Bugcrowd"
  - "triager asks for clearer reproduction or impact"
  - "need severity justification with CVSS 3.1"
  - "drafting a report before submitting"
dependencies: [triage-validation, evidence-hygiene, redteam-report-template]
metadata:
  hermes:
    category: business
---

# REPORT WRITING

## When to use

- Writing a bug bounty report triagers accept.
- Ada bagian detail yang perlu dimuat dari references sebelum eksekusi.
- Triager meminta reproduksi yang lebih jelas atau justifikasi severity.
- Sebelum submit: judul, langkah, impact, bukti, dan skor harus konsisten.

Bukan untuk: laporan serah-terima red-team ke klien (`redteam-report-template`), PDF berisi
screenshot bukti (`bug-report-delivery`), atau laporan yang temuan belum lolos validasi
(`triage-validation` dulu).

## Standar laporan yang diterima triager

Dokumentasi HackerOne menuntut empat hal, berurutan: **judul jelas**, **langkah reproduksi
bernomor**, **expected vs actual**, dan **impact**; bukti pendukung (screenshot, rekaman,
potongan kode) memperkuat. Hindari laporan kabur, impact yang tidak dijelaskan, format buruk,
dan detail berlebihan.

- Judul lemah: "XSS in web app". Judul kuat: "Stored XSS in user profile field allows script
  execution on profile view".
- Langkah memuat URL, parameter, role, dan hasil yang terlihat; penguji lain harus bisa
  mengulang tanpa menebak.
- Impact = konsekuensi yang dibuktikan (data siapa, berapa banyak, apa yang bisa dilakukan),
  bukan "could potentially".

## HACKERONE REPORT TEMPLATE

```markdown
## Vulnerability Details

**Vulnerability Type:** IDOR / Broken Object Level Authorization
**CVSS 3.1 Score:** 6.5 (Medium) — AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N
**Affected Endpoint:** GET /api/users/{user_id}/orders

## Impact

An authenticated attacker can enumerate all user orders by iterating user_id values.
This exposes: full name, email, shipping address, purchase history, and payment
method (last 4). With ~100K users, this represents a mass PII breach affecting
all registered users. Exploitation requires only a free account and takes minutes
with a simple loop.

## Recommended Fix

Add server-side ownership verification:
```python
if order.user_id != current_user.id:
    raise Forbidden()
```

## Supporting Materials

[Screenshot showing attacker's session returning victim's order data]
[Video walkthrough if available]
```

---

## BUGCROWD REPORT TEMPLATE

```markdown
# [IDOR] User order history accessible without authorization via /api/users/{id}/orders

**VRT Category:** Broken Access Control > IDOR > P2

## Description

[Same impact-first paragraph as HackerOne summary]

## Steps to Reproduce

[Same structured steps — exact HTTP requests, exact responses]

## Proof of Concept

[Screenshot/video showing the actual impact]

## Expected vs Actual Behavior

**Expected:** 403 Forbidden when user_id does not match authenticated user
**Actual:** 200 OK with victim's full order data

## Severity Justification

P2 (High) — Direct read access to other users' PII. Affects all user accounts.
No user interaction required. Exploitable by any authenticated user.
Automated enumeration could exfil all [N] user records in minutes.

## Remediation

Add ownership verification: `if order.user_id != current_user.id: raise 403`
```

---

## INTIGRITI REPORT TEMPLATE

```markdown
# [Bug Class]: [Exact Impact] in [Endpoint/Feature]

## Description

[Impact-first paragraph. Start with what an attacker can do, not with how you found it.
Include: endpoint, method, parameter, data exposed, required privileges.]

## Impact

[Specific, quantified impact. What data, how many users, what can attacker do.]

CVSS 3.1 Score: X.X ([Severity]) — AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N

## Remediation

[1-3 sentence concrete fix. Include code if helpful.]

## Summary

[One paragraph with: root cause, affected function, economic impact, attack cost.
Include numbers where possible: "attacker can drain $X in Y transactions."]

## Vulnerability Details

**Contract:** `VulnerableContract.sol`
**Function:** `claimRedemption()`
**Bug Class:** Accounting State Desynchronization
**Severity:** Critical

### Root Cause

[Exact code snippet showing the vulnerable code with comments]

## Proof of Concept

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;
// Foundry PoC — run: forge test --match-test test_exploit -vvvv

contract ExploitTest is Test {
    // ... full working exploit
}
```

## Impact

[Quantified: "Attacker can drain X% of TVL = $Y at current rates.
Requires $Z gas. Attack is repeatable."]

## Recommended Fix

[Specific code change with before/after]
```

---

## SEVERITY SELF-ASSESSMENT

Each YES raises severity:

```
1. Exposes PII / health / financial data of other users?        → +1 severity
2. Allows account takeover or privilege escalation?             → +2 severity
3. Requires ZERO user interaction from victim?                  → +1 severity
4. Affects ALL users (not specific condition)?                  → +1 severity
5. Remotely exploitable with no internal network access?        → baseline for High+
```

Kalibrasi akhir memakai **CVSS 3.1** (FIRST) untuk vektor dan skor dasar; **Bugcrowd VRT**
memetakan kategori ke prioritas P1–P5. Jangan menaikkan P-level tanpa bukti dampak yang
menopangnya — triager akan menurunkannya.

## Companion Reference — `bugbounty-playbook` (additive, never overrides)

Extra report-shaping material (mirror of bugbounty.info, 186 pages) is not installed in this
library. This file's rules (impact-first, no "could potentially", CVSS that matches demonstrated
impact) are the whole guide here.

## Langkah kerja

1. Pilih template sesuai platform; isi judul dengan pola `[bug class] impact in [feature]`.
2. Tulis langkah reproduksi bernomor dengan request/response persis.
3. Tambahkan expected vs actual dan bukti pendukung yang sudah di-redact.
4. Hitung CVSS 3.1 atau petakan VRT; tulis justifikasi severity satu paragraf.
5. Jalankan checklist pra-submit (`references/the-60-second-pre-submit-checklist.md`).
6. Submit; simpan salinan dan ID laporan.

## Jebakan / pitfalls

- **Judul generik** ("XSS in web app") memaksa triager menebak; selalu sebut fitur dan dampak.
- **Langkah tanpa role/akun** membuat reproduksi gagal dan laporan ditolak.
- **Impact berspekulasi** ("could potentially") melemahkan severity.
- **CVSS tidak cocok dengan dampak yang dibuktikan** → downgrade; hitung ulang.
- **Bukti belum redact** membocorkan token/cookie; lihat `evidence-hygiene`.

## Guardrail

- Jangan pernah mengklaim dampak yang tidak tercatat di bukti.
- Jangan kirim laporan duplikat; cek pencarian program dulu (HackerOne menyarankan ini).
- Jangan menempel data korban nyata lebih dari yang diperlukan untuk reproduksi.

## Kriteria selesai

- [ ] Judul, langkah, expected/actual, impact, bukti, severity lengkap
- [ ] Orang lain bisa mereproduksi tanpa bertanya
- [ ] Semua bukti ter-redact dan konsisten dengan klaim
- [ ] Checklist pra-submit lulus

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://docs.hackerone.com/en/articles/8475116-quality-reports — judul, langkah bernomor, expected vs actual, impact, supporting material, common mistakes.
- https://bugcrowd.com/vulnerability-rating-taxonomy/1.7 — VRT dan prioritas P1–P5.
- https://www.first.org/cvss/v3-1/specification-document — definisi dan vektor CVSS 3.1.

## Rujukan lanjutan

- `references/the-60-second-pre-submit-checklist.md`
- `references/cvss-3-1-quick-scoring.md`
- `references/the-deliverable-must-be-self-contained.md`
- `references/before-drafting-bind-the-asset-to-the-progra.md`
- `references/related-skills-chains.md`
- `references/carry-the-controls-and-the-limits-inside-the.md`
- `references/human-tone-guidelines.md`
- `references/immunefi-report-template.md`
- `references/severity-decision-guide.md`
- `references/escalate-only-what-you-actually-ran.md`
- `references/title-formula.md`
- `references/detail-references.md`
- `references/steps-to-reproduce-format-triager-optimized.md`
- `references/downgrade-counters.md`
- `references/steps-to-reproduce.md`
- `references/when-to-use.md`
- `references/the-most-important-rule.md`
- `references/steps-to-reproduce-2.md`
- `references/attachments.md`
- `references/summary.md`
