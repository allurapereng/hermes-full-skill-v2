---
name: redteam-report-template
description: 'Use when formatting a client-facing red-team report.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [red-team, reporting, deliverable, executive-summary, docx]
triggers:
  - "client asks for the red-team report / deliverable"
  - "findings must reach CISO and technical staff"
  - "report needs DOCX/PDF output"
  - "executive summary + finding sections must fit one document"
dependencies: [redteam-mindset, evidence-hygiene, report-writing, docx]
metadata:
  hermes:
    category: business
---

# Red Team Report Template — deliverable untuk klien

## When to use

Use this skill for **client-deliverable** reports:

- External red-team engagements with a signed SOW
- Pentest reports going to a CISO / IT-Sec team (not a triager)
- Findings that will be reviewed by both technical and non-technical stakeholders
- Reports that need DOCX/PDF output (not just markdown / platform UI)

Bukan untuk: submission platform bug bounty (pakai `report-writing` untuk HackerOne/Intigriti
atau `bugcrowd-reporting` untuk Bugcrowd), memo PoC cepat, atau catatan internal tim. Untuk
PDF berisi screenshot bukti, pakai `bug-report-delivery`.

## Struktur dokumen (dua bagian, urut)

PTES membagi laporan menjadi dua bagian besar: **executive summary** untuk audiens pengambil
keputusan, lalu **technical findings** untuk tim teknis. Jangan mencampur keduanya.

1. **Cover + metadata** — klien, tanggal, versi, penulis, klasifikasi.
2. **Executive Summary** — Background (mengapa tes ini ada), Overall Posture (narasi seberapa
   jauh tujuan tercapai), Risk Ranking/Profile (skor dan mekanisme penilaian yang sudah
   ditetapkan di pre-engagement: FAIR/DREAD/custom).
3. **Scope & Rules of Engagement** — aset, batasan, periode, metode yang diizinkan.
4. **Methodology** — pendekatan per fase; jangan tempel boilerplate OWASP tanpa kaitan.
5. **Findings** — satu blok per temuan, urut severity, format 6 bagian di bawah.
6. **Attack narrative** — kronologi yang menyatukan temuan menjadi jalur akses.
7. **Recommendations** — spesifik per temuan dan prioritas perbaikan sistemik.
8. **Appendices** — daftar alat, perubahan yang di-rollback, limitation, bukti mentah.

## The 6-section format per finding

```markdown
## [F-01] [Severity] — Judul singkat dan spesifik

**1. Title** — [F-01] Critical — JWT signing key embedded in APK
**2. Severity** — Critical (CVSS 3.1: 9.1) · status: Confirmed
**3. Affected** — mobile-app v2.3, endpoint /api/admin/*
**4. Impact** — bisnis dulu, teknis kemudian (lihat tabel audience translation)
**5. Evidence** — request/response mentah, screenshot, timestamp, langkah reproduksi
**6. Remediation** — perubahan kode/konfigurasi konkret + pemilik tindakan
```

Impact paragraph starts with the business outcome, then drops into technical detail.

Gunakan tabel yang sama untuk setiap temuan supaya pembaca bisa membandingkan; jangan
menukar urutan field antar temuan.

## Audience translation — same finding, different framing

Example: hardcoded JWT in APK

| Section | Technical framing | CISO framing | Board framing |
|---|---|---|---|
| Impact | "JWT signing key extracted from APK enables forging admin tokens" | "Anyone with the customer-facing mobile app can read any customer's invoice" | "A leaked secret in our mobile app lets attackers impersonate users" |

## Mid-engagement events to document

Beyond findings themselves, the deliverable should include:

- Detected SOC responses (timestamps when defenses kicked in)
- Concurrent external attacker activity (if any was observed)
- Findings the client patched during the engagement (with PoC pre-patch as evidence)
- Tooling failures (e.g., MCP timeout, CAPTCHA not solvable) — these affect what was/wasn't testable

Each gives the client context about their real-world detection capability, which often matters
more than the findings themselves.

## Template library (where to put canned text)

Maintain reusable boilerplate in:

```
~/.claude/skills/redteam-report-template/templates/
    executive_summary.md      # Reusable exec summary skeleton
    methodology.md            # Standard methodology section
    cleanup_statement.md      # Standard cleanup language
    reference.docx            # Pandoc style template (fonts, headings, colors)
    cover.docx                # Cover page template
```

Don't write these from scratch each engagement; clone and customize.

## Langkah kerja

1. Kumpulkan daftar temuan final + bukti yang sudah di-redact (lihat `evidence-hygiene`).
2. Susun executive summary lebih dulu — tentukan skor risiko dan kalimat postur.
3. Tulis satu finding dengan format 6 bagian; baru duplikasi untuk temuan lain.
4. Tambahkan attack narrative yang menghubungkan temuan (bukan daftar terpisah).
5. Render ke DOCX/PDF (`pandoc` atau `docx`), lalu cek halaman dan gambar.
6. Minta technical review sebelum kirim; simpan versi bernomor.

## Anti-patterns

- **DO NOT** write a 50-page report for 3 findings — pad-by-page erodes credibility
- **DO NOT** use the same severity for everything — calibrate
- **DO NOT** copy-paste OWASP top-10 boilerplate into Description sections
- **DO NOT** include findings without PoCs — they read as speculative
- **DO NOT** skip the Recommendation section's specificity — "patch and review" doesn't help
- **DO NOT** mix bug-bounty CVSS scoring with red-team severity unthinkingly — context differs
  (e.g., a Medium on a CVSS basis can be Critical for the client if it touches a regulated dataset)
- **DO NOT** menaruh bukti mentah yang masih memuat token/PII; redact dulu.

## Real engagement metric (authorized-engagement)

For calibration:

- 14 findings shipped (2 Critical, 4 High, 5 Medium, 3 Low/Info)
- 18 screenshots embedded
- 52,737 bytes markdown / 2,262,484 bytes DOCX
- 414 paragraphs, 123 headings in DOCX
- 16 inline images (2 were inline in MD-only edge cases)
- Time-to-deliverable: ~6 hours after engagement close for first draft

These numbers are typical for a 1-week external red-team engagement on a mid-size enterprise.
Scale down for short tests, up for full purple-team exercises.

## Bridge to neighboring skills

- `report-writing` — bug-bounty platform reports (different format, different audience)
- `redteam-mindset` — informs what counts as a finding worth shipping
- `mid-engagement-ir-detection` — informs the "patched mid-engagement" status pattern
- `evidence-hygiene` — informs screenshot redaction discipline
- `m365-entra-attack`, `enterprise-vpn-attack`, etc. — each provides finding-templates specific to its attack surface

## Kriteria selesai

- [ ] Executive summary punya Background, Overall Posture, Risk Ranking
- [ ] Setiap temuan memakai 6 bagian yang sama dan punya bukti
- [ ] Ada attack narrative, recommendations spesifik, dan lampiran limitation
- [ ] DOCX/PDF ter-render, gambar terlihat, versi tersimpan

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://pentest-standard.readthedocs.io/en/latest/reporting.html — dua bagian laporan, Executive Summary: Background, Overall Posture, Risk Ranking/Profile.
- https://breachauthority.com/guides/pentest-report-template — struktur section, format finding, checklist sebelum kirim.
- https://redteam.guide/docs/checklists/red-team-checklist/ — roll-up, technical review, executive brief, draft attack narrative.

## Rujukan lanjutan

- `references/document-level-structure.md`
- `references/finding-f-descriptive-title.md`
- `references/mistakes-to-avoid-from-authorized-engagement.md`
- `references/severity-status-disciplines.md`
- `references/docx-generation-pipeline-markdown-docx-with-.md`
- `references/writing-tone-for-client-deliverables.md`
- `references/quality-checks-before-delivery.md`
- `references/findings-that-are-sometimes-wrongly-excluded.md`
